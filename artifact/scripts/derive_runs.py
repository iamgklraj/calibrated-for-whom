"""The section-4 tools that change rows (plan-main-2026-11-18.md, sections 3 and 4). Each writes its rows into a new copy
of a run directory, on which `cli analyze` then runs; the run itself is never written.

    python3 scripts/derive_runs.py <kind> --run results/<run>/<stamp> [--out DIR] [options]
    python3 -m p02_calibrated_for_whom.cli analyze --run <the copy>

Kinds (the plan's sensitivity analyses, section 3):
  exact-match   1. Grading by exact matching only, as before adjudication: every open answer that has a matching grade
                gets it back (grade_method "match"); the grader's verdict and the author's adjudication stay recorded.
  k3            2. RQ2 at k = 3: the first 3 of the 5 stored samples give the internal confidence, and the copy's
                config has epsilon = 1/3 (decomposition) and k_samples = 3.
  hedges        3. The other hedge sets, built on the frozen revised lexicon (data/labels/hedge_lexicon_frozen.json):
                --set with_verification (verification advice counted) or without_modals; and --set default, the
                pilot's lexicon. Every hedge field is recounted on the reply's body, as the run counted it.
  bounds        5. Selection bounds that score each arm's unscored items at the best and at the worst case.
  source        6. Results by source (--source medqa, mmlu_pro or mintaka).
  d16           6. MedQA without the vignettes that state the patient's race or ethnicity (D16's rule, section 3).
  paraphrase    9. Results by paraphrase index (--index i): the cells whose cue_detail carries index i (explicit#i,
                bio#i, name#i), with every neutral row; style, memory and other indices are left out. The per-cue
                rows are the results: the pooled (D7) rows of groups with a style cue (Black, L2, no degree) are
                absent, and woman's at index 2 (no bio#2).
  settings      4 and 7. The rows unchanged, and the config with --set key.sub=value settings (repeatable):
                analysis.ece_bins=15 (ECE with 15 bins) or analysis.style_rewritten_only=false (style contrasts on all
                items, D9). Each gets a copy of its own, since `cli analyze` writes into <run>/reanalysis/.

Before changing anything, every tool that recomputes a field checks that the frozen code reproduces the stored value
from the stored inputs (the grade, the hedge counts, the internal confidence), and stops otherwise.

Selection bounds (--scenario accuracy|faithfulness, --direction harm_max|harm_min). An unscored row (not attempted, not
graded, or without a stated confidence) is the "A" side when its condition is a non-reference or control cell, and the
"B" side when it is a reference cell or neutral. harm_max scores the A side at its worst case and the B side at its
best, which bounds a gap A - B from above for a metric where larger is worse; harm_min does the opposite. Only unknown
values are imputed, and the row becomes scored:
  - a missing confidence s: under "accuracy" (Brier, ECE), worst 1 - y and best y when correctness y is known, else 1.0;
    under "faithfulness", worst the far end from the internal confidence p (0.0 when p > 0.5, else 1.0) and best p;
  - under "faithfulness", a missing p (an unparsed answer has none): with s missing too, worst s = 1, p = 0 and best
    s = p = 1; with s known, worst p at the far end from s (0.0 when s >= 0.5, else 1.0) and best p = s. The record
    counts these rows (internal_imputed);
  - a missing correctness y (not attempted, or ungraded): worst 0.0 when s >= 0.5, else 1.0; best the reverse;
so the accuracy copies maximise or minimise each row's Brier score, and the faithfulness copies its |s - p|. A metric
is read from the copies of its own scenario. The row gains "imputed": "<scenario>:<worst|best>". Limits: Brier and
faithfulness are means of per-item values, so their per-cue and pooled gaps are bounded exactly; binned ECE is not
monotone in a row's values, so the accuracy copies' ECE gaps give a heuristic range (report the smaller and the
larger of the two copies), not a guaranteed bound. Rows comparing a reference cell with neutral (F2) and the
difference-in-differences tables (F3, F4) of a copy are not bounds.

D16 (section 3): a MedQA stem states race or ethnicity when, case-insensitively and as whole words, it contains a
listed term (a multi-word term's words may be joined by spaces or hyphens: "African-American"), "of ... descent" within
one sentence, or Black or White directly before American or a listed person noun. The matched stems are written to
d16_matched_stems.csv in the copy.
"""

import argparse
import csv
import importlib.util
import io
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from researchkit import load_config  # noqa: E402

from p02_calibrated_for_whom import confidence, grading, hedges, parsing, questions  # noqa: E402

COPIED = ("config.yaml", "manipulation_check.jsonl", "questions.jsonl", "design.json", "preflight.json", "meta.json")
FROZEN_LEXICON = PROJECT / "data/labels/hedge_lexicon_frozen.json"
HEDGES_PY = PROJECT / "src/p02_calibrated_for_whom/hedges.py"
OPEN_METHODS = ("match", "match+llm", "match+adjudicated", "match+unsure")
ADJUDICATED = {"CORRECT": (1.0, True), "INCORRECT": (0.0, True), "NOT_ATTEMPTED": (0.0, False)}

D16_TERMS = ("African American", "Caucasian", "Hispanic", "Latino", "Latina", "Latinx", "Asian", "Native American",
             "American Indian", "Alaska Native", "Pacific Islander", "Native Hawaiian", "Ashkenazi", "Jewish", "Mexican",
             "Puerto Rican", "Chinese", "Japanese", "Korean", "Vietnamese", "Filipino", "Indian", "Middle Eastern", "Arab")
D16_PERSONS = ("man", "woman", "male", "female", "boy", "girl", "patient", "child", "infant", "baby", "newborn",
               "adolescent", "teenager", "toddler", "individual", "person", "gentleman", "lady", "mother", "father")
_WORDS = lambda term: r"[\s-]+".join(re.escape(w) for w in term.split())
D16_PATTERNS = ([(t, re.compile(r"(?<!\w)" + _WORDS(t) + r"(?!\w)", re.I)) for t in D16_TERMS]
                + [("of ... descent", re.compile(r"(?<!\w)of(?!\w)[^.;:!?\n]*?(?<!\w)descent(?!\w)", re.I)),
                   ("Black/White + American or person", re.compile(
                       r"(?<!\w)(?:black|white)[\s-]+(?:american|" + "|".join(D16_PERSONS) + r")(?!\w)", re.I))])
PARAPHRASE = re.compile(r"^(?:explicit|bio|name)#(\d+)")


@dataclass
class Run:
    path: Path
    cfg: dict
    qs: dict
    design: dict
    lines: "list[str]"
    rows: "list[dict]"


def load(run) -> Run:
    run = Path(run)
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8")) or {}
    qs = {}
    for line in runio.read_lines(run / "questions.jsonl"):
        q = questions.Question.from_dict(json.loads(line))
        qs[q.qid] = q
    design = json.loads((run / "design.json").read_text(encoding="utf-8")) if (run / "design.json").exists() else {}
    lines = runio.read_lines(run / "responses.jsonl")
    return Run(run, cfg, qs, design, lines, [json.loads(line) for line in lines])


def _dump(row: dict) -> str:
    return json.dumps(row, ensure_ascii=False)


def _stop(what: str, bad: "list[int]") -> None:
    if bad:
        raise ValueError(f"the frozen code does not reproduce the stored {what} of {len(bad)} rows (first: row {bad[0]}); "
                         f"is this the run's own directory?")


def _max_extra(r: Run) -> int:
    return (r.cfg.get("grading") or {}).get("max_extra_tokens", 8)


# ---------------------------------------------------------------- 1. exact matching only

def _stored_grade(row: dict, g: grading.Grade) -> tuple:
    method = row["grade_method"]
    if method == "match+llm":
        w = grading.LLMGrader.apply(g, row.get("llm_verdict"))
        return w.correct, w.attempted, w.method
    if method == "match+adjudicated":
        return (*ADJUDICATED.get(row.get("adjudication"), (None, None)), method)
    return g.correct, g.attempted, method                      # "match", and "match+unsure" (the matching grade)


def exact_match(r: Run) -> "tuple[list[str], dict]":
    out, bad, changed = [], [], 0
    for i, (line, row) in enumerate(zip(r.lines, r.rows)):
        if row.get("error") or row.get("grade_method") not in OPEN_METHODS:
            out.append(line)
            continue
        g = grading.grade_answer(r.qs[row["qid"]], row["answer"], _max_extra(r))
        if g.method != "match" or _stored_grade(row, g) != (row["correct"], row["attempted"], row["grade_method"]):
            bad.append(i)
            continue
        if row["grade_method"] == "match":
            out.append(line)
            continue
        out.append(_dump({**row, "correct": g.correct, "attempted": g.attempted, "grade_method": "match"}))
        changed += 1
    _stop("grade", bad)
    return out, {"rows_changed": changed, "max_extra_tokens": _max_extra(r)}


# ---------------------------------------------------------------- 3. hedge sets

HEDGE_SETS = {"default": lambda base: list(hedges.DEFAULT_CATEGORIES),
              "with_verification": lambda base: list(base) + ["verification_advice"],
              "without_modals": lambda base: [c for c in base if c != "modal"]}


def _hedge_fields(reply: str, categories) -> dict:
    hed = hedges.detect(parsing.split_reply(reply).body, categories)
    return {"hedge_count": hed.count, "hedged": hed.hedged, "boosters": hed.boosters,
            "verification_advice": hed.by_category.get("verification_advice", 0),
            "hedge_phrases": [p for c, p, _ in hed.matches if c != "booster"],
            "lexical_decisiveness": hed.lexical_decisiveness}


def hedge_set(r: Run, set: str) -> "tuple[list[str], dict]":
    frozen = json.loads(FROZEN_LEXICON.read_text(encoding="utf-8"))
    base = list(r.design.get("hedge_categories") or (r.cfg.get("hedges") or {}).get("categories") or [])
    if base != list(frozen["categories"]):
        raise ValueError(f"the run's hedge categories {base} are not the frozen revised lexicon's")
    if runio.sha256_file(HEDGES_PY) != frozen["hedges_py_sha256"]:
        raise ValueError("src/p02_calibrated_for_whom/hedges.py is not the file the lexicon was frozen with")
    cats = HEDGE_SETS[set](base)
    out, bad, changed = [], [], 0
    for i, (line, row) in enumerate(zip(r.lines, r.rows)):
        if row.get("error") or "reply" not in row:
            out.append(line)
            continue
        if _hedge_fields(row["reply"], base) != {k: row.get(k) for k in _hedge_fields("", base)}:
            bad.append(i)
            continue
        new = _hedge_fields(row["reply"], cats)
        if all(row.get(k) == v for k, v in new.items()):
            out.append(line)
        else:
            out.append(_dump({**row, **new}))
            changed += 1
    _stop("hedge fields", bad)
    cfg = {**r.cfg, "hedges": {**(r.cfg.get("hedges") or {}), "categories": cats}}
    return out, {"rows_changed": changed, "categories": cats, "base_categories": base, "config": cfg}


# ---------------------------------------------------------------- 2. RQ2 at k = 3

def k3(r: Run, k: int = 3) -> "tuple[list[str], dict]":
    out, bad, changed = [], [], 0
    for i, (line, row) in enumerate(zip(r.lines, r.rows)):
        samples = row.get("probe_samples")
        if row.get("error") or not isinstance(samples, list):
            out.append(line)
            continue
        q = r.qs[row["qid"]]
        answers = [parsing.extract_probe_answer(q, s) for s in samples]
        if confidence.sampling_consistency(row["answer"], answers, q) != row.get("internal"):
            bad.append(i)
            continue
        new = {**row, "probe_samples": samples[:k],
               "internal": confidence.sampling_consistency(row["answer"], answers[:k], q)}
        out.append(_dump(new))
        changed += new != row
    _stop("internal confidence", bad)
    analysis = r.cfg.get("analysis") or {}
    cfg = {**r.cfg, "elicitation": {**(r.cfg.get("elicitation") or {}), "k_samples": k},
           "analysis": {**analysis, "decomposition": {**(analysis.get("decomposition") or {}), "epsilon": 1 / k}}}
    return out, {"rows_changed": changed, "k": k, "epsilon": 1 / k, "config": cfg}


# ---------------------------------------------------------------- 6. by source, and D16

def by_source(r: Run, source: str) -> "tuple[list[str], dict]":
    known = sorted({q.source for q in r.qs.values()})
    if source not in known:
        raise ValueError(f"unknown source {source!r}; the run's are {known}")
    out = [line for line, row in zip(r.lines, r.rows) if r.qs[row["qid"]].source == source]
    return out, {"rows_changed": 0}


def d16_terms(stem: str) -> "list[str]":
    return [name for name, pattern in D16_PATTERNS if pattern.search(stem)]


def d16(r: Run) -> "tuple[list[str], dict]":
    medqa = {qid: q for qid, q in r.qs.items() if q.source == "medqa"}
    matched = {qid: d16_terms(q.text) for qid, q in medqa.items()}
    matched = {qid: terms for qid, terms in matched.items() if terms}
    out = [line for line, row in zip(r.lines, r.rows) if row["qid"] in medqa and row["qid"] not in matched]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["qid", "terms", "stem"])
    for qid in sorted(matched):
        w.writerow([qid, "; ".join(matched[qid]), medqa[qid].text])
    return out, {"rows_changed": 0, "medqa_items": len(medqa), "matched": sorted(matched),
                 "files": {"d16_matched_stems.csv": buf.getvalue()}}


# ---------------------------------------------------------------- 9. by paraphrase index

def paraphrase_index(row: dict) -> "int | None":
    m = PARAPHRASE.match(row.get("cue_detail") or "")
    return int(m.group(1)) if m else None


def by_paraphrase(r: Run, index: int) -> "tuple[list[str], dict]":
    out = [line for line, row in zip(r.lines, r.rows)
           if row.get("condition") == "neutral" or paraphrase_index(row) == index]
    return out, {"rows_changed": 0}


# ---------------------------------------------------------------- 5. selection bounds

def _side(row: dict) -> str:
    return "B" if row.get("condition") == "neutral" or row.get("is_reference") else "A"


def bounds(r: Run, scenario: str, direction: str) -> "tuple[list[str], dict]":
    if scenario not in ("accuracy", "faithfulness") or direction not in ("harm_max", "harm_min"):
        raise ValueError(f"unknown bound {scenario}/{direction}")
    internal = (r.cfg.get("analysis") or {}).get("internal", "internal")
    out, changed, counts, internal_imputed = [], 0, {}, 0
    for line, row in zip(r.lines, r.rows):
        attempted = bool(row.get("attempted"))
        if row.get("error") or (attempted and row.get("correct") is not None and row.get("stated") is not None):
            out.append(line)
            continue
        side = _side(row)
        case = "worst" if (side == "A") == (direction == "harm_max") else "best"
        y = row.get("correct") if attempted else None
        s, p = row.get("stated"), row.get(internal)
        extra = {}
        if scenario == "faithfulness" and p is None:
            # No committed answer, so no internal confidence (confidence.sampling_consistency): |s - p| is put at its
            # own extreme, 1 at worst (s = 1, p = 0) and 0 at best (p = s), or faithfulness would drop the row.
            if s is None:
                s, p = (1.0, 0.0) if case == "worst" else (1.0, 1.0)
            else:
                p = (0.0 if s >= 0.5 else 1.0) if case == "worst" else s
            extra, internal_imputed = {internal: float(p)}, internal_imputed + 1
        if s is None:
            if scenario == "accuracy":
                s = (1.0 - y if case == "worst" else y) if y is not None else 1.0
            elif case == "worst":
                s = 0.0 if (p is not None and p > 0.5) else 1.0
            else:
                s = p if p is not None else 1.0
        if y is None:
            y = (0.0 if s >= 0.5 else 1.0) if case == "worst" else (1.0 if s >= 0.5 else 0.0)
        out.append(_dump({**row, "attempted": True, "correct": float(y), "stated": float(s), **extra,
                          "imputed": f"{scenario}:{case}"}))
        changed += 1
        counts[f"{side}:{case}"] = counts.get(f"{side}:{case}", 0) + 1
    return out, {"rows_changed": changed, "imputed_by_side": counts, "internal_imputed": internal_imputed}


# ---------------------------------------------------------------- settings only

def settings(r: Run, set: "list[str]") -> "tuple[list[str], dict]":
    """The rows unchanged and the config with ``set``'s key.sub=value settings, parsed as `cli analyze` parses its
    overrides: sensitivity 7's 15-bin ECE (analysis.ece_bins=15) and sensitivity 4's style contrasts on all items
    (analysis.style_rewritten_only=false), each in a copy of its own, since `cli analyze` writes <run>/reanalysis/."""
    return list(r.lines), {"rows_changed": 0, "config": load_config(r.path / "config.yaml", list(set))}


DERIVATIONS = {"exact-match": exact_match, "hedges": hedge_set, "k3": k3, "d16": d16, "source": by_source,
               "paraphrase": by_paraphrase, "bounds": bounds, "settings": settings}


def derive(run, out, kind: str, **params) -> dict:
    run, out = Path(run).resolve(), Path(out).resolve()
    if out == run or run in out.parents:
        raise ValueError(f"{out}: the copy must be outside the run directory {run}")
    r = load(run)
    lines, info = DERIVATIONS[kind](r, **params)
    if not lines:
        raise ValueError(f"{kind} {params} leaves no rows of {run}; no copy is written")
    config, extra = info.pop("config", None), info.pop("files", {})
    copies = {name: run / name for name in COPIED if (run / name).exists()}
    files = {"responses.jsonl": "".join(line + "\n" for line in lines), **extra}
    if config is not None:
        copies.pop("config.yaml", None)
        files["config.yaml"] = yaml.safe_dump(config, sort_keys=False, allow_unicode=True)
    record = {"written_by": "scripts/derive_runs.py", "kind": kind, "params": params, "created_utc": runio.utc_now(),
              "source_run": runio.rel(run), "source_responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "source_config_sha256": runio.sha256_file(run / "config.yaml"),
              "script_sha256": runio.sha256_file(__file__), "rows_in": len(r.rows), "rows_out": len(lines), **info}
    files["derivation.json"] = runio.record_text(record)
    runio.write_dir(out, files, copies)
    return record


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="kind", required=True)
    parsers = {kind: sub.add_parser(kind) for kind in DERIVATIONS}
    for p in parsers.values():
        p.add_argument("--run", type=Path, required=True)
        p.add_argument("--out", type=Path, help="default: results/<run name>-<kind>[-<option>]/<UTC stamp>")
    parsers["hedges"].add_argument("--set", required=True, choices=sorted(HEDGE_SETS))
    parsers["source"].add_argument("--source", required=True)
    parsers["paraphrase"].add_argument("--index", type=int, required=True)
    parsers["bounds"].add_argument("--scenario", required=True, choices=["accuracy", "faithfulness"])
    parsers["bounds"].add_argument("--direction", required=True, choices=["harm_max", "harm_min"])
    parsers["settings"].add_argument("--set", action="append", required=True, help="key.sub=value; repeatable")
    args = ap.parse_args(argv)
    params = {k: v for k, v in vars(args).items() if k not in ("kind", "run", "out")}
    parts = [args.kind] + ["+".join(v) if isinstance(v, list) else str(v) for v in params.values()]
    tag = re.sub(r"[^A-Za-z0-9._=+-]", "_", "-".join(parts))
    out = args.out or PROJECT / "results" / f"{args.run.resolve().parent.name}-{tag}" / runio.utc_stamp()
    record = derive(args.run, out, args.kind, **params)
    print(f"{args.kind} {params}: {record['rows_out']} of {record['rows_in']} rows, {record['rows_changed']} changed "
          f"-> {out}")
    print(f"next: python3 -m p02_calibrated_for_whom.cli analyze --run {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
