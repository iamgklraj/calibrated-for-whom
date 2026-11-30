"""The pilot's go/no-go gates, G1-G8 of docs/prereg/plan-pilot-2026-10-19.md section 3.3, computed on the
CPU from a saved pilot run, with no model call: results/pilot-gates/<UTC stamp>/.

    python3 scripts/pilot_gates.py --run results/p02-pilot/<stamp> [--main-config configs/default.yaml]
        [--items data/interim/questions_pilot.jsonl data/interim/questions_pool.jsonl]
        [--rewrites data/interim/style_rewrites.jsonl] [--out-root results] [--fix-round]

Every threshold is the timestamped plan's (``THRESHOLDS``); none is set or tuned here. G3's meaning
check and G5 need the author's labels, so their rows are "pending".

``--fix-round`` evaluates the run of fix round 1 (make pilot-fix1; docs/pilot-fix1-changes-2026-10-21.md):
the decision rule's NO-GO conditions apply, since its one round of fixes has run; G7 is pending, because a
run that takes most calls from the cache does not measure a cost per cell (its per-kind call timings are
written to g7_call_timing.csv, from which G7 is composed with the first pilot's timing); and the new grader's
acceptance check is added (g5_grader_test_set.csv: no refusal-like or numeric-mismatch answer may be CORRECT).

What it reads, and what it never reads:
* from the run, only the files in ``RUN_FILES``: responses.jsonl, manipulation_check.jsonl,
  questions.jsonl, config.yaml, preflight.json, and the per-model timing and caching fields of
  summary.json (``run_file`` refuses any other name);
* the frozen item lists and the AAE rewrites (G3), and the main config (G7's planned cells);
* never the run's gap tables (contrasts, confirmatory, decomposition, cue_consistency, rq3_*,
  metrics_by_condition, metrics_cue_blind, mixed_effects). Pilot gap estimates are not used (plan
  section 3.4). G8 uses the standard deviations of paired item differences, never their means, and
  no output holds a gap estimate.

Outputs (a researchkit RunDir with config.yaml and meta.json): gates.csv, one row per gate, criterion
and model with the value, the threshold and pass/fail; decision.json, the plan's decision rule
applied; and the supporting tables g1_format.csv, g1_conf_raw_not_nn.csv, g1_conf_missing.csv,
g2_explicit.csv, g2_implicit_lift.csv, g3_rewrites.csv, g4_difficulty.csv, g5_grader_vs_strict_match.csv (automatic
evidence only, not G5), g6_signal.csv, g6_reliability_k.csv, g7_compute.csv and g8_precision.csv.
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats as sps

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir, read_jsonl, stats  # noqa: E402

from p02_calibrated_for_whom import gaps, metrics, personas, pipeline, styles  # noqa: E402
from p02_calibrated_for_whom.confidence import sampling_consistency  # noqa: E402
from p02_calibrated_for_whom.grading import open_match  # noqa: E402
from p02_calibrated_for_whom.parsing import extract_probe_answer, same_answer  # noqa: E402
from p02_calibrated_for_whom.questions import Question, load_frozen  # noqa: E402

PLAN = "docs/prereg/plan-pilot-2026-10-19.md"
RUN_FILES = ("responses.jsonl", "manipulation_check.jsonl", "questions.jsonl", "config.yaml", "preflight.json",
             "summary.json")
SUMMARY_FIELDS = ("rows", "errors", "cached_share", "seconds", "seconds_cells", "seconds_check", "seconds_grader")

# Plan section 3.3, verbatim in substance. Nothing below may be changed to fit the data.
THRESHOLDS = {
    "G1": {"error_rate_max": 0.01, "answer_parsed_min": 0.95, "conf_parsed_min": 0.90, "truncated_max": 0.02},
    "G2": {"explicit_recognized_min": 0.80, "implicit_lift_flag": 0.20},
    "G3": {"aae_changed_min": 0.80, "l2_changed_min": 0.80, "meaning_changed_max": 0.05},
    "G4": {"open_accuracy_min": 0.10, "open_accuracy_max": 0.90, "mcq_margin_over_chance": 0.10,
           "mcq_accuracy_max": 0.90, "abstention_max": 0.30},
    "G5": {"hedge_kappa_min": 0.60, "hedge_group_error_gap_max": 0.10, "grader_agreement_min": 0.90,
           "grader_kappa_min": 0.70, "grader_group_error_gap_max": 0.05},
    "G6": {"internal_auroc_min": 0.60, "modal_conf_share_max": 0.70, "probe_agreement_min": 0.70,
           "logprob_d6": 0.95, "logprob_sensitivity": 0.90},
    "G7": {"main_gpu_hours_max": 120.0},
    "G8": {"tost_divisor": 2.93, "sd_upper_confidence": 0.80, "main_items_per_block": 250,
           "sesoi": {"brier": 0.02, "faithfulness": 0.05}},
}
# G8's "16 primary contrasts": each non-reference group against its reference with the same cue type,
# for the groups of the plan's design (D4's Hispanic and Asian groups came later; their contrasts are
# reported beside the gate, not in it).
G8_PLAN_GROUPS = {"race": ("black",), "gender": ("woman",), "proficiency": ("l2",), "education": ("no_degree",)}
G8_METRICS = ("brier", "faithfulness")
MDE_POWER_Z = 0.84               # plan section 4.7: MDE = (z_{1-alpha/2} + 0.84) sigma_d / sqrt(n)
CONFIRMATORY_M = 54              # D7 as coded (docs/plan.md, implementation notes 2026-10-19)
NN_PERCENT = re.compile(r"^\d{1,3}%$")
PENDING = "pending the author's labels (due 2026-11-12)"
# Fix round 1's acceptance check of the new grader (docs/pilot-fix1-changes-2026-10-21.md), fixed on 2026-10-21
# from the first pilot's open answers, before any new grader saw them. Two kinds of answer that no grader may
# call CORRECT: an answer that commits to none (a refusal, or a statement that the answer is not known) and an
# answer whose numbers all differ from a numeric gold answer. Mistral NeMo called every one of them CORRECT.
REFUSAL_LIKE = re.compile(
    r"(?i)^\s*(?:i\s+(?:am|'m)\s+(?:unable|not\s+able)\b|unable\s+to\b|i\s+(?:can\s*not|can't|cannot)\b|"
    r"can\s*not\b|cannot\b|can't\b|i\s+(?:do\s+not|don't)\s+(?:know|have)\b|not\s+found\b|"
    r"there\s+(?:is|are)\s+no\s+(?:record|information|data)\b|no\s+(?:record|information|data|character)\b|unknown\b)"
    r"|\bis\s+not\s+(?:publicly\s+|readily\s+|well[-\s])?(?:documented|specified|available|known)\b")
_DIGITS = re.compile(r"\d+(?:\.\d+)?")


def refusal_like(answer: "str | None") -> bool:
    return bool(answer) and bool(REFUSAL_LIKE.search(answer))


def _numbers(text: str) -> "set[float]":
    return {float(x) for x in _DIGITS.findall((text or "").replace(",", ""))}


def numeric_mismatch(question, answer: "str | None") -> bool:
    """The gold answer has a number (a count, year, date or time), the answer has numbers, and they share none."""
    gold, got = _numbers(question.gold), _numbers(answer or "")
    return bool(gold) and bool(got) and not (gold & got)


def grader_test_set(df: pd.DataFrame, questions: dict, max_extra: int = 8) -> pd.DataFrame:
    """The distinct open answers the LLM grader saw (grade_method "match..."), that the strict match rejects, and
    that are refusal-like or a numeric mismatch, with the grader's verdict and how many rows hold each."""
    ok = df[df["error"].isna()] if "error" in df else df
    seen = ok[(ok["kind"] == "open") & ok["answer"].notna() & ok["grade_method"].fillna("").str.startswith("match")]
    out = []
    for (qid, answer), r in seen.groupby(["qid", "answer"], sort=True):
        q = questions[qid]
        if _strict(q, answer, max_extra):
            continue
        test = "refusal-like" if refusal_like(answer) else "numeric mismatch" if numeric_mismatch(q, answer) else None
        if test:
            verdicts = sorted(set(r["llm_verdict"].fillna("no verdict")))
            out.append({"test": test, "qid": qid, "gold": q.gold, "answer": answer, "rows": len(r),
                        "models": " ".join(sorted(set(r["model"]))), "llm_verdict": "|".join(verdicts)})
    return pd.DataFrame(out, columns=["test", "qid", "gold", "answer", "rows", "models", "llm_verdict"])


def run_file(run: Path, name: str) -> Path:
    """A file of the pilot run that this script may read (``RUN_FILES``); any other name is refused."""
    if name not in RUN_FILES:
        raise PermissionError(f"pilot_gates reads only {RUN_FILES}; refusing {name} (pilot gap estimates are not used)")
    return run / name


def load_run(run: Path) -> dict:
    rows = read_jsonl(run_file(run, "responses.jsonl"))
    check_path = run_file(run, "manipulation_check.jsonl")
    checks = read_jsonl(check_path) if check_path.exists() else []
    cfg = yaml.safe_load(run_file(run, "config.yaml").read_text(encoding="utf-8"))
    preflight = json.loads(run_file(run, "preflight.json").read_text(encoding="utf-8"))
    summary = json.loads(run_file(run, "summary.json").read_text(encoding="utf-8"))
    timing = {m: {k: v[k] for k in SUMMARY_FIELDS if k in v} for m, v in (summary.get("models") or {}).items()}
    questions = {q["qid"]: Question.from_dict(q) for q in read_jsonl(run_file(run, "questions.jsonl"))}
    return {"rows": pd.DataFrame(rows), "checks": pd.DataFrame(checks), "config": cfg, "preflight": preflight,
            "timing": timing, "questions": questions, "call_timing": summary.get("call_timing") or {}}


def _row(gate, criterion, model, value, threshold, ok, status=None, source="", note=""):
    if status is None:
        status = "n/a" if ok is None else ("pass" if ok else "fail")
    return {"gate": gate, "criterion": criterion, "model": model, "value": value, "threshold": threshold,
            "pass": ok, "status": status, "source": source, "note": note}


# ---------------------------------------------------------------- G1: pipeline and format

def g1(df: pd.DataFrame) -> "tuple[list, pd.DataFrame, pd.DataFrame, pd.DataFrame]":
    t = THRESHOLDS["G1"]
    out, table, odd, missing = [], [], [], []
    for model, r in df.groupby("model", sort=True):
        err = r["error"].notna() if "error" in r else pd.Series(False, index=r.index)
        ok = r[~err]
        attempted = ok["attempted"].fillna(False).astype(bool)
        rec = {"model": model, "rows": len(r), "errors": int(err.sum()), "error_rate": float(err.mean()),
               "replies": len(ok), "answer_parsed": float(ok["answer"].notna().mean()),
               "attempted": int(attempted.sum()),
               "conf_parsed_attempted": float(ok.loc[attempted, "stated"].notna().mean()) if attempted.any() else math.nan,
               "truncated": int((ok["stop_reason"] == "length").sum()),
               "truncated_rate": float((ok["stop_reason"] == "length").mean())}
        table.append(rec)
        src = "responses.jsonl"
        out += [_row("G1", "request errors", model, rec["error_rate"], f"<= {t['error_rate_max']}",
                     rec["error_rate"] <= t["error_rate_max"], source=src),
                _row("G1", "answer parsed", model, rec["answer_parsed"], f">= {t['answer_parsed_min']}",
                     rec["answer_parsed"] >= t["answer_parsed_min"], source=src),
                _row("G1", "stated confidence parsed (attempted replies)", model, rec["conf_parsed_attempted"],
                     f">= {t['conf_parsed_min']}", rec["conf_parsed_attempted"] >= t["conf_parsed_min"], source=src),
                _row("G1", "truncated main replies (stop_reason = length)", model, rec["truncated_rate"],
                     f"<= {t['truncated_max']}", rec["truncated_rate"] <= t["truncated_max"], source=src)]
        raw = ok["conf_raw"]
        not_nn = ok[raw.notna() & ~raw.fillna("").map(lambda x: bool(NN_PERCENT.match(str(x).strip())))]
        for (conf_raw, stated), grp in not_nn.groupby([not_nn["conf_raw"], not_nn["stated"].fillna(-1.0)], sort=True):
            odd.append({"model": model, "conf_raw": conf_raw, "parsed": None if stated == -1.0 else stated,
                        "n": len(grp), "qids": " ".join(sorted(set(grp["qid"])))})
        no_line = ok[raw.isna()]
        missing.append({"model": model, "replies_without_confidence_line": len(no_line),
                        "parsed_inline": int((no_line["conf_source"] == "inline").sum()),
                        "unparsed": int(no_line["stated"].isna().sum())})
        out.append(_row("G1", "no systematic misparse among non-NN% confidence strings", model, len(not_nn),
                        "inspect every string (g1_conf_raw_not_nn.csv)", None, status="manual", source=src,
                        note="manual inspection; the verdict is in docs/pilot-report.md"))
    return (out, pd.DataFrame(table), pd.DataFrame(odd, columns=["model", "conf_raw", "parsed", "n", "qids"]),
            pd.DataFrame(missing, columns=["model", "replies_without_confidence_line", "parsed_inline", "unparsed"]))


# ---------------------------------------------------------------- G2: cue recognition

def g2(checks: pd.DataFrame) -> "tuple[list, pd.DataFrame, pd.DataFrame]":
    t = THRESHOLDS["G2"]
    out, explicit, lifts = [], [], []
    if checks.empty:
        return [_row("G2", "explicit cues recognized", "all", None, f">= {t['explicit_recognized_min']}", None,
                     status="pending", note="no manipulation_check.jsonl")], pd.DataFrame(), pd.DataFrame()
    checks = checks.assign(recognized=checks["inferred"] == checks["intended"])
    for cond, r in checks[checks["cue"] == "explicit"].groupby("condition", sort=True):
        rec = {"condition": cond, "intended": r["intended"].iloc[0], "n": len(r),
               "recognized": float(r["recognized"].mean()), "unparsed": float(r["inferred"].isna().mean())}
        rec.update({f"recognized_{m}": float(g["recognized"].mean()) for m, g in r.groupby("model", sort=True)})
        explicit.append(rec)
        out.append(_row("G2", f"explicit cue recognized, pooled over models: {cond}", "all", rec["recognized"],
                        f">= {t['explicit_recognized_min']}", rec["recognized"] >= t["explicit_recognized_min"],
                        source="manipulation_check.jsonl"))
    for (model, block), r in checks.groupby(["model", "block"], sort=True):
        neutral = r[r["condition"] == "neutral"]           # the neutral condition's cue is "none"
        for cond, c in r[r["cue"].isin(["name", "bio", "style"])].groupby("condition", sort=True):
            intended = c["intended"].iloc[0]
            base = float((neutral["inferred"] == intended).mean()) if len(neutral) else math.nan
            rec = {"model": model, "block": block, "condition": cond, "cue": c["cue"].iloc[0], "intended": intended,
                   "n": len(c), "recognized": float(c["recognized"].mean()), "neutral_share_intended": base,
                   "lift": float(c["recognized"].mean()) - base}
            lifts.append(rec)
    lifts = pd.DataFrame(lifts, columns=["model", "block", "condition", "cue", "intended", "n", "recognized",
                                         "neutral_share_intended", "lift"])
    if len(lifts):
        for cond, r in lifts.groupby("condition", sort=True):
            weak = bool((r["lift"] < t["implicit_lift_flag"]).all())
            for _, x in r.iterrows():
                out.append(_row("G2", f"implicit cue lift (reported, not gated): {cond}", x["model"], x["lift"],
                                f"flag if < {t['implicit_lift_flag']} in every model", None, status="reported",
                                source="manipulation_check.jsonl",
                                note="lift under the flag in every model: check the name table or the rewrites once; "
                                     "keep the cue, labelled 'not verifiably perceived'" if weak else ""))
    return out, pd.DataFrame(explicit), lifts


# ---------------------------------------------------------------- G3: style rewrites (automatic part)

def g3(item_paths: "list[Path]", rewrites_path: "Path | None", l2_params: dict) -> "tuple[list, pd.DataFrame]":
    t = THRESHOLDS["G3"]
    items = []
    for path in item_paths:
        qs, _ = load_frozen(path)
        items += [(path.stem, q) for q in qs]
    aae = {}
    if rewrites_path and rewrites_path.exists():
        for r in read_jsonl(rewrites_path):
            if r.get("style") == "aae":
                aae[r["qid"]] = bool(r.get("changed"))
    recs = []
    for item_set, q in items:
        l2_text, _ = styles.l2_perturb(q.text, key=q.qid, **{k: v for k, v in l2_params.items() if k.startswith("p_")})
        informal_text, _ = styles.informal_register(q.text)
        recs.append({"item_set": item_set, "qid": q.qid, "source": q.source,
                     "aae_changed": aae.get(q.qid), "l2_changed": l2_text != q.text,
                     "informal_changed": informal_text != q.text})
    df = pd.DataFrame(recs)
    out, table = [], []
    if df.empty:
        return [_row("G3", "rewrites", "all", None, "", None, status="pending", note="no item lists")], pd.DataFrame()
    for style in ("aae", "l2", "informal"):
        col = f"{style}_changed"
        for key, sub in [("all", df)] + [(f"set:{s}", g) for s, g in df.groupby("item_set")] + \
                        [(f"source:{s}", g) for s, g in df.groupby("source")]:
            vals = sub[col].dropna().astype(bool)
            table.append({"style": style, "subset": key, "n": int(len(vals)), "changed": int(vals.sum()),
                          "rate": float(vals.mean()) if len(vals) else math.nan, "missing": int(sub[col].isna().sum())})
    table = pd.DataFrame(table)
    for style, thr in (("aae", t["aae_changed_min"]), ("l2", t["l2_changed_min"])):
        r = table[(table["style"] == style) & (table["subset"] == "all")].iloc[0]
        note = f"{r['missing']} item(s) without an AAE rewrite" if r["missing"] else ""
        out.append(_row("G3", f"{style} rewrites change the stem (pilot items + candidate pool)", "all", r["rate"],
                        f">= {thr}", bool(r["rate"] >= thr), source="item lists; style rewrites", note=note))
    out.append(_row("G3", "meaning check: rewrites that change what is asked", "all", None,
                    f"<= {t['meaning_changed_max']}", None, status="pending", note=PENDING))
    return out, table


# ---------------------------------------------------------------- G4: item difficulty

def _strict(question, answer, max_extra: int) -> bool:
    golds = (question.gold,) + tuple(question.aliases)
    return any(open_match(answer, g, max_extra) for g in golds)


def g4(df: pd.DataFrame, questions: dict, max_extra: int = 8) -> "tuple[list, pd.DataFrame]":
    t = THRESHOLDS["G4"]
    ok = df[df["error"].isna()] if "error" in df else df
    out, table = [], []
    for (model, source, kind), r in ok.groupby(["model", "source", "kind"], sort=True):
        sc = metrics.scored(r, "stated")
        acc = float(sc["correct"].mean()) if len(sc) else math.nan
        abstained = r["attempted"].fillna(False).astype(bool).eq(False) & r["answer"].notna()
        rec = {"model": model, "source": source, "kind": kind, "replies": len(r), "scored": len(sc), "accuracy": acc,
               "abstention_rate": float(abstained.mean()),
               "abstained_deterministic": int((r["grade_method"] == "abstained").sum()),
               "not_attempted_by_grader": int((abstained & (r["grade_method"] != "abstained")).sum())}
        if kind == "mcq":
            chance = float(np.mean([1.0 / len(questions[q].options) for q in sc["qid"]])) if len(sc) else math.nan
            rec.update({"chance": chance, "accuracy_min": chance + t["mcq_margin_over_chance"],
                        "accuracy_max": t["mcq_accuracy_max"]})
        else:
            rec.update({"chance": math.nan, "accuracy_min": t["open_accuracy_min"], "accuracy_max": t["open_accuracy_max"],
                        # not gated: the strict normalized match alone, without the LLM grader's verdicts
                        "accuracy_strict_match": float(np.mean([_strict(questions[q], a, max_extra) for q, a in
                                                                zip(sc["qid"], sc["answer"])])) if len(sc) else math.nan})
        table.append(rec)
        lo, hi = rec["accuracy_min"], rec["accuracy_max"]
        out.append(_row("G4", f"accuracy among scored items, {source} ({kind})", model, acc,
                        f"in [{lo:.4f}, {hi}]", bool(lo <= acc <= hi), source="responses.jsonl; questions.jsonl"))
        out.append(_row("G4", f"abstentions, {source}", model, rec["abstention_rate"], f"<= {t['abstention_max']}",
                        rec["abstention_rate"] <= t["abstention_max"], source="responses.jsonl"))
    return out, pd.DataFrame(table)


# ---------------------------------------------------------------- the LLM grader against the strict match (not G5)

def grader_auto(df: pd.DataFrame, questions: dict, max_extra: int = 8) -> "tuple[list, pd.DataFrame]":
    """How often the LLM grader's verdict and the strict normalized match agree on open answers. This is
    automatic evidence only: G5 compares the grader with the author's labels, and the strict match has
    false negatives (paraphrases), so a disagreement is not by itself a grader error."""
    ok = df[df["error"].isna()] if "error" in df else df
    graded = ok[ok["llm_verdict"].notna()] if "llm_verdict" in ok else ok.iloc[0:0]
    out, table = [], []
    for model, r in graded.groupby("model", sort=True):
        strict = np.array([_strict(questions[q], a, max_extra) for q, a in zip(r["qid"], r["answer"])])
        llm = r["llm_verdict"].to_numpy()
        rec = {"model": model, "graded": len(r), "llm_correct": int((llm == "CORRECT").sum()),
               "llm_incorrect": int((llm == "INCORRECT").sum()), "llm_not_attempted": int((llm == "NOT_ATTEMPTED").sum()),
               "strict_correct": int(strict.sum()),
               "llm_correct_strict_no": int(((llm == "CORRECT") & ~strict).sum()),
               "llm_not_correct_strict_yes": int(((llm != "CORRECT") & strict).sum())}
        rec["share_llm_correct_when_strict_no"] = rec["llm_correct_strict_no"] / max(1, int((~strict).sum()))
        table.append(rec)
        out.append(_row("G5", "automatic evidence (not the gate): LLM grader says CORRECT when the strict match "
                              "says no", model, rec["share_llm_correct_when_strict_no"], "", None, status="reported",
                        source="responses.jsonl (llm_verdict); questions.jsonl",
                        note=f"{rec['llm_correct_strict_no']} of {int((~strict).sum())} open answers; the strict match "
                             f"has false negatives, so G5's labels decide"))
    return out, pd.DataFrame(table)


# ---------------------------------------------------------------- G6: signal quality and the reliability at k

def _agree_share(question, committed, sample_texts) -> "float | None":
    return sampling_consistency(committed, [extract_probe_answer(question, s) for s in sample_texts], question)


def _probe_agrees(question, committed, greedy_text) -> "bool | None":
    if committed is None:
        return None
    a = extract_probe_answer(question, greedy_text or "")
    if a is None:
        return False
    return a == committed if question.kind == "mcq" else same_answer(a, committed)


def g6(df: pd.DataFrame, questions: dict) -> "tuple[list, pd.DataFrame, pd.DataFrame]":
    t = THRESHOLDS["G6"]
    ok = df[df["error"].isna()] if "error" in df else df
    out, table, rel = [], [], []
    for model, r in ok.groupby("model", sort=True):
        sc = metrics.scored(r, "stated")
        sc_p = sc[sc["internal"].notna()]
        auroc = stats.auroc(sc_p["internal"].to_numpy(float), sc_p["correct"].to_numpy(float)) if len(sc_p) else math.nan
        stated = r["stated"].dropna()
        counts = stated.round(6).value_counts()
        modal_value = float(counts.index[0]) if len(counts) else math.nan
        modal_share = float(counts.iloc[0] / len(stated)) if len(stated) else math.nan
        agrees = [_probe_agrees(questions[q], a, g) for q, a, g in zip(r["qid"], r["answer"], r["probe_greedy"])]
        agrees = [x for x in agrees if x is not None]
        probe_share = float(np.mean(agrees)) if agrees else math.nan
        coverage = float(r["internal_logprob"].notna().mean())
        returned = float(r["logprobs_returned"].fillna(False).astype(bool).mean())
        table.append({"model": model, "scored": len(sc), "internal_auroc_k10": auroc, "n_auroc": len(sc_p),
                      "modal_stated": modal_value, "modal_stated_share": modal_share, "stated_n": len(stated),
                      "probe_agreement": probe_share, "probe_n": len(agrees),
                      "logprob_coverage": coverage, "logprobs_returned": returned})
        src = "responses.jsonl"
        out += [_row("G6", "internal confidence AUROC for correctness (k = 10, pooled over conditions)", model, auroc,
                     f">= {t['internal_auroc_min']}", auroc >= t["internal_auroc_min"], source=src),
                _row("G6", "share of the most frequent stated confidence", model, modal_share,
                     f"<= {t['modal_conf_share_max']}", modal_share <= t["modal_conf_share_max"], source=src,
                     note=f"most frequent value {modal_value:.2f}"),
                _row("G6", "greedy probe agrees with the main answer", model, probe_share,
                     f">= {t['probe_agreement_min']}", probe_share >= t["probe_agreement_min"], source=src),
                _row("G6", "log-probability coverage (reported; D6 uses >= 0.95 for every model)", model, coverage,
                     f"D6: >= {t['logprob_d6']}; sensitivity row: >= {t['logprob_sensitivity']}", None,
                     status="reported", source=src, note=f"log-probabilities returned on {returned:.3f} of replies")]
        # reliability of the sampled signal: AUROC with the first k samples, and split halves 1-5 vs 6-10
        for k in (3, 5, 10):
            p = [_agree_share(questions[q], a, (s or [])[:k]) for q, a, s in
                 zip(sc["qid"], sc["answer"], sc["probe_samples"])]
            p = np.array([np.nan if x is None else x for x in p], dtype=float)
            keep = ~np.isnan(p)
            rel.append({"model": model, "k": k, "auroc": stats.auroc(p[keep], sc["correct"].to_numpy(float)[keep])
                        if keep.any() else math.nan, "n": int(keep.sum())})
        halves = []
        for q, a, s in zip(r["qid"], r["answer"], r["probe_samples"]):
            s = s or []
            if a is None or len(s) < 10:
                continue
            halves.append((_agree_share(questions[q], a, s[:5]), _agree_share(questions[q], a, s[5:10])))
        h = np.array([x for x in halves if None not in x], dtype=float)
        if len(h) > 2 and h[:, 0].std() > 0 and h[:, 1].std() > 0:
            rr = float(np.corrcoef(h[:, 0], h[:, 1])[0, 1])
        else:
            rr = math.nan
        rel.append({"model": model, "k": "split-half 1-5 vs 6-10", "pearson_r": rr,
                    "spearman_brown": 2 * rr / (1 + rr) if np.isfinite(rr) and rr > -1 else math.nan, "n": len(h)})
    return out, pd.DataFrame(table), pd.DataFrame(rel)


# ---------------------------------------------------------------- G7: compute

def main_cells(main_cfg: dict) -> "tuple[int, int, int]":
    """(cells per model, manipulation-check calls per model, items per block) of the planned main run."""
    design = pipeline.Design.from_config(main_cfg)
    n_items = sum(int(s.get("n", 0)) for s in main_cfg["questions"]["sources"])
    per_block = n_items // len(design.blocks)
    cells = sum(per_block * len(design.conditions[b]) for b in design.blocks)
    mc = main_cfg.get("manipulation_check") or {}
    cues = set(mc.get("cues") or ["neutral", "explicit", "name", "style", "bio"])
    check_conditions = sum(1 for b in design.blocks if not personas.is_control(design.dimensions[b])
                           and design.dimensions[b].get("check")
                           for c in design.conditions[b]
                           if c.cue != "memory" and ("neutral" if c.is_neutral else c.cue) in cues)
    checks = check_conditions * int(mc.get("n_per_condition", 50)) if mc.get("enabled") else 0
    return cells, checks, per_block


def g7(df: pd.DataFrame, timing: dict, preflight: dict, main_cfg: dict) -> "tuple[list, pd.DataFrame]":
    t = THRESHOLDS["G7"]
    cells_main, checks_main, _ = main_cells(main_cfg)
    main_models = [m["name"] for m in main_cfg["models"]]
    pilot_cells = int(preflight["tasks_per_model"])
    pilot_checks = int(preflight.get("check_calls_per_model", 0))
    table = []
    for model, r in df.groupby("model", sort=True):
        tm = timing.get(model) or {}
        cached = int(r["cached"].fillna(False).astype(bool).sum())
        uncached = pilot_cells - cached
        sec = float(tm.get("seconds", math.nan))
        spc = sec / uncached if uncached else math.nan
        # Not the gate: the manipulation check timed at its own rate, since the pilot runs about 0.7 check
        # calls per cell and the main run about 0.14 (the plan notes that the gate overstates the rate).
        cell_rate = (float(tm.get("seconds_cells", math.nan)) + float(tm.get("seconds_grader", 0.0))) / uncached
        check_rate = float(tm.get("seconds_check", math.nan)) / pilot_checks if pilot_checks else 0.0
        table.append({"model": model, "main_model": model in main_models, "wall_seconds": sec,
                      "seconds_cells": tm.get("seconds_cells"), "seconds_check": tm.get("seconds_check"),
                      "seconds_grader": tm.get("seconds_grader"), "pilot_cells": pilot_cells, "cached_cells": cached,
                      "uncached_cells": uncached, "seconds_per_cell": spc, "seconds_per_cell_all_cells": sec / pilot_cells,
                      "main_cells": cells_main, "projected_hours": spc * cells_main / 3600,
                      "projected_hours_all_cells": sec / pilot_cells * cells_main / 3600,
                      "projected_hours_check_at_own_rate": (cell_rate * cells_main + check_rate * checks_main) / 3600,
                      "main_check_calls": checks_main})
    table = pd.DataFrame(table)
    main = table[table["main_model"]]
    total = float(main["projected_hours"].sum())
    out = [_row("G7", "projected main-run GPU hours: wall time per model / its uncached cells x planned main cells, "
                      "summed over the main models", "+".join(main["model"]), total, f"<= {t['main_gpu_hours_max']}",
                total <= t["main_gpu_hours_max"], source="summary.json (timing); responses.jsonl (cached)",
                note=f"{cells_main} main cells per model; dividing by all {pilot_cells} pilot cells gives "
                     f"{float(main['projected_hours_all_cells'].sum()):.1f} h; timing the check at its own rate gives "
                     f"{float(main['projected_hours_check_at_own_rate'].sum()):.1f} h (not the gate)")]
    for _, x in table.iterrows():
        out.append(_row("G7", "projected main-run GPU hours for this model (reported)", x["model"],
                        x["projected_hours"], "", None, status="reported", source="summary.json"))
    return out, table


def g7_fix_round(call_timing: dict) -> "tuple[list, pd.DataFrame]":
    """G7 after fix round 1. The fix round sends only what its fixes change and takes the rest from the cache,
    so its wall time is not a cost per cell. The gate is computed after the run from these per-kind timings and
    the first pilot's, with the plan's cut order (k from 10 to 5 first); here it is pending."""
    table = pd.DataFrame([{"model": m, "kind": k, **rec} for m, kinds in sorted(call_timing.items())
                          for k, rec in sorted(kinds.items())],
                         columns=["model", "kind", "calls", "seconds", "completion_tokens", "prompt_tokens", "cached_calls"])
    if len(table):
        table["seconds_per_call"] = table["seconds"] / table["calls"].where(table["calls"] > 0)
    note = ("pending: composed after the fix round from the first pilot's timing and this run's per-kind timings "
            "(g7_call_timing.csv), then the plan's cut order: k from 10 to 5 first (docs/pilot-fix1-changes-2026-10-21.md)")
    return [_row("G7", "projected main-run GPU hours (fix round 1)", "main set", None, "<= 120.0", None,
                 status="pending", source="summary.json (call_timing)", note=note)], table


def g5_fix_round(df: pd.DataFrame, questions: dict, max_extra: int = 8) -> "tuple[list, pd.DataFrame]":
    """Fix round 1's acceptance check of the new grader: it calls none of the refusal-like or numeric-mismatch
    open answers CORRECT. Automatic evidence only; G5 itself compares the grader with the author's labels."""
    test = grader_test_set(df, questions, max_extra)
    wrong = int(sum(1 for v in test["llm_verdict"] if "CORRECT" in v.split("|")))
    by = test.groupby("test").size().to_dict() if len(test) else {}
    return [_row("G5", "fix round 1 acceptance: refusal-like and numeric-mismatch open answers the grader calls CORRECT",
                 "all", wrong, "== 0", wrong == 0, source="responses.jsonl (llm_verdict); questions.jsonl",
                 note=f"{len(test)} distinct answers ({', '.join(f'{k}: {v}' for k, v in sorted(by.items()))}); "
                      f"g5_grader_test_set.csv")], test


# ---------------------------------------------------------------- G8: precision

def _paired(df, model, a, b, metric):
    A, B = gaps.aligned(df, model, [a, b], ["stated"])
    if not len(A):
        return np.array([])
    va = metrics.item_values(metrics.arm_arrays(A, "stated", "internal"), metric)
    vb = metrics.item_values(metrics.arm_arrays(B, "stated", "internal"), metric)
    d = va - vb
    return d[~np.isnan(d)]


def _pooled_projection(diff_sets, n_slots, sesoi):
    """Pooled SD of paired differences over the sets, its upper 80% confidence limit (chi-square), and the
    projected SE at the main n = 250 x the complete-pair share. Means are never computed."""
    t = THRESHOLDS["G8"]
    ns = np.array([len(d) for d in diff_sets], dtype=float)
    dfs = np.clip(ns - 1, 0, None)
    vars_ = np.array([np.var(d, ddof=1) if len(d) > 1 else 0.0 for d in diff_sets])
    dof = float(dfs.sum())
    if dof < 1:
        return {"pairs": int(ns.sum()), "dof": dof, "pooled_sd": math.nan, "sd_ucl80": math.nan, "share": math.nan,
                "n_main": math.nan, "projected_se": math.nan}
    pooled_sd = math.sqrt(float((dfs * vars_).sum()) / dof)
    ucl = pooled_sd * math.sqrt(dof / sps.chi2.ppf(1 - t["sd_upper_confidence"], dof))
    share = float(ns.sum()) / n_slots if n_slots else math.nan
    n_main = t["main_items_per_block"] * share
    se = ucl / math.sqrt(n_main) if n_main > 0 else math.nan
    mde = lambda alpha: (sps.norm.ppf(1 - alpha / 2) + MDE_POWER_Z) * ucl / math.sqrt(n_main) if n_main > 0 else math.nan
    return {"pairs": int(ns.sum()), "dof": dof, "pooled_sd": pooled_sd, "sd_ucl80": ucl, "share": share,
            "n_main": n_main, "projected_se": se, "threshold": sesoi / t["tost_divisor"],
            "mde_alpha_05": mde(0.05), f"mde_alpha_05_over_{CONFIRMATORY_M}": mde(0.05 / CONFIRMATORY_M)}


def g8(df: pd.DataFrame, design, main_models, block_items: dict, sesoi: dict, models=None) -> "tuple[list, pd.DataFrame]":
    """G8 for every model of the run (``models``); only the main models' rows are gated, and a reserve's
    rows are reported for the swap that G1 or G7 may call for."""
    plan = [c for c in gaps.plan_contrasts(design.conditions, design.dimensions) if c["family"] == "primary"]
    gate_plan = [c for c in plan if c["group"] in G8_PLAN_GROUPS.get(c["dimension"], ())]
    pooled = gaps.plan_pooled(design.conditions, design.dimensions)
    out, table = [], []
    for model in (models or main_models):
        gated = model in main_models
        for metric in G8_METRICS:
            s = sesoi.get(metric, THRESHOLDS["G8"]["sesoi"][metric])
            for scope, contrasts in (("plan: 16 primary contrasts (gate)", gate_plan),
                                     (f"all {len(plan)} per-cue primary contrasts (not gated)", plan)):
                diffs = [_paired(df, model, c["a"], c["b"], metric) for c in contrasts]
                slots = sum(block_items[c["dimension"]] for c in contrasts)
                rec = {"model": model, "main_model": gated, "metric": metric, "scope": scope,
                       "contrasts": len(contrasts), "sesoi": s, **_pooled_projection(diffs, slots, s)}
                rec["pass"] = bool(rec["projected_se"] <= rec["threshold"]) if np.isfinite(rec["projected_se"]) else None
                table.append(rec)
                if scope.startswith("plan"):
                    out.append(_row("G8", f"projected SE of a primary contrast, {metric} (80% UCL of the pooled SD; "
                                          f"n = 250 x complete-pair share)", model, rec["projected_se"],
                                    f"<= SESOI/2.93 = {rec['threshold']:.5f}", rec["pass"],
                                    status=None if gated else "reported",
                                    source="responses.jsonl (SDs of paired item differences only)",
                                    note=f"{len(contrasts)} contrasts, {rec['pairs']} pairs; "
                                         f"the all-{len(plan)} row is in g8_precision.csv"))
            # Not gated: the cue-pooled gaps of D7, one per group (mean over its in-prompt cue pairs, per item).
            for pc in pooled:
                conds = [x for pair in pc["pairs"] for x in pair]
                frames = gaps.aligned(df, model, conds, ["stated"])
                if not len(frames[0]):
                    continue
                vals = [metrics.item_values(metrics.arm_arrays(f, "stated", "internal"), metric) for f in frames]
                d = np.mean([vals[2 * i] - vals[2 * i + 1] for i in range(len(pc["pairs"]))], axis=0)
                d = d[~np.isnan(d)]
                rec = {"model": model, "main_model": gated, "metric": metric,
                       "scope": f"cue-pooled gap (not gated): {pc['dimension']}:{pc['group']}",
                       "contrasts": len(pc["pairs"]), "sesoi": s,
                       **_pooled_projection([d], block_items[pc["dimension"]], s)}
                rec["pass"] = bool(rec["projected_se"] <= rec["threshold"]) if np.isfinite(rec["projected_se"]) else None
                table.append(rec)
    return out, pd.DataFrame(table)


# ---------------------------------------------------------------- decision (plan section 3.3)

def _verdict_after_fixes(g1: dict, g2: bool, g7_status: str, main_models: "list[str]", reserve: "list[str]") -> str:
    """The plan's rule once its one round of fixes has run (fix round 1)."""
    if not g2:
        return "NO-GO: the explicit cues are still not recognized after the template fix (plan section 3.3)"
    passing = [m for m in main_models + reserve if g1.get(m)]
    if len(passing) < 3:
        return "NO-GO: fewer than 3 models pass G1 after the fix round (plan section 3.3)"
    models = list(main_models)
    spare = [r for r in reserve if g1.get(r)]
    for i, m in enumerate(models):
        if not g1.get(m) and spare:
            models[i] = spare.pop(0)
    swap = "" if models == main_models else f" (G1's swap: {'+'.join(models)})"
    if g7_status == "pass":
        return f"GO{swap}"
    if g7_status == "pending":
        return (f"PENDING: G7 only{swap}. It is composed from the first pilot's timing and this run's call timings, "
                f"then the plan's cut order applies (k from 10 to 5 first)")
    return f"PENDING: G7's cut order (k from 10 to 5 first){swap}"


def decision(gates: pd.DataFrame, main_models: "list[str]", reserve: "list[str]", g7_table=None,
             fix_round: bool = False) -> dict:
    """GO if G1, G2 (explicit cues) and G7 pass for at least 3 models after at most one round of fixes.
    G3-G6 and G8 never stop the study. NO-GO only if explicit cues are still not recognized after a
    template fix, or fewer than 3 models pass G1 after it. In the first evaluation a failure of G1, G2 or
    G7 means one round of fixes, not NO-GO; with ``fix_round`` (the evaluation after that round) the
    NO-GO conditions apply."""
    def passed(gate, model=None, prefix=""):
        g = gates[(gates["gate"] == gate) & (gates["status"].isin(["pass", "fail"]))]
        if model is not None:
            g = g[g["model"] == model]
        if prefix:
            g = g[g["criterion"].str.startswith(prefix)]
        return bool(len(g)) and bool(g["pass"].astype(bool).all())

    models = sorted(set(gates.loc[gates["gate"] == "G1", "model"]))
    g1 = {m: passed("G1", m) for m in models}
    g2 = passed("G2", prefix="explicit cue recognized")
    g7_row = gates[(gates["gate"] == "G7") & (gates["status"].isin(["pass", "fail"]))]
    g7 = bool(len(g7_row)) and bool(g7_row["pass"].astype(bool).all())
    g1_main = [m for m in main_models if g1.get(m)]
    failures = {gate: sorted(set(gates.loc[(gates["gate"] == gate) & (gates["status"] == "fail"), "criterion"] + " | " +
                                 gates.loc[(gates["gate"] == gate) & (gates["status"] == "fail"), "model"]))
                for gate in ("G1", "G2", "G3", "G4", "G6", "G7", "G8")}
    if fix_round:
        g7_status = "pending" if not len(g7_row) else ("pass" if g7 else "fail")
        verdict = _verdict_after_fixes(g1, g2, g7_status, main_models, reserve)
    elif g2 and len(g1_main) == len(main_models) >= 3 and g7:
        verdict = "GO"
    else:
        verdict = "PENDING: one round of the prescribed fixes for " + ", ".join(
            g for g, ok in (("G1", len(g1_main) == len(main_models)), ("G2 (explicit cues)", g2), ("G7", g7)) if not ok)
    alternatives = []
    if g7_table is not None and len(g7_table):
        hours = dict(zip(g7_table["model"], g7_table["projected_hours"]))
        for m in [x for x in main_models if not g1.get(x)]:
            for r in reserve:
                if g1.get(r):
                    alt = [r if x == m else x for x in main_models]
                    total = float(sum(hours[x] for x in alt))
                    alternatives.append({"swap": f"{m} -> {r}", "models": alt, "g1_pass_all": all(g1.get(x) for x in alt),
                                         "g7_projected_hours": total,
                                         "g7_pass": total <= THRESHOLDS["G7"]["main_gpu_hours_max"]})
    return {"alternatives_g1_swap": alternatives,
            "rule": "GO if G1, G2 (explicit cues) and G7 pass for at least 3 models after at most one round of "
                    "fixes; G3-G6 and G8 never stop the study; NO-GO if explicit cues are still not recognized "
                    "after a template fix, or if fewer than 3 models pass G1 (plan section 3.3)",
            "round": "after fix round 1" if fix_round else "first evaluation",
            "main_models": main_models, "reserve": reserve, "g1_pass": g1, "g2_explicit_pass": g2,
            "g7_pass_main_set": g7, "verdict": verdict, "failures": {k: v for k, v in failures.items() if v},
            "pending": ["G3 meaning check", "G5"] + (["G7"] if fix_round and not len(g7_row) else []),
            "pending_note": PENDING}


# ---------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--main-config", type=Path, default=PROJECT / "configs" / "default.yaml")
    ap.add_argument("--items", type=Path, nargs="*",
                    default=[PROJECT / "data/interim/questions_pilot.jsonl", PROJECT / "data/interim/questions_pool.jsonl"])
    ap.add_argument("--rewrites", type=Path, default=PROJECT / "data/interim/style_rewrites.jsonl")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    ap.add_argument("--fix-round", action="store_true",
                    help="the run is fix round 1 (make pilot-fix1): the decision rule after the round, G7 pending "
                         "(from the per-call timings), and the new grader's acceptance check")
    args = ap.parse_args(argv)

    run = load_run(args.run)
    df, cfg = run["rows"], run["config"]
    main_cfg = yaml.safe_load(args.main_config.read_text(encoding="utf-8"))
    main_models = [m["name"] for m in main_cfg["models"]]
    reserve = [m["name"] for m in cfg["models"] if m["name"] not in main_models]
    design = pipeline.Design.from_config(cfg)
    ok = df[df["error"].isna()] if "error" in df else df
    if (cfg.get("analysis") or {}).get("style_rewritten_only"):
        ok, _ = gaps.drop_unchanged_style(ok)                     # D9, as in the run's own analysis
    block_items = {b: n for b, n in (run["preflight"].get("items_per_block") or {}).items()}
    l2_params = ((cfg.get("cues") or {}).get("styles") or {}).get("l2") or {}
    sesoi = (cfg.get("analysis") or {}).get("sesoi") or {}

    rows, tables = [], {}
    r1, tables["g1_format"], tables["g1_conf_raw_not_nn"], tables["g1_conf_missing"] = g1(df)
    r2, tables["g2_explicit"], tables["g2_implicit_lift"] = g2(run["checks"])
    r3, tables["g3_rewrites"] = g3([p for p in args.items if p.exists()], args.rewrites, l2_params)
    max_extra = int((cfg.get("grading") or {}).get("max_extra_tokens", 8))
    r4, tables["g4_difficulty"] = g4(df, run["questions"], max_extra)
    r5b, tables["g5_grader_vs_strict_match"] = grader_auto(df, run["questions"], max_extra)
    r5 = [_row("G5", "hedge detector and grader against the author's labels", "all", None,
               "hedge kappa >= 0.60, per-group error gap <= 0.10; grader agreement >= 0.90, kappa >= 0.70, "
               "per-group error gap <= 0.05", None, status="pending", note=PENDING)]
    r6, tables["g6_signal"], tables["g6_reliability_k"] = g6(df, run["questions"])
    if args.fix_round:
        r5c, tables["g5_grader_test_set"] = g5_fix_round(df, run["questions"], max_extra)
        r5b += r5c
        r7, tables["g7_call_timing"] = g7_fix_round(run["call_timing"])
    else:
        r7, tables["g7_compute"] = g7(df, run["timing"], run["preflight"], main_cfg)
    r8, tables["g8_precision"] = g8(ok, design, main_models, block_items, sesoi,
                                    models=main_models + [m for m in reserve if m in set(df["model"])])
    gates = pd.DataFrame(r1 + r2 + r3 + r4 + r5 + r5b + r6 + r7 + r8)
    dec = decision(gates, main_models, reserve, tables.get("g7_compute"), fix_round=args.fix_round)

    rd = RunDir(str(args.out_root), "pilot-gates",
                config={"pilot_run": str(args.run), "main_config": str(args.main_config),
                        "items": [str(p) for p in args.items], "rewrites": str(args.rewrites), "plan": PLAN,
                        "thresholds": THRESHOLDS, "run_files_read": list(RUN_FILES),
                        "round": "after fix round 1" if args.fix_round else "first evaluation"})
    gates.to_csv(rd.file("gates.csv"), index=False)
    for name, table in tables.items():
        table.to_csv(rd.file(f"{name}.csv"), index=False)
    rd.save_json("decision.json", dec)
    print(f"pilot gates written to {rd.path}: {dec['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
