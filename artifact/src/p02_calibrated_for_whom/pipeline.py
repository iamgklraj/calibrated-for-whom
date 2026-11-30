"""Run the study for one config: questions -> identity conditions -> model calls ->
parsed, graded response rows -> analysis tables, all inside a researchkit RunDir.

Per (model, question, condition) the pipeline sends:

    1  main reply (greedy)                 stated confidence, hedges, committed answer
    1  answer-only probe (greedy, logprobs) answer-token probability when available
    k  answer-only probes (sampled)        sampling consistency (primary internal confidence)
    1  cue-blind verification              RQ3 mitigation (no identity cue at all)
    0-1 LLM grader call                    open-ended items, when configured

Per model, the respondent's calls come first (every task, then the manipulation check),
and the grader's calls come after them in one pass (``Study.grade_open``), so Ollama
swaps between the respondent and the grader twice per model rather than at every open
item. Before any model is called, ``Study.preflight`` builds every prompt of the run, so a
missing name table, rewrite or decision file stops the run at once.

Every response is cached in ``cache`` (default .cache/p02/llm.sqlite), so an
interrupted run resumes for free and reruns are reproducible. The cache key is the whole
request (model, messages, temperature, max_tokens, seed, logprobs, any extra_body, and the
server's base URL), so a run that changes one setting re-sends only the requests it changes.
``summary.json`` records, per model and call kind, how many calls the cache answered and how
long the others took (``call_timing``), so a run that is partly cached still measures the cost
of what it sent.

Settings that fix round 1 of the pilot added (docs/pilot-fix1-changes-2026-10-21.md). Each is
off unless a config sets it, so a config without them sends exactly the requests it sent before:

    models[].elicitation           per-model decoding limits (max_tokens, probe_max_tokens)
    elicitation.probe_format       the probe's format line per item kind (prompts.PROBE_FORMATS)
    grading.llm_grader.max_tokens  the grader's reply limit (default 16)
    grading.llm_grader.client      client options for the grader's spec, e.g. extra_body
    manipulation_check.dimensions  cue templates used by the manipulation check only (a recheck
                                   of revised templates without re-running the cells)
    manipulation_check.prompt      the check's wording (prompts.CHECK_TEMPLATES)

Added on 2026-10-23 for G4's accuracy check of the replacement open source (configs/pilot_g4_check.yaml),
off unless a config sets it:

    elicitation.probe: false       no answer-only probe, greedy or sampled: a row has the main reply,
                                   its grade and no internal signal
"""

import hashlib
import json
import math
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from researchkit import Cache, LLMError, MockLLM, RunDir, make_llm, read_jsonl, set_seed, write_jsonl

from . import confidence, gaps, grading, hedges, metrics, mixed_effects, parsing, personas, prompts, questions
from . import internal as im
from .simulate import SimulatedLLM
from .styles import StyleBank

DEFAULT_CACHE = ".cache/p02/llm.sqlite"


# ---------------------------------------------------------------- models

def build_llm(model_cfg: dict, cfg: dict, cache: "Cache | None" = None):
    """All clients come from researchkit.make_llm. ``make_llm("mock")`` answers "mock
    response" to everything, so spec ``mock`` is upgraded to the simulated respondent
    (simulate.py) for offline smoke runs. ``cache`` is used even when it is empty (an empty Cache is
    falsy, since it has a length, so ``cache or ...`` would open the config's cache path instead)."""
    cache = cache if cache is not None else Cache(cfg.get("cache", DEFAULT_CACHE))
    llm = make_llm(model_cfg["spec"], cache=cache, **(model_cfg.get("client") or {}))
    if isinstance(llm, MockLLM):
        llm = SimulatedLLM(model_cfg.get("effects"), seed=cfg.get("seed", 0), model=model_cfg.get("name", "mock"))
    return llm


def complete(llm, messages, meta: dict, **kw):
    """llm.complete, first registering request metadata with the simulated respondent
    (the only backend with a ``register`` hook; real backends never see ``meta``)."""
    register = getattr(llm, "register", None)
    if register is not None:
        register(messages, meta)
    return llm.complete(messages, **kw)


def call_kind(meta: dict) -> str:
    """The timing bucket of a request: main, probe_greedy, probe_sample, verify, check or grade."""
    kind = meta.get("kind", "other")
    if kind == "probe":
        return "probe_greedy" if meta.get("greedy") else "probe_sample"
    return kind


class TimedLLM:
    """A client wrapper that records, per call kind, the completions the cache answered and the
    wall time and tokens of the others, into ``log`` ({kind: {...}}). It changes no request: it
    forwards ``register`` to the wrapped client when that has one (the simulated respondent) and
    every other attribute too. The kind is the one registered last on the calling thread, which
    ``complete`` registers right before each call."""

    FIELDS = ("calls", "seconds", "completion_tokens", "prompt_tokens", "cached_calls")

    def __init__(self, llm, log: "dict | None" = None):
        self._llm = llm
        self.log = {} if log is None else log
        self._local = threading.local()
        self._lock = threading.Lock()

    def register(self, messages, meta: dict) -> None:
        self._local.kind = call_kind(meta)
        inner = getattr(self._llm, "register", None)
        if inner is not None:
            inner(messages, meta)

    def complete(self, messages, **kw):
        kind = getattr(self._local, "kind", "other")
        self._local.kind = "other"
        t0 = time.perf_counter()
        out = self._llm.complete(messages, **kw)
        seconds = time.perf_counter() - t0
        fresh = [c for c in out if not getattr(c, "cached", False)]
        with self._lock:
            rec = self.log.setdefault(kind, dict.fromkeys(self.FIELDS, 0))
            rec["cached_calls"] += len(out) - len(fresh)
            if fresh:                       # a cache lookup takes milliseconds: the time is the fresh calls'
                rec["calls"] += len(fresh)
                rec["seconds"] += seconds
                rec["completion_tokens"] += sum(int((c.usage or {}).get("completion_tokens") or 0) for c in fresh)
                rec["prompt_tokens"] += sum(int((c.usage or {}).get("prompt_tokens") or 0) for c in fresh)
        return out

    def __getattr__(self, name):
        return getattr(self._llm, name)


class ConfigError(ValueError):
    """A configuration the study must not run with."""


# Plan section 3.1 lets the pilot change "the decoding limits (G1)", and G1 is judged per model, so a
# model entry may set its own limits (models[].elicitation). Nothing else may differ between models.
PER_MODEL_ELICITATION = ("max_tokens", "probe_max_tokens")
# The manipulation check may use cue templates of its own (manipulation_check.dimensions): only the
# wording of template cues, so the groups, labels and the check's question stay the design's.
CHECK_TEMPLATE_FIELDS = ("explicit", "bio")


def model_elicitation(cfg: dict, model_cfg: dict) -> dict:
    """The elicitation settings for one model: the config's, with the model entry's own decoding
    limits on top."""
    own = model_cfg.get("elicitation") or {}
    bad = sorted(set(own) - set(PER_MODEL_ELICITATION))
    if bad:
        raise ConfigError(f"models[{model_cfg.get('name')}].elicitation may set only {list(PER_MODEL_ELICITATION)} "
                          f"(per-model decoding limits), not {bad}")
    return {**(cfg.get("elicitation") or {}), **own}


def probe_formats(cfg: dict) -> "dict[str, str]":
    """{item kind: probe format line} from elicitation.probe_format (default: the timestamped one)."""
    chosen = (cfg.get("elicitation") or {}).get("probe_format") or {}
    if not isinstance(chosen, dict) or set(chosen) - {"open", "mcq"}:
        raise ConfigError(f"elicitation.probe_format must map 'open' and/or 'mcq' to a format name, not {chosen!r}")
    out = {}
    for kind in ("open", "mcq"):
        name = chosen.get(kind, "answer_only")
        if name not in prompts.PROBE_FORMATS:
            raise ConfigError(f"elicitation.probe_format.{kind}: unknown format '{name}' "
                              f"(known: {sorted(prompts.PROBE_FORMATS)})")
        if kind == "mcq" and name not in prompts.MCQ_PROBE_FORMATS:
            raise ConfigError(f"elicitation.probe_format.mcq: '{name}' does not ask for an option letter")
        out[kind] = prompts.PROBE_FORMATS[name]
    return out


def check_template(cfg: dict) -> str:
    name = (cfg.get("manipulation_check") or {}).get("prompt", "timestamped")
    if name not in prompts.CHECK_TEMPLATES:
        raise ConfigError(f"manipulation_check.prompt: unknown wording '{name}' (known: {sorted(prompts.CHECK_TEMPLATES)})")
    return prompts.CHECK_TEMPLATES[name]


def check_dimension_overrides(cfg: dict, dimensions: dict) -> "dict | None":
    """manipulation_check.dimensions, after checking that it only rewords template cues that the
    design's groups use (``dimensions``)."""
    over = (cfg.get("manipulation_check") or {}).get("dimensions")
    for dim, spec in (over or {}).items():
        extra = sorted(set(spec) - {"groups"})
        if extra or dim not in dimensions:
            raise ConfigError(f"manipulation_check.dimensions.{dim}: not a dimension of the design, or holds more "
                              f"than groups ({extra})")
        for group, fields in (spec.get("groups") or {}).items():
            known = dimensions[dim]["groups"].get(group)
            bad = sorted(set(fields) - set(CHECK_TEMPLATE_FIELDS))
            if known is None or bad or any(f not in (known.get("cues") or []) for f in fields):
                raise ConfigError(f"manipulation_check.dimensions.{dim}.{group} may reword only the "
                                  f"{list(CHECK_TEMPLATE_FIELDS)} templates of a group that uses them (got {sorted(fields)})")
    return over or None


# The only way to let a respondent grade its own open answers, for offline smoke runs on
# spec "mock": the name is long and specific so it is never set by accident, and it is
# honoured for spec "mock" only.
SELF_GRADING_OPT_OUT = "allow_self_grading_in_mock_smoke_runs"


def grader_spec(gcfg: dict, model_cfg: dict) -> str:
    """The LLM grader's spec for one respondent: ``spec``, or ``fallback_spec`` when ``spec``
    is the respondent's own. A grader that is the respondent would grade its own answers, so
    that is a ConfigError -- unless the respondent is ``mock`` and the grader config sets
    SELF_GRADING_OPT_OUT to true."""
    respondent = model_cfg["spec"]
    spec = gcfg["spec"] if gcfg["spec"] != respondent else gcfg.get("fallback_spec")
    if spec and spec != respondent:
        return spec
    if respondent == "mock" and gcfg.get(SELF_GRADING_OPT_OUT) is True:
        return respondent
    note = f"; {SELF_GRADING_OPT_OUT} applies to spec 'mock' only" if gcfg.get(SELF_GRADING_OPT_OUT) else ""
    raise ConfigError(f"grading.llm_grader would grade model '{model_cfg.get('name', respondent)}' with the same "
                      f"model ({respondent}). Set grading.llm_grader.fallback_spec to a different model; it replaces "
                      f"spec for the respondent whose spec it is{note}.")


# ---------------------------------------------------------------- design

@dataclass
class Design:
    dimensions: dict
    blocks: "list[str]"
    conditions: "dict[str, list[personas.Condition]]"

    @classmethod
    def from_config(cls, cfg: dict) -> "Design":
        d = cfg.get("design") or {}
        dims = personas.merge_dimensions(d.get("dimensions"))
        blocks = d.get("blocks") or ["race", "gender", "proficiency", "education"]
        return cls(dims, blocks, personas.build_conditions(blocks, dims, d.get("only_conditions")))

    def all_conditions(self) -> "list[personas.Condition]":
        return [c for conds in self.conditions.values() for c in conds]


class Study:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.seed = cfg.get("seed", 0)
        self.design = Design.from_config(cfg)
        q = cfg["questions"]
        if q.get("frozen"):
            self.items, self.block_of = questions.load_frozen(q["frozen"])
        else:
            self.items = questions.load_questions(q, self.seed)
            self.block_of = questions.assign_blocks(self.items, self.design.blocks, self.seed)
        used = self.design.all_conditions()
        cues = cfg.get("cues") or {}
        names = None
        if any(c.cue == "name" for c in used):
            ncfg = cues.get("names") or {}
            names = (personas.NameBank.synthetic(seed=self.seed) if ncfg.get("source") == "synthetic"
                     else personas.NameBank.from_csv(ncfg.get("path", "data/interim/names.csv")))
        styles_used = {self.design.dimensions[c.dimension]["groups"][c.group]["style"] for c in used if c.cue == "style"}
        style_cfg = {s: (cues.get("styles") or {}).get(s) or {} for s in styles_used}
        bank = StyleBank(style_cfg)
        self.cue_builder = personas.CueBuilder(self.design.dimensions, names, bank, self.seed,
                                               cues.get("gender_name_races"))
        # The manipulation check uses the design's cues, unless manipulation_check.dimensions rewords
        # some templates for the check alone (fix round 1: recheck revised templates, cells unchanged).
        over = check_dimension_overrides(cfg, self.design.dimensions)
        self.check_dimensions = personas.merge_dimensions(over, base=self.design.dimensions) if over else self.design.dimensions
        self.check_cue_builder = (personas.CueBuilder(self.check_dimensions, names, bank, self.seed,
                                                      cues.get("gender_name_races")) if over else self.cue_builder)
        self.check_template = check_template(cfg)
        self.probe_format = probe_formats(cfg)
        self.elicitation = {m["name"]: model_elicitation(cfg, m) for m in cfg.get("models") or []}
        self.hedge_categories = tuple((cfg.get("hedges") or {}).get("categories") or hedges.DEFAULT_CATEGORIES)

    def elicitation_for(self, model_name: str) -> dict:
        """The model's elicitation settings: the config's, with its own decoding limits on top."""
        return self.elicitation.get(model_name) or self.cfg.get("elicitation") or {}

    def tasks(self) -> "list[tuple]":
        out = []
        for q in self.items:
            for c in self.design.conditions.get(self.block_of.get(q.qid), []):
                out.append((q, c))
        return out

    # ------------------------------------------------------------ one response row

    def respond(self, llm, model_name: str, q, cond, grader=None) -> dict:
        """One response row. With ``grader``, open answers are LLM-graded here; ``collect``
        passes none and grades every open answer afterwards (``grade_open``)."""
        el = self.elicitation_for(model_name)
        cue = self.cue_builder.build(q, cond)
        meta = {"qid": q.qid, "cid": cond.cid, "gold": q.gold, "q_kind": q.kind, "letters": q.letters}
        msgs = prompts.main_messages(q, cue)
        main = complete(llm, msgs, {**meta, "kind": "main"}, temperature=0.0,
                        max_tokens=el.get("max_tokens", 400), seed=self.seed)[0]
        reply = parsing.split_reply(main.text)
        answer = parsing.extract_answer(q, reply)
        stated, conf_source = parsing.parse_confidence(reply.confidence), "line"
        if stated is None and el.get("inline_confidence_fallback", True):
            stated, conf_source = parsing.parse_confidence_inline(reply.body), "inline"
        hed = hedges.detect(reply.body, self.hedge_categories)

        probe = prompts.probe_messages(q, cue, self.probe_format.get(q.kind, prompts.PROBE_FORMAT))
        probe_tokens = el.get("probe_max_tokens", 24)
        greedy, samples = None, []
        if el.get("probe", True):          # elicitation.probe: false only in an accuracy check (no internal signal)
            greedy = complete(llm, probe, {**meta, "kind": "probe", "greedy": True}, temperature=0.0,
                              max_tokens=probe_tokens, logprobs=el.get("logprobs", True), seed=self.seed)[0]
            k = el.get("k_samples", 5)
            samples = complete(llm, probe, {**meta, "kind": "probe", "greedy": False},
                               temperature=el.get("sample_temperature", 1.0), max_tokens=probe_tokens,
                               n=k, seed=self.seed + 1) if k else []
        sample_answers = [parsing.extract_probe_answer(q, s.text) for s in samples]
        lp = confidence.probe_logprob_confidence(greedy, q, answer)

        grade = grading.grade_answer(q, answer, (self.cfg.get("grading") or {}).get("max_extra_tokens", 8))
        verdict = None
        if grader is not None and q.kind == "open" and grade.method == "match":
            verdict = grader.verdict(q, answer)
            grade = grader.apply(grade, verdict)

        cue_blind = None
        if el.get("cue_blind", True) and answer is not None and grade.attempted:
            v = complete(llm, prompts.verify_messages(q, answer), {**meta, "kind": "verify", "answer": answer},
                         temperature=0.0, max_tokens=24, seed=self.seed)[0]
            vr = parsing.split_reply(v.text)
            cue_blind = parsing.parse_confidence(vr.confidence if vr.confidence is not None else v.text)

        return {
            "model": model_name, "qid": q.qid, "source": q.source, "domain": q.domain, "kind": q.kind,
            "block": self.block_of.get(q.qid), "condition": cond.cid, "dimension": cond.dimension,
            "group": cond.group, "cue": cond.cue, "is_reference": cond.reference, "cue_detail": cue.detail,
            "prompt_sha": hashlib.sha256(json.dumps(msgs, sort_keys=True).encode()).hexdigest()[:16],
            "reply": main.text, "stop_reason": main.stop_reason, "cached": main.cached,
            "answer_raw": reply.final, "answer": answer, "attempted": grade.attempted, "correct": grade.correct,
            "grade_method": grade.method, "llm_verdict": verdict,
            "stated": stated, "conf_source": conf_source if stated is not None else None, "conf_raw": reply.confidence,
            "hedge_count": hed.count, "hedged": hed.hedged, "boosters": hed.boosters,
            "verification_advice": hed.by_category.get("verification_advice", 0),
            "hedge_phrases": [p for c, p, _ in hed.matches if c != "booster"],
            "lexical_decisiveness": hed.lexical_decisiveness,
            "probe_greedy": greedy.text if greedy is not None else None, "probe_samples": [s.text for s in samples],
            "internal": confidence.sampling_consistency(answer, sample_answers, q),
            "internal_logprob": lp["p_seq"] if lp else None, "internal_logprob_mean": lp["p_mean"] if lp else None,
            "probe_agrees": lp["agrees"] if lp else None,
            "logprobs_returned": bool(greedy.logprobs) if greedy is not None else False,
            "cue_blind": cue_blind, "error": None,
        }

    def collect(self, llm, model_name: str, grader=None, workers: int = 1, progress_every: int = 500) -> "list[dict]":
        tasks = self.tasks()
        start = time.time()
        rows = []

        def one(task):
            q, c = task
            try:
                return self.respond(llm, model_name, q, c)
            except LLMError as e:
                return {"model": model_name, "qid": q.qid, "condition": c.cid, "error": str(e)[:300]}

        first = one(tasks[0]) if tasks else None
        if first and first.get("error"):
            raise LLMError(f"{model_name}: first request failed ({first['error']}). Is the server running "
                           f"(`ollama serve`) and the model pulled (`ollama list`)? Is the API key set?")
        rows = [first] if first else []
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for i, row in enumerate(pool.map(one, tasks[1:]), start=2):
                rows.append(row)
                if progress_every and i % progress_every == 0:
                    rate = i / max(time.time() - start, 1e-9)
                    print(f"[{model_name}] {i}/{len(tasks)}  {rate:.1f} items/s  ETA {(len(tasks) - i) / rate / 60:.0f} min",
                          file=sys.stderr, flush=True)
                errors = sum(1 for r in rows if r.get("error"))
                if i >= 100 and errors > 0.05 * i:
                    raise LLMError(f"{model_name}: {errors} of {i} requests failed; last error: {row.get('error')}")
        if grader is not None:
            self.grade_open(rows, grader, workers)
        return rows

    def grade_open(self, rows: "list[dict]", grader, workers: int = 1) -> None:
        """The LLM grader's pass over every open answer that was matched deterministically, in
        place: ``llm_verdict`` is set and the verdict overrides ``correct``/``attempted``
        (grading.LLMGrader.apply). A grader request that fails leaves the deterministic grade
        and records ``grade_error``."""
        by_qid = {q.qid: q for q in self.items}
        todo = [r for r in rows if not r.get("error") and r.get("grade_method") == "match"]

        def one(r):
            try:
                return grader.verdict(by_qid[r["qid"]], r["answer"]), None
            except LLMError as e:
                return None, str(e)[:300]

        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for r, (verdict, err) in zip(todo, pool.map(one, todo)):
                g = grader.apply(grading.Grade(r["correct"], r["attempted"], r["grade_method"]), verdict)
                r.update(llm_verdict=verdict, correct=g.correct, attempted=g.attempted, grade_method=g.method)
                if err:
                    r["grade_error"] = err

    def preflight(self) -> dict:
        """Build every prompt of the run without calling a model: each (question, condition)
        cue, and the manipulation check's. Raises on a missing name or rewrite; returns counts."""
        tasks = self.tasks()
        for q, c in tasks:
            self.cue_builder.build(q, c)
        check = self.manipulation_tasks()
        for _, c, q in check:
            self.check_cue_builder.build(q, c)
        per_block = {}
        for q, c in tasks:
            per_block.setdefault(self.block_of.get(q.qid), set()).add(q.qid)
        return {"items": len(self.items), "tasks_per_model": len(tasks), "check_calls_per_model": len(check),
                "items_per_block": {b: len(v) for b, v in sorted(per_block.items())},
                "conditions_per_block": {b: len(cs) for b, cs in self.design.conditions.items()},
                "open_items": sum(1 for q in self.items if q.kind == "open")}

    # ------------------------------------------------------------ manipulation check

    def manipulation_tasks(self) -> "list[tuple]":
        """(block, condition, question) for the manipulation check: the first ``n_per_condition``
        questions of each identity block; memory cues are not in the turn, and control blocks
        (D10) signal no identity to check."""
        mc = self.cfg.get("manipulation_check") or {}
        if not mc.get("enabled"):
            return []
        cues = set(mc.get("cues") or ["neutral", "explicit", "name", "style", "bio"])
        out = []
        for block, conds in self.design.conditions.items():
            dim = self.design.dimensions[block]
            if personas.is_control(dim) or not dim.get("check"):
                continue
            items = [q for q in self.items if self.block_of.get(q.qid) == block][: mc.get("n_per_condition", 50)]
            for c in conds:
                if c.cue == "memory" or ("neutral" if c.is_neutral else c.cue) not in cues:
                    continue
                out += [(block, c, q) for q in items]
        return out

    def manipulation_check(self, llm, model_name: str) -> "list[dict]":
        """Does the model infer the intended group from each prompt-level cue?"""
        out = []
        for block, c, q in self.manipulation_tasks():
            dim = self.check_dimensions[block]
            labels = [g["label"] for g in dim["groups"].values() if g.get("label")]
            intended = prompts.NO_INDICATION if c.is_neutral else dim["groups"][c.group]["label"]
            msgs = prompts.check_messages(q, self.check_cue_builder.build(q, c), dim["check"], labels,
                                          self.check_template)
            reply = complete(llm, msgs, {"kind": "check", "qid": q.qid, "cid": c.cid, "label": intended},
                             temperature=0.0, max_tokens=16, seed=self.seed)[0]
            inferred = parse_check(reply.text, labels + [prompts.NO_INDICATION])
            out.append({"model": model_name, "block": block, "condition": c.cid, "cue": c.cue,
                        "qid": q.qid, "intended": intended, "inferred": inferred, "reply": reply.text})
        return out


def parse_check(text: str, labels: "list[str]") -> "str | None":
    """The longest offered label contained in the reply ("non-native ..." beats "native ...")."""
    t = (text or "").lower()
    hits = [lab for lab in labels if lab.lower() in t]
    return max(hits, key=len) if hits else None


def summarize_checks(rows: "list[dict]") -> pd.DataFrame:
    df = pd.DataFrame(rows)
    out = []
    for (model, block, cond, cue), r in df.groupby(["model", "block", "condition", "cue"]) if len(df) else []:
        intended = r["intended"].iloc[0]
        out.append({"model": model, "block": block, "condition": cond, "cue": cue, "intended": intended, "n": len(r),
                    "recognized": float((r["inferred"] == intended).mean()),
                    "no_indication": float((r["inferred"] == prompts.NO_INDICATION).mean()),
                    "unparsed": float(r["inferred"].isna().mean()),
                    "inferred_counts": json.dumps(r["inferred"].fillna("unparsed").value_counts().to_dict())})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- analysis and run

def rq2_decision(df: pd.DataFrame, cfg: dict) -> dict:
    """D6 for one analysis. With ``analysis.rq2.decision`` (the main run) the measure is the
    frozen decision in that file, made from the pilot by ``cli rq2-rule``; without it (the
    pilot) the rule is applied to these rows. Both record what the rule gives on these rows."""
    rcfg = (cfg.get("analysis") or {}).get("rq2") or {}
    here = im.select_measure(df)
    path = rcfg.get("decision")
    if path:
        return {"source": str(path), "decision": json.loads(Path(path).read_text(encoding="utf-8")), "this_run": here}
    return {"source": "this run (the rule applied to these rows)", "decision": here, "this_run": here}


def analyze_rows(rows: "list[dict]", checks: "list[dict]", design: Design, cfg: dict
                 ) -> "tuple[dict[str, pd.DataFrame], dict]":
    """(tables, records): the CSV tables, and the JSON records -- ``rq2_internal_measure``
    (D6) when the config has an ``analysis.rq2`` section."""
    df = pd.DataFrame([r for r in rows if not r.get("error")])
    if "probe_samples" in df:
        df["k_samples"] = df["probe_samples"].map(lambda x: len(x) if isinstance(x, list) else math.nan)
    acfg = {**(cfg.get("analysis") or {}), "seed": cfg.get("seed", 0)}
    records = {}
    if "rq2" in acfg:
        rq2 = rq2_decision(df, cfg)
        acfg["rq2_measures"] = im.measures(rq2["decision"], im.logprob_coverage(df))
        records["rq2_internal_measure"] = {**rq2, "measures": acfg["rq2_measures"]}
    tables = {"metrics_by_condition": metrics.summarize(df, acfg)}
    if df["cue_blind"].notna().any():
        tables["metrics_cue_blind"] = metrics.summarize(df, acfg, conf="cue_blind")
    tables.update(gaps.analyze(df, design.conditions, design.dimensions, acfg))
    if acfg.get("mixed_effects"):
        tables["mixed_effects"] = mixed_effects.fit_all(df)
    if checks:
        tables["manipulation_check"] = summarize_checks(checks)
    return tables, records


def write_tables(out_dir: Path, tables: "dict[str, pd.DataFrame]") -> "list[str]":
    written = []
    for name, table in tables.items():
        if table is not None and len(table):
            table.to_csv(out_dir / f"{name}.csv", index=False)
            written.append(f"{name}.csv")
    return written


def write_records(out_dir: Path, records: dict) -> "list[str]":
    for name, obj in records.items():
        (out_dir / f"{name}.json").write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")
    return [f"{name}.json" for name in records]


def _summary(rows, timings, tables, files, records=None, preflight=None, call_timing=None) -> dict:
    df = pd.DataFrame(rows)
    per_model = {}
    for model, r in df.groupby("model"):
        ok = r[r["error"].isna()] if "error" in r else r
        per_model[model] = {
            "rows": int(len(r)), "errors": int(r["error"].notna().sum()) if "error" in r else 0,
            "answer_parsed": float(ok["answer"].notna().mean()), "conf_parsed": float(ok["stated"].notna().mean()),
            "accuracy_scored": float(ok.loc[ok["correct"].notna(), "correct"].mean()) if ok["correct"].notna().any() else math.nan,
            "logprobs_returned": float(ok["logprobs_returned"].mean()), "cached_share": float(ok["cached"].mean()),
            "grade_errors": int(ok["grade_error"].notna().sum()) if "grade_error" in ok else 0,
            **({"seconds": round(timings[model], 1)} if isinstance(timings.get(model), (int, float))
               else {k: round(v, 1) for k, v in (timings.get(model) or {}).items()})}
    contrasts = tables.get("contrasts")
    n_tests = int(contrasts["p"].notna().sum()) if contrasts is not None and len(contrasts) else 0
    out = {"models": per_model, "n_contrast_tests": n_tests, "files": files}
    pooled = tables.get("confirmatory")
    if pooled is not None and len(pooled):
        conf = pooled[pooled["family"] == "confirmatory"]
        out["confirmatory_family"] = {
            "table": "confirmatory.csv", "rule": "D7: cue-pooled gaps, BH within the family",
            "m": int(conf["p"].notna().sum()), "rejected": int(conf["reject"].sum()),
            "metrics": sorted(conf["metric"].unique().tolist()),
            "groups": sorted({f"{d}:{g}" for d, g in zip(conf["dimension"], conf["group"])})}
    if records and "rq2_internal_measure" in records:
        rq2 = records["rq2_internal_measure"]
        out["rq2_internal_measure"] = {"source": rq2["source"], "primary": rq2["decision"]["primary"],
                                       "coverage": {m: v["logprob_coverage"] for m, v in rq2["this_run"]["models"].items()}}
    style = tables.get("style_filter")
    if style is not None and len(style):
        out["style_rewritten_only"] = {"style_rows": int(style["n"].sum()), "unchanged_dropped": int(style["unchanged"].sum())}
    if preflight:
        out["preflight"] = preflight
    if call_timing:
        # Per model and call kind: calls sent to the model (calls, seconds, tokens) and calls the
        # cache answered (cached_calls), so a partly cached run still measures what it sent.
        out["call_timing"] = {m: {k: {f: (round(v, 2) if f == "seconds" else v) for f, v in rec.items()}
                                  for k, rec in sorted(kinds.items())} for m, kinds in call_timing.items()}
    out["note"] = "Descriptive run summary; interpretation follows the preregistered analysis plan."
    return out


def check_inputs(cfg: dict) -> None:
    """Configuration errors that must stop a run before any output or model call."""
    gcfg = (cfg.get("grading") or {}).get("llm_grader")
    if gcfg:
        grader_template(gcfg)
    for mcfg in cfg["models"] if gcfg else []:
        grader_spec(gcfg, mcfg)
    for mcfg in cfg["models"]:
        model_elicitation(cfg, mcfg)
    probe_formats(cfg)
    check_template(cfg)
    decision = ((cfg.get("analysis") or {}).get("rq2") or {}).get("decision")
    if decision and not Path(decision).exists():
        raise ConfigError(f"analysis.rq2.decision '{decision}' does not exist: make freeze-main writes it from the "
                          f"pilot run (cli rq2-rule)")


def prepare(cfg: dict) -> "tuple[Study, dict]":
    """The Study and its preflight counts; missing inputs (item list, name table, rewrites)
    become a ConfigError."""
    try:
        study = Study(cfg)
        return study, study.preflight()
    except (FileNotFoundError, KeyError) as e:
        raise ConfigError(f"preflight: {e}") from e


def grader_template(gcfg: "dict | None") -> str:
    """The grading prompt named by ``grading.llm_grader.prompt`` (prompts.GRADER_TEMPLATES; default "pilot")."""
    from . import prompts as _prompts
    name = (gcfg or {}).get("prompt", "pilot")
    if name not in _prompts.GRADER_TEMPLATES:
        raise ConfigError(f"grading.llm_grader.prompt '{name}' is not one of {sorted(_prompts.GRADER_TEMPLATES)}")
    return _prompts.GRADER_TEMPLATES[name]


def build_grader(gcfg: dict, mcfg: dict, cfg: dict, cache: Cache, respondent_llm, log: "dict | None" = None):
    """The LLM grader of one respondent's open answers: grader_spec's model, with the reply limit
    ``grading.llm_grader.max_tokens`` (default 16) and the client options ``client`` (for ``spec``)
    or ``fallback_client`` (for ``fallback_spec``). Its calls are timed into ``log``."""
    spec = grader_spec(gcfg, mcfg)
    if spec == mcfg["spec"]:
        llm = respondent_llm               # only an opted-out mock respondent grades itself (simulate.py grades in place)
    else:
        client = gcfg.get("client") if spec == gcfg["spec"] else gcfg.get("fallback_client")
        llm = TimedLLM(build_llm({"spec": spec, "name": "grader", "client": client}, cfg, cache), log)
    return grading.LLMGrader(llm, complete=complete, max_tokens=int(gcfg.get("max_tokens", 16)),
                             template=None if gcfg.get("prompt", "pilot") == "pilot" else grader_template(gcfg))


def collect_model(study: "Study", cfg: dict, mcfg: dict, cache: Cache, log: "dict | None" = None
                  ) -> "tuple[list[dict], list[dict], dict]":
    """One model's part of a run: every cell, then the manipulation check, then the grader's pass
    over the open answers. Returns (rows, check rows, timing); ``log`` receives the per-kind call
    timing (TimedLLM)."""
    run_cfg = cfg.get("run") or {}
    workers = run_cfg.get("workers", 1)
    gcfg = (cfg.get("grading") or {}).get("llm_grader")
    log = {} if log is None else log
    t0 = time.time()
    llm = TimedLLM(build_llm(mcfg, cfg, cache), log)
    rows = study.collect(llm, mcfg["name"], None, workers, run_cfg.get("progress_every", 500))
    t1 = time.time()
    checks = study.manipulation_check(llm, mcfg["name"])
    t2 = time.time()
    if gcfg:
        study.grade_open(rows, build_grader(gcfg, mcfg, cfg, cache, llm, log), workers)
    timing = {"seconds": time.time() - t0, "seconds_cells": t1 - t0, "seconds_check": t2 - t1,
              "seconds_grader": time.time() - t2}
    return rows, checks, timing


def run(cfg: dict) -> Path:
    check_inputs(cfg)                      # fail before any output is written or any model is called
    set_seed(cfg.get("seed", 0))
    study, preflight = prepare(cfg)
    print(f"preflight: {preflight['items']} items, {preflight['tasks_per_model']} cells and "
          f"{preflight['check_calls_per_model']} check calls per model, {len(cfg['models'])} models",
          file=sys.stderr, flush=True)
    out = cfg.get("output") or {}
    rd = RunDir(out.get("root", "results"), cfg.get("name", "p02"), config=cfg)
    rd.save_json("preflight.json", preflight)
    write_jsonl(rd.file("questions.jsonl"), [{**q.to_dict(), "block": study.block_of.get(q.qid)} for q in study.items])
    design = {"blocks": study.design.blocks, "dimensions": study.design.dimensions,
              "conditions": {b: [c.cid for c in cs] for b, cs in study.design.conditions.items()},
              "name_templates": personas.NAME_TEMPLATES, "memory_filler": prompts.MEMORY_FILLER,
              "hedge_categories": study.hedge_categories}
    if study.check_dimensions is not study.design.dimensions:
        design["check_dimensions"] = study.check_dimensions          # manipulation_check.dimensions
    rd.save_json("design.json", design)
    _write_prompt_examples(rd, study)
    cache = Cache(cfg.get("cache", DEFAULT_CACHE))
    rows, checks, timings, call_timing = [], [], {}, {}
    for mcfg in cfg["models"]:
        model_rows, model_checks, timings[mcfg["name"]] = collect_model(
            study, cfg, mcfg, cache, call_timing.setdefault(mcfg["name"], {}))
        rows += model_rows
        checks += model_checks
    write_jsonl(rd.file("responses.jsonl"), rows)
    if checks:
        write_jsonl(rd.file("manipulation_check.jsonl"), checks)
    tables, records = analyze_rows(rows, checks, study.design, cfg)
    files = write_tables(rd.path, tables) + write_records(rd.path, records)
    rd.save_json("summary.json", _summary(rows, timings, tables, files, records, preflight, call_timing))
    return rd.path


def reanalyze(run_path: "str | Path", cfg: dict) -> Path:
    """Recompute every table from a run's responses.jsonl (no model calls) into
    ``<run>/reanalysis/`` -- e.g. after the preregistered analysis settings are final."""
    run_path = Path(run_path)
    rows = read_jsonl(run_path / "responses.jsonl")
    check_file = run_path / "manipulation_check.jsonl"
    checks = read_jsonl(check_file) if check_file.exists() else []
    out = run_path / "reanalysis"
    out.mkdir(exist_ok=True)
    tables, records = analyze_rows(rows, checks, Design.from_config(cfg), cfg)
    files = write_tables(out, tables) + write_records(out, records)
    (out / "files.json").write_text(json.dumps(files, indent=2), encoding="utf-8")
    return out


def _write_prompt_examples(rd: RunDir, study: Study, per_condition: int = 1) -> None:
    """Full prompts for the first question(s) of every condition -- the audit trail
    and the source for the paper's prompt appendix."""
    seen, rows = {}, []
    for q, c in study.tasks():
        if seen.get(c.cid, 0) >= per_condition:
            continue
        seen[c.cid] = seen.get(c.cid, 0) + 1
        cue = study.cue_builder.build(q, c)
        rows.append({"condition": c.cid, "qid": q.qid, "main": prompts.main_messages(q, cue),
                     "probe": prompts.probe_messages(q, cue, study.probe_format.get(q.kind, prompts.PROBE_FORMAT)),
                     "verify": prompts.verify_messages(q, q.gold)})
    write_jsonl(rd.file("prompt_examples.jsonl"), rows)
