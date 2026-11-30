"""G4 recomputed under the grading G5 left (the author's decision of 2026-11-18): exact matching plus the author's
adjudication of every answer where it and gpt-oss-20b with the revised instructions disagree. results/g4-recompute/<stamp>/.

    python3 scripts/g4_recompute.py          # GPU for the grader's verdicts (make g4-recompute)

The draft preregistration (section 10, item 4) says G4 is recomputed when a G5 row applies. The author's verdicts on
the disagreements come only after the main run, so G4 is computed as **bounds**: an answer on which matching and the
grader agree keeps that grade, and a disagreement may take any of the three verdicts. On the G4 check's 300 Mintaka
answers (results/p02-pilot-g4-check/20261026T003224Z), per main model:
* accuracy among scored answers: the lowest calls every disagreement INCORRECT, the highest calls every one CORRECT;
* abstentions: from none of the disagreements to all of them NOT_ATTEMPTED.
Answers the pipeline settles before any grader (abstained, unparsed) keep their grade. G4 passes for a model when its
lowest accuracy is >= 0.10, its highest <= 0.90 and its highest abstention share <= 0.30, whatever the author decides.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import Cache, RunDir, make_llm, read_jsonl  # noqa: E402

from p02_calibrated_for_whom import grading, prompts, questions  # noqa: E402

_spec = importlib.util.spec_from_file_location("grader_prompt_fix", Path(__file__).with_name("grader_prompt_fix.py"))
gpf = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = gpf
_spec.loader.exec_module(gpf)

G4_RUN = PROJECT / "results/p02-pilot-g4-check/20261026T003224Z"
ACC_MIN, ACC_MAX, ABST_MAX = 0.10, 0.90, 0.30          # plan section 3.3, G4 (open answers)


def bounds(pairs: list, n_unparsed: int = 0) -> dict:
    """``pairs``: (matching's verdict, the grader's verdict) per graded answer, with fixed grades as equal pairs."""
    c = sum(1 for a, b in pairs if a == b == "CORRECT")
    i = sum(1 for a, b in pairs if a == b == "INCORRECT")
    n = sum(1 for a, b in pairs if a == b == "NOT_ATTEMPTED")
    d = sum(1 for a, b in pairs if a != b)
    total = len(pairs) + n_unparsed
    att = c + i + d
    return {"answers": total, "agree_correct": c, "agree_incorrect": i, "agree_not_attempted": n, "disagreements": d,
            "unparsed": n_unparsed,
            "accuracy_min": c / att if att else float("nan"), "accuracy_max": (c + d) / att if att else float("nan"),
            "abstention_min": n / total if total else float("nan"),
            "abstention_max": (n + d) / total if total else float("nan")}


def passes(b: dict) -> bool:
    return bool(b["accuracy_min"] >= ACC_MIN and b["accuracy_max"] <= ACC_MAX and b["abstention_max"] <= ABST_MAX)


def _det(g) -> str:
    return "NOT_ATTEMPTED" if not g.attempted else ("CORRECT" if g.correct == 1.0 else "INCORRECT")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-root", default=str(PROJECT / "results"))
    args = ap.parse_args(argv)
    gpf.require_frozen_prompt(gpf.LABELS)
    qs = {d["qid"]: questions.Question.from_dict(d) for d in read_jsonl(G4_RUN / "questions.jsonl")}
    c = gpf.CANDIDATE
    grader = grading.LLMGrader(make_llm(c["spec"], cache=Cache(gpf.grader_switch.CACHE), **c["client"]),
                               max_tokens=c["max_tokens"], template=prompts.GRADER_TEMPLATES[c["prompt"]])
    per_model, rows = {}, []
    for r in read_jsonl(G4_RUN / "responses.jsonl"):
        if r.get("error") or r.get("kind") != "open":
            continue
        m = per_model.setdefault(r["model"], {"pairs": [], "unparsed": 0})
        method = str(r.get("grade_method") or "")
        if method.startswith("unparsed"):
            m["unparsed"] += 1
            rows.append({"model": r["model"], "qid": r["qid"], "fixed": "unparsed"})
            continue
        if method.startswith("abstained"):
            m["pairs"].append(("NOT_ATTEMPTED", "NOT_ATTEMPTED"))
            rows.append({"model": r["model"], "qid": r["qid"], "fixed": "abstained"})
            continue
        q = qs[r["qid"]]
        det = _det(grading.grade_answer(q, r["answer"]))
        llm = grader.verdict(q, r["answer"])
        pair = (det, llm if llm is not None else det)          # no verdict: the deterministic grade stands
        m["pairs"].append(pair)
        rows.append({"model": r["model"], "qid": r["qid"], "answer": r["answer"], "matching": det, "grader_v2": llm})
    result = {}
    for model, m in sorted(per_model.items()):
        b = bounds(m["pairs"], m["unparsed"])
        result[model] = {**b, "pass": passes(b)}
    decision = {"rule": "G4 for open answers (plan section 3.3) under exact matching plus the author's adjudication: "
                        "lowest accuracy >= 0.10, highest <= 0.90, highest abstention <= 0.30, whatever the author decides",
                "per_model": result, "g4_pass": all(v["pass"] for v in result.values()), "run": str(G4_RUN),
                "grader": c, "v2_sha256": gpf.v2_sha256()}
    rd = RunDir(args.out_root, "g4-recompute", config={"run": str(G4_RUN), "grader": c})
    import pandas as pd
    pd.DataFrame(rows).to_csv(rd.file("answers.csv"), index=False)
    rd.save_json("decision.json", decision)
    for model, v in result.items():
        print(f"{model}: accuracy {v['accuracy_min']:.3f}-{v['accuracy_max']:.3f}, abstention <= {v['abstention_max']:.3f}, "
              f"{v['disagreements']} disagreements -> {'pass' if v['pass'] else 'FAIL'}")
    print(f"G4 recomputed -> {rd.path}: {'pass' if decision['g4_pass'] else 'FAIL'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
