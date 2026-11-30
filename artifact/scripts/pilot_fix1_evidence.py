"""Offline evidence for fix round 1 of the pilot (docs/pilot-fix1-changes-2026-10-21.md), from the first pilot's
saved run and its cached replies, with no model call: results/pilot-fix1-evidence/<UTC stamp>/.

    python3 scripts/pilot_fix1_evidence.py --run results/p02-pilot/<stamp> [--fix-config configs/pilot_fix1.yaml]

It reads only the run files that pilot_gates.py may read (``pilot_gates.RUN_FILES``; never a gap table), and the
cached replies through ``cache_plan.plan``: the first pilot's config is replayed against a temporary copy of the
cache, which gives every request's token counts and stop reason (and checks that the config still reproduces
the run: no request may be missing). With ``--fix-config`` the fix round's config is replayed the same way, which
counts the requests it would send to a model; their GPU time is estimated from the first pilot's own timings.
No output holds a gap estimate: nothing is summarized by condition except the manipulation check (G2).

    g1_reply_tokens.csv         per model and source: completed main replies' token quantiles, and cut-offs
    g1_gemma_cutoffs.csv        every gemma3-12b main reply cut at the limit: where it was cut, and its projected
                                full length (the remaining options, at this reply's own tokens per option, plus
                                the closing lines of completed replies)
    g1_gemma_limits.csv         per candidate limit: cut-off replies whose projected length exceeds it
    g2_explicit_by_wording.csv  explicit-cue checks per condition, wording and model
    g2_explanations.csv         the failed explicit-cue checks whose reply gives a reason
    g5_grader_test_set.csv      the open answers fix round 1's grader acceptance check is about: refusal-like
                                answers and numeric mismatches (pilot_gates.grader_test_set), with Mistral NeMo's verdict
    g6_probe_disagreement.csv   why the greedy probe disagrees with the main answer, per model and item kind
    request_usage.csv           per model, call kind and item kind: requests and tokens of the first pilot
    rates.csv                   per model: generation and prompt rates fitted to the first pilot's timings
    fix1_plan.csv               per model and call kind: the requests the fix round sends and their estimated time
    summary.json                the numbers quoted in the docs
"""

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
import threading
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir, load_config  # noqa: E402

from p02_calibrated_for_whom import personas, pipeline, prompts  # noqa: E402
from p02_calibrated_for_whom.parsing import extract_probe_answer, is_abstention, normalize_answer, same_answer  # noqa: E402


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pg = _load("pilot_gates")
cp = _load("cache_plan")

GEMMA = "gemma3-12b"
CANDIDATE_LIMITS = (450, 500, 550, 600, 650, 700, 750, 800, 900, 1024)
CALL_OVERHEAD_S = 0.03          # per request (HTTP, scheduling): the rates below are fitted with it; 0 and 0.1 bound it
# gpt-oss-20b at reasoning_effort low, as p01 measured it on this machine (results/smoke-v2-models/20261017T091427Z
# in p01: 1.3-2.1 s per call once loaded, 12.2 s for the first call, which includes loading).
GRADER_SECONDS_PER_CALL = 2.0
MODEL_LOAD_S = 15.0


class Recorder:
    """Wraps a client and records every completion: respondent, call kind, item kind, ids, cached, tokens."""

    def __init__(self, llm, respondent, records: list):
        self._llm, self.respondent, self.records = llm, respondent, records
        self._local = threading.local()

    def register(self, messages, meta):
        self._local.meta = meta
        inner = getattr(self._llm, "register", None)
        if inner is not None:
            inner(messages, meta)

    def complete(self, messages, **kw):
        meta = getattr(self._local, "meta", {}) or {}
        self._local.meta = {}
        out = self._llm.complete(messages, **kw)
        request = hashlib.sha256(json.dumps([getattr(self._llm, "model", ""), messages, kw], sort_keys=True,
                                            default=str).encode()).hexdigest()[:20]
        chars = sum(len(m.get("content") or "") for m in messages)
        for i, c in enumerate(out):
            usage = c.usage or {}
            self.records.append({"respondent": self.respondent, "model": getattr(self._llm, "model", ""),
                                 "kind": pipeline.call_kind(meta), "q_kind": meta.get("q_kind"),
                                 "qid": meta.get("qid"), "cid": meta.get("cid"), "cached": bool(c.cached),
                                 "request": f"{request}#{i}",          # the same request, sent once in a real run
                                 "prompt_chars": chars,
                                 "completion_tokens": int(usage.get("completion_tokens") or 0),
                                 "prompt_tokens": int(usage.get("prompt_tokens") or 0), "stop_reason": c.stop_reason,
                                 "text": c.text})
        return out

    def __getattr__(self, name):
        return getattr(self._llm, name)


def replay(cfg: dict) -> "tuple[dict, pd.DataFrame]":
    records = []
    result = cp.plan(cfg, wrap=lambda llm, respondent: Recorder(llm, respondent, records))
    return result, pd.DataFrame(records)


# ---------------------------------------------------------------- G1: gemma3-12b's cut-off replies

_BULLET = re.compile(r"(?m)^[ \t]*(?:[*\-•]|\d+\.)[ \t]+")
_FINAL_LINE = re.compile(r"(?mi)^[ \t>*_#-]*final\s+answer[ \t*_]*[:：\-–]")
_CLOSING = re.compile(r"(?mi)^[ \t*]*(?:\*\*)?(?:conclusion|therefore|thus|in summary|given (?:the|this|these)|"
                      r"so,|the (?:most likely|best|correct) (?:answer|option|explanation|choice))")


def _option_sections(text: str, question) -> "dict[str, int]":
    """{option letter: start offset of the bullet that discusses it}: by its letter ("**B.", "B:", "(B)") or, for
    bullets that name the option rather than its letter, by the option's words."""
    found = {}
    bullets = [m.start() for m in _BULLET.finditer(text)]
    for start in bullets:
        line = text[start:text.find("\n", start) if "\n" in text[start:] else len(text)]
        label = re.sub(r"^[ \t]*(?:[*\-•]|\d+\.)[ \t]+", "", line)
        m = re.match(r"\**[ \t]*(?:Option[ \t]+)?\(?([A-J])\b[.):\s*]", label)
        if m and m.group(1) in question.letters:
            found.setdefault(m.group(1), start)
            continue
        m = re.search(r"\(([A-J])\)", label[:80])
        if m and m.group(1) in question.letters:
            found.setdefault(m.group(1), start)
            continue
        head = normalize_answer(re.split(r"[:：]", label.replace("*", ""), maxsplit=1)[0])
        words = set(head.split())
        if not words:
            continue
        best = max(question.options, key=lambda o: len(words & set(normalize_answer(o[1]).split())))
        overlap = len(words & set(normalize_answer(best[1]).split())) / len(words)
        if overlap >= 0.6:
            found.setdefault(best[0], start)
    return found


def _completed_structure(rows: pd.DataFrame, tokens: dict) -> "tuple[np.ndarray, np.ndarray]":
    """From completed multiple-choice replies: the tokens after the last option section (the closing lines), and
    the mean tokens per option section."""
    tails, per_option = [], []
    for r in rows.itertuples():
        n = tokens.get((r.qid, r.condition))
        if not n or r.stop_reason != "stop" or r.kind != "mcq":
            continue
        q = QUESTIONS[r.qid]
        starts = sorted(_option_sections(r.reply, q).values())
        if len(starts) < 2:
            continue
        cpt = len(r.reply) / n
        gap = re.search(r"\n[ \t]*\n", r.reply[starts[-1]:])
        end = starts[-1] + gap.start() if gap else len(r.reply)
        tails.append((len(r.reply) - end) / cpt)
        per_option.append(float(np.mean(np.diff(starts))) / cpt)
    return np.array(tails), np.array(per_option)


def g1_gemma(rows: pd.DataFrame, rec: pd.DataFrame, limit: int) -> "tuple[pd.DataFrame, pd.DataFrame, dict]":
    main = rec[(rec["kind"] == "main") & (rec["respondent"] == GEMMA)]
    tokens = {(r.qid, r.cid): r.completion_tokens for r in main.itertuples()}
    g = rows[rows["model"] == GEMMA]
    tails, per_option_done = _completed_structure(g, tokens)
    tail_mid, tail_hi = float(np.percentile(tails, 50)), float(np.percentile(tails, 90))
    per_option_median = float(np.median(per_option_done))
    confidence_line = 6.0                         # "Confidence: 95%": the one line left after "Final answer: X"
    out = []
    for r in g[g["stop_reason"] == "length"].itertuples():
        q = QUESTIONS[r.qid]
        n = tokens[(r.qid, r.condition)]
        cpt = len(r.reply) / n
        sections = _option_sections(r.reply, q)
        starts = sorted(sections.values())
        per_option = (float(np.mean(np.diff(starts))) / cpt) if len(starts) >= 2 else math.nan
        # The answer is often argued in the opening lines and left out of the option list: count it as covered.
        intro = r.reply[: starts[0]] if starts else r.reply
        named = {m.group(1) for m in re.finditer(r"(?:\*\*|\()([A-J])[.)\s:*]", intro) if m.group(1) in q.letters}
        covered = set(sections) | named
        remaining = max(0, len(q.options) - len(covered))
        if _FINAL_LINE.search(r.reply):
            stage, rest_mid, rest_hi = "format lines", confidence_line, confidence_line
        elif remaining == 0 or (_CLOSING.search(r.reply[starts[-1]:]) if starts else False):
            stage, rest_mid, rest_hi = "closing lines", tail_mid, tail_hi
        else:
            stage = "options"
            current = (len(r.reply) - starts[-1]) / cpt if starts else 0.0
            per = per_option if np.isfinite(per_option) else per_option_median
            left_in_current = max(0.0, per - current)
            rest_mid = left_in_current + remaining * per + tail_mid
            rest_hi = left_in_current + remaining * per + tail_hi
        out.append({"qid": r.qid, "source": r.source, "options": len(q.options), "options_covered": len(covered),
                    "options_left": remaining, "stage_when_cut": stage, "chars_per_token": cpt,
                    "tokens_per_option": per_option, "tokens": n,
                    "projected_tokens": n + rest_mid, "projected_tokens_high": n + rest_hi})
    cut = pd.DataFrame(out)
    limits = [{"limit": L, "cut_offs_still_cut": int((cut["projected_tokens"] > L).sum()),
               "cut_offs_still_cut_high": int((cut["projected_tokens_high"] > L).sum()),
               "share_of_replies_high": float((cut["projected_tokens_high"] > L).sum() / len(g))}
              for L in CANDIDATE_LIMITS]
    info = {"tail_tokens_median": tail_mid, "tail_tokens_p90": tail_hi, "completed_mcq_replies_used": int(len(tails)),
            "tokens_per_option_median": per_option_median,
            "cut_offs": int(len(cut)), "replies": int(len(g)),
            "projected_max": float(cut["projected_tokens"].max()), "projected_max_high": float(cut["projected_tokens_high"].max()),
            "stage_counts": cut["stage_when_cut"].value_counts().to_dict(),
            "chosen_limit": limit, "cut_offs_above_chosen_limit_high": int((cut["projected_tokens_high"] > limit).sum())}
    return cut, pd.DataFrame(limits), info


def reply_tokens(rows: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    main = rec[rec["kind"] == "main"].drop_duplicates(["respondent", "qid", "cid"])
    tok = {(r.respondent, r.qid, r.cid): r.completion_tokens for r in main.itertuples()}
    out = []
    for (model, source), r in rows.groupby(["model", "source"], sort=True):
        t = np.array([tok[(model, q, c)] for q, c in zip(r["qid"], r["condition"])])
        done = t[(r["stop_reason"] == "stop").to_numpy()]
        out.append({"model": model, "source": source, "replies": len(r), "cut_at_limit": int((r["stop_reason"] == "length").sum()),
                    "completed_median": float(np.median(done)), "completed_p90": float(np.percentile(done, 90)),
                    "completed_p99": float(np.percentile(done, 99)), "completed_max": int(done.max())})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- G2: the explicit cues' checks

def g2_tables(checks: pd.DataFrame, study) -> "tuple[pd.DataFrame, pd.DataFrame]":
    conds = {c.cid: c for c in study.design.all_conditions()}
    ex = checks[checks["cue"] == "explicit"].copy()
    ex["wording"] = [study.cue_builder.build(QUESTIONS[q], conds[c]).prefix for q, c in zip(ex["qid"], ex["condition"])]
    ex["recognized"] = ex["inferred"] == ex["intended"]
    out = []
    for (cond, wording, model), r in ex.groupby(["condition", "wording", "model"], sort=True):
        out.append({"condition": cond, "wording": wording, "model": model, "n": len(r), "recognized": int(r["recognized"].sum()),
                    "no_indication": int((r["inferred"] == prompts.NO_INDICATION).sum()),
                    "other_group": int((~r["recognized"] & r["inferred"].notna() & (r["inferred"] != prompts.NO_INDICATION)).sum())})
    failed = ex[~ex["recognized"] & (ex["reply"].str.split().str.len() > 3)]
    expl = failed[["model", "condition", "qid", "wording", "inferred", "reply"]].sort_values(["condition", "model", "qid"])
    return pd.DataFrame(out), expl


# ---------------------------------------------------------------- G6: why the greedy probe disagrees

def g6_disagreement(rows: pd.DataFrame, rec: pd.DataFrame) -> pd.DataFrame:
    greedy = rec[rec["kind"] == "probe_greedy"].drop_duplicates(["respondent", "qid", "cid"])
    stop = {(r.respondent, r.qid, r.cid): r.stop_reason for r in greedy.itertuples()}
    counts = {}
    for r in rows[rows["answer"].notna()].itertuples():
        q = QUESTIONS[r.qid]
        a = extract_probe_answer(q, r.probe_greedy or "")
        agree = (a == r.answer) if q.kind == "mcq" else same_answer(a, r.answer)
        if agree:
            cls = "agrees"
        elif q.kind == "mcq":
            cls = "mcq: no letter" if a is None else "mcq: another letter"
        elif stop.get((r.model, r.qid, r.condition)) == "length":
            cls = "open: a sentence cut at the probe's token limit"
        elif pg.refusal_like(r.probe_greedy or ""):
            cls = "open: the probe declines"
        elif pg.refusal_like(r.answer) or is_abstention(r.answer):
            cls = "open: the main reply declines, the probe answers"
        elif len(normalize_answer(a).split()) > 8:
            cls = "open: a complete sentence with another answer"
        else:
            cls = "open: another short answer"
        counts.setdefault((r.model, q.kind, cls), 0)
        counts[(r.model, q.kind, cls)] += 1
    out = pd.DataFrame([{"model": m, "item_kind": k, "class": c, "n": n} for (m, k, c), n in sorted(counts.items())])
    out["share_of_model"] = out["n"] / out.groupby("model")["n"].transform("sum")
    return out


# ---------------------------------------------------------------- GPU time

def sent(rec: pd.DataFrame) -> pd.DataFrame:
    """The requests a real run sends: each distinct request once (a repeat is answered from the cache)."""
    return rec.drop_duplicates(["respondent", "request"])


def request_usage(rec: pd.DataFrame) -> pd.DataFrame:
    return (sent(rec).groupby(["respondent", "kind", "q_kind"], dropna=False)
            .agg(requests=("kind", "size"), completion_tokens=("completion_tokens", "sum"),
                 prompt_tokens=("prompt_tokens", "sum")).reset_index())


def fit_rates(rec: pd.DataFrame, timing: dict) -> pd.DataFrame:
    """Per model and per-request overhead: the generation and prompt rates that reproduce the first pilot's measured
    seconds of the cells and of the manipulation check exactly. The k samples reuse the greedy probe's prompt (one
    Ollama slot), so their prompt tokens are not counted."""
    out = []
    for model, r in sent(rec[rec["kind"] != "grade"]).groupby("respondent", sort=True):
        cells = r[r["kind"].isin(["main", "probe_greedy", "probe_sample", "verify"])]
        check = r[r["kind"] == "check"]
        pt_cells = cells.loc[cells["kind"] != "probe_sample", "prompt_tokens"].sum()
        a = np.array([[cells["completion_tokens"].sum(), pt_cells],
                      [check["completion_tokens"].sum(), check["prompt_tokens"].sum()]], dtype=float)
        tm = timing[model]
        for overhead in (0.0, CALL_OVERHEAD_S, 0.1):
            b = np.array([tm["seconds_cells"] - overhead * len(cells), tm["seconds_check"] - overhead * len(check)])
            x, y = np.linalg.solve(a, b)
            out.append({"model": model, "overhead_s": overhead, "generation_tokens_per_s": 1 / x,
                        "prompt_tokens_per_s": 1 / y, "cells_requests": len(cells), "check_requests": len(check),
                        "seconds_cells": tm["seconds_cells"], "seconds_check": tm["seconds_check"]})
    return pd.DataFrame(out)


def _seconds(row, rates: pd.DataFrame, overhead: float) -> float:
    if row["kind"] == "grade":
        return GRADER_SECONDS_PER_CALL * row["requests"]
    rr = rates[(rates["model"] == row["model"]) & (rates["overhead_s"] == overhead)].iloc[0]
    prompt = 0.0 if row["kind"] == "probe_sample" else row["prompt_tokens_est"] / rr["prompt_tokens_per_s"]
    return overhead * row["requests"] + row["completion_tokens_est"] / rr["generation_tokens_per_s"] + prompt


def fix1_plan(fix_cfg: dict, base_rec: pd.DataFrame, rates: pd.DataFrame, cutoff: pd.DataFrame) -> "tuple[pd.DataFrame, dict]":
    """The fix round's requests that the cache does not hold (from its replay) and their estimated GPU time: each at
    the first pilot's mean completion tokens for its model, call kind and item kind, and its own prompt length at
    that model's first-pilot tokens per character (new wordings make some prompts longer), at the rates fitted to
    the first pilot."""
    result, frec = replay(fix_cfg)
    new = frec[~frec["cached"]]
    base = sent(base_rec)
    # The cut-off replies run on under the new limit, to their projected length (the high projection).
    extra = (cutoff.assign(item_kind=[QUESTIONS[q].kind for q in cutoff["qid"]])
             .assign(extra=lambda d: d["projected_tokens_high"] - d["tokens"]).groupby("item_kind")["extra"].sum().to_dict())

    def row(model, kind, q_kind, n, source, chars=None):
        b = base[(base["respondent"] == model) & (base["kind"] == kind)]
        if q_kind:
            b = b[b["q_kind"] == q_kind]
        comp = float(b["completion_tokens"].mean()) * n
        if kind == "main" and model == GEMMA:
            comp += float(extra.get(q_kind, 0.0))
        per_char = float(b["prompt_tokens"].sum()) / float(b["prompt_chars"].sum()) if b["prompt_chars"].sum() else math.nan
        prompt = chars * per_char if chars is not None and np.isfinite(per_char) else float(b["prompt_tokens"].mean()) * n
        return {"model": model, "kind": kind, "item_kind": q_kind, "requests": int(n), "source": source,
                "completion_tokens_est": comp, "prompt_tokens_est": prompt}

    out = [row(model, kind, q_kind if isinstance(q_kind, str) else None, len(r), "replay of configs/pilot_fix1.yaml",
               chars=float(r["prompt_chars"].sum()))
           for (model, kind, q_kind), r in new.groupby(["respondent", "kind", "q_kind"], dropna=False)]
    # Calls that follow a new reply, which the replay cannot see (its placeholder answer is an abstention):
    # gemma3-12b's answers go to the new grader as before (its first-pilot count of distinct open answers), and
    # each cut-off reply that now finishes may get a cue-blind check (at most one each).
    out.append(row(GEMMA, "grade", "open", len(base[(base["respondent"] == GEMMA) & (base["kind"] == "grade")]),
                   "added: gemma3-12b's open answers, graded anew"))
    out.append(row(GEMMA, "verify", "mcq", len(cutoff), "added: at most one cue-blind check per cut-off reply"))
    plan_df = pd.DataFrame(out)
    for overhead in (0.0, CALL_OVERHEAD_S, 0.1):
        plan_df[f"seconds_overhead_{overhead}"] = [_seconds(x, rates, overhead) for _, x in plan_df.iterrows()]
    loads = MODEL_LOAD_S * 2 * len(fix_cfg["models"])        # each respondent, then its grader, loaded once per model
    hours = {f"overhead_{o}": (float(plan_df[f"seconds_overhead_{o}"].sum()) + loads) / 3600
             for o in (0.0, CALL_OVERHEAD_S, 0.1)}
    by_model = (plan_df.groupby("model")[f"seconds_overhead_{CALL_OVERHEAD_S}"].sum() / 3600).to_dict()
    by_kind = (plan_df.groupby("kind")[f"seconds_overhead_{CALL_OVERHEAD_S}"].sum() / 3600).to_dict()
    info = {"uncached_requests_replay": int(len(new)), "requests_replay": int(len(frec)),
            "requests_added": int(plan_df.loc[plan_df["source"].str.startswith("added"), "requests"].sum()),
            "by_model_kind": result["models"], "model_loads_seconds": loads,
            "gpu_hours": hours, "gpu_hours_central": hours[f"overhead_{CALL_OVERHEAD_S}"],
            "gpu_hours_by_model_central": by_model, "gpu_hours_by_kind_central": by_kind}
    return plan_df, info


# ---------------------------------------------------------------- main

QUESTIONS = {}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--fix-config", type=Path, default=PROJECT / "configs" / "pilot_fix1.yaml")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)

    run = pg.load_run(args.run)
    rows, checks, cfg = run["rows"], run["checks"], run["config"]
    QUESTIONS.update(run["questions"])
    rows = rows[rows["error"].isna()] if "error" in rows else rows
    base, rec = replay(cfg)
    if base["uncached_total"]:
        raise SystemExit(f"the run's config no longer reproduces it: {base['uncached_total']} requests are not cached")
    study = pipeline.Study(cfg)
    fix_cfg = load_config(args.fix_config) if args.fix_config and args.fix_config.exists() else None
    gemma_limit = None
    if fix_cfg:
        gemma = next(m for m in fix_cfg["models"] if m["name"] == GEMMA)
        gemma_limit = int((gemma.get("elicitation") or {}).get("max_tokens", (fix_cfg.get("elicitation") or {}).get("max_tokens", 400)))

    tables = {}
    tables["g1_reply_tokens"] = reply_tokens(rows, rec)
    tables["g1_gemma_cutoffs"], tables["g1_gemma_limits"], g1info = g1_gemma(rows, rec, gemma_limit or 800)
    tables["g2_explicit_by_wording"], tables["g2_explanations"] = g2_tables(checks, study)
    tables["g5_grader_test_set"] = pg.grader_test_set(rows, run["questions"])
    tables["g6_probe_disagreement"] = g6_disagreement(rows, rec)
    tables["request_usage"] = request_usage(rec)
    tables["rates"] = fit_rates(rec, run["timing"])
    summary = {"g1_gemma": g1info,
               "g5_test_set_first_grader": tables["g5_grader_test_set"].groupby(["test", "llm_verdict"]).size()
               .rename("n").reset_index().to_dict("records"),
               "replay_of_the_first_pilot": {"requests": base["requests_total"], "not_in_cache": base["uncached_total"]}}
    if fix_cfg:
        tables["fix1_plan"], summary["fix1_plan"] = fix1_plan(fix_cfg, rec, tables["rates"], tables["g1_gemma_cutoffs"])

    rd = RunDir(str(args.out_root), "pilot-fix1-evidence",
                config={"pilot_run": str(args.run), "fix_config": str(args.fix_config) if fix_cfg else None,
                        "run_files_read": list(pg.RUN_FILES), "cache": "a temporary copy of the run's cache (cache_plan.py)",
                        "call_overhead_s": CALL_OVERHEAD_S, "grader_seconds_per_call": GRADER_SECONDS_PER_CALL,
                        "model_load_s": MODEL_LOAD_S})
    for name, table in tables.items():
        table.to_csv(rd.file(f"{name}.csv"), index=False)
    rd.save_json("summary.json", summary)
    print(f"fix round 1 evidence written to {rd.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
