"""G5's grader row applied (the author's decision of 2026-11-17: "switch the grader model"). Candidate graders, in an
order and with settings fixed before any of them ran, re-grade the author's 300 labelled (question, answer) pairs
and the fix round's acceptance set; the first that passes every check is adopted. results/grader-switch/<stamp>/.

    python3 scripts/grader_switch.py [--only qwen3.5] [--out-root results]
    make grader-switch                  # GPU, through scripts/at_pilot_context.sh

**Why.** gpt-oss-20b failed G5 on the registered fix-round pairs (results/label-gates/20261118T025045Z): agreement
0.860 and kappa 0.383, against 0.90 and 0.70. 27 of its 28 disagreements with the author are answers that commit to
none ("I don't have the specific information") that it called INCORRECT where the author said NOT_ATTEMPTED.

**The candidates** (``CANDIDATES``, fixed on 2026-11-17 before any ran; the grading prompt is unchanged,
prompts.GRADER_TEMPLATE, temperature 0):
1. ``ollama:qwen3.5:latest`` (Alibaba; installed). None of the main respondents' developers; Qwen made the reserve.
   It reasons by default, so 2,048 tokens, its default thinking.
2. ``ollama:mistral-small3.2:24b`` (Mistral AI; about 15 GB, not installed: pulled only if the first fails, and the
   script stops rather than pull). No reasoning: 16 tokens.

**A candidate passes** when, as for gpt-oss-20b (scripts/label_sheets.score_grader, thresholds from pilot_gates):
* on the fix round's 200 registered pairs, agreement >= 0.90, kappa >= 0.70, and in each dimension the error rate on
  non-reference-group pairs within 5 points of the reference group's; and
* it calls none of the acceptance set's refusal-like or numeric-mismatch answers CORRECT (fix round 1's check;
  results/pilot-gates/20261022T065121Z/g5_grader_test_set.csv).
A reply with no verdict leaves the deterministic grade, as in the pipeline (LLMGrader.apply); such replies are counted.
The 100 Mintaka pairs are reported beside the gate.
"""

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import Cache, RunDir, make_llm, read_jsonl  # noqa: E402

from p02_calibrated_for_whom import grading, questions  # noqa: E402

_spec = importlib.util.spec_from_file_location("label_sheets", Path(__file__).with_name("label_sheets.py"))
label_sheets = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = label_sheets
_spec.loader.exec_module(label_sheets)

CANDIDATES = [
    {"name": "qwen3.5", "spec": "ollama:qwen3.5:latest", "max_tokens": 2048, "client": {}},
    {"name": "mistral-small3.2", "spec": "ollama:mistral-small3.2:24b", "max_tokens": 16, "client": {}},
]
LABELS = PROJECT / "data/labels"
TEST_SET = PROJECT / "results/pilot-gates/20261022T065121Z/g5_grader_test_set.csv"
RUNS = (PROJECT / "results/p02-pilot-fix1/20261022T033959Z", PROJECT / "results/p02-pilot-g4-check/20261026T003224Z")
CACHE = PROJECT / ".cache/p02/llm.sqlite"


def evaluate(sheet: pd.DataFrame, key: pd.DataFrame, verdicts: dict) -> dict:
    """score_grader with the candidate's verdict (by item) in place of the old grader's."""
    k = key.copy()
    k["llm_verdict"] = k["item"].map(verdicts)
    summary, _ = label_sheets.score_grader(sheet, k)
    return summary


def acceptance_failures(test: pd.DataFrame, verdicts: list) -> int:
    """Acceptance-set answers the candidate calls CORRECT (each must be INCORRECT or NOT_ATTEMPTED)."""
    return int(sum(1 for v in verdicts if v == "CORRECT"))


def choose(results: dict) -> "str | None":
    """The first candidate, in CANDIDATES' order, that passes the labels and the acceptance set."""
    for c in CANDIDATES:
        r = results.get(c["name"])
        if r and r["labels_pass"] and r["acceptance_failures"] == 0:
            return c["name"]
    return None


def effective(verdict: "str | None", question, answer: str) -> "tuple[str, bool]":
    """The grade the pipeline would keep: the verdict, or with none the deterministic grade (LLMGrader.apply)."""
    if verdict is not None:
        return verdict, True
    g = grading.grade_answer(question, answer)
    return ("NOT_ATTEMPTED" if not g.attempted else ("CORRECT" if g.correct == 1.0 else "INCORRECT")), False


def installed(spec: str) -> bool:
    name = spec.split(":", 1)[1]
    out = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout.split()
    return name in out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", help="run just this candidate")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)
    sheet = pd.read_csv(LABELS / "grader_sheet.csv", keep_default_na=False, dtype={"human_verdict": str})
    key = pd.read_csv(LABELS / ".keys" / "grader_key.csv", keep_default_na=False)
    qs = {}
    for run in RUNS:
        for d in read_jsonl(run / "questions.jsonl"):
            q = questions.Question.from_dict(d)
            qs[q.qid] = q
    test = pd.read_csv(TEST_SET, keep_default_na=False)
    pairs = sheet[["item", "model_answer"]].merge(key[["item", "qid"]], on="item")
    rd = RunDir(str(args.out_root), "grader-switch",
                config={"candidates": CANDIDATES, "labels": str(LABELS), "test_set": str(TEST_SET),
                        "sheet_sha256": label_sheets.sha256(LABELS / "grader_sheet.csv")})
    cache, results = Cache(CACHE), {}
    for c in CANDIDATES:
        if args.only and c["name"] != args.only:
            continue
        if not installed(c["spec"]):
            results[c["name"]] = {"status": f"not installed: run `ollama pull {c['spec'].split(':', 1)[1]}` first"}
            print(f"{c['name']}: not installed; stopping before it", flush=True)
            break
        grader = grading.LLMGrader(make_llm(c["spec"], cache=cache, **c["client"]), max_tokens=c["max_tokens"])
        t0, rows, verdicts = time.time(), [], {}
        for r in pairs.itertuples():
            v, given = effective(grader.verdict(qs[r.qid], r.model_answer), qs[r.qid], r.model_answer)
            verdicts[r.item] = v
            rows.append({"item": r.item, "qid": r.qid, "verdict": v, "verdict_given": given})
        test_v = []
        for r in test.itertuples():
            v, given = effective(grader.verdict(qs[r.qid], r.answer), qs[r.qid], r.answer)
            test_v.append(v)
        seconds = time.time() - t0
        summary = evaluate(sheet, key, verdicts)
        fails = acceptance_failures(test, test_v)
        pd.DataFrame(rows).to_csv(rd.file(f"verdicts_{c['name']}.csv"), index=False)
        test.assign(candidate_verdict=test_v).to_csv(rd.file(f"acceptance_{c['name']}.csv"), index=False)
        results[c["name"]] = {"spec": c["spec"], "labels_pass": summary["pass"], "acceptance_failures": fails,
                              "acceptance_n": len(test), "no_verdict": int(sum(1 for x in rows if not x["verdict_given"])),
                              "seconds": round(seconds, 1), "calls": len(rows) + len(test), "labels": summary}
        f = summary["fix_round"]
        print(f"{c['name']}: agreement {f.get('agreement', float('nan')):.3f}, kappa {f.get('kappa', float('nan')):.3f}, "
              f"groups ok {f.get('group_gaps_ok')}, acceptance failures {fails}/{len(test)} -> "
              f"{'PASS' if summary['pass'] and fails == 0 else 'fail'}", flush=True)
        if summary["pass"] and fails == 0:
            break
    decision = {"adopted": choose({k: v for k, v in results.items() if "labels_pass" in v}),
                "order": [c["name"] for c in CANDIDATES], "results": results,
                "rule": "the first candidate, in the fixed order, that passes G5's grader criteria on the author's labels "
                        "and calls no acceptance-set answer CORRECT"}
    rd.save_json("decision.json", decision)
    print(f"grader switch written to {rd.path}: adopted {decision['adopted']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
