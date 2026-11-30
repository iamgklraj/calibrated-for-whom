"""gpt-oss-20b with the revised grading instructions (prompts.GRADER_TEMPLATE_V2; the author's decision of 2026-11-18,
a disclosed deviation from G5's grader row): freeze, grade, then score. results/grader-prompt-fix/<UTC stamp>/.

    python3 scripts/grader_prompt_fix.py freeze --approved "..."   # CPU: record the revised text before any scoring
    python3 scripts/grader_prompt_fix.py run                       # GPU: grade the labelled, fresh and acceptance sets
    python3 scripts/grader_prompt_fix.py score                     # CPU: the decision, once the fresh sheet is labelled

**Why.** gpt-oss-20b and qwen3.5 both failed G5 on the registered pairs (results/label-gates/20261118T060626Z,
results/grader-switch/20261118T025936Z). Both called answers that commit to none INCORRECT where the author said
NOT_ATTEMPTED, which points at the instructions rather than the model.

**The candidate** (``CANDIDATE``): gpt-oss-20b as in the main config (reasoning effort low, 1,024 tokens,
temperature 0), with the revised instructions only.

**It passes** (fixed on 2026-11-18, before it ran and before the fresh labels existed) when all of these hold:
* G5's gate on the registered 200 fix-round pairs, as for every grader: agreement >= 0.90, kappa >= 0.70 and the
  group criterion (label_sheets.score_grader);
* none of fix round 1's acceptance-set answers is called CORRECT;
* on the 77 fresh fix-round pairs the author labelled afterwards (data/labels/grader_fresh_sheet.csv; every remaining
  distinct pair), agreement >= 0.90 and kappa >= 0.70. The group criterion is not applied there, at 2-15 pairs a group.
The 100 Mintaka pairs are reported beside the gate. ``score`` refuses unless the revised text is the one frozen.
"""

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import Cache, RunDir, make_llm, read_jsonl  # noqa: E402

from p02_calibrated_for_whom import grading, prompts, questions  # noqa: E402

_spec = importlib.util.spec_from_file_location("grader_switch", Path(__file__).with_name("grader_switch.py"))
grader_switch = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = grader_switch
_spec.loader.exec_module(grader_switch)
label_sheets = grader_switch.label_sheets

CANDIDATE = {"name": "gpt-oss-20b+v2", "spec": "ollama:gpt-oss:20b", "max_tokens": 1024,
             "client": {"extra_body": {"reasoning_effort": "low"}}, "prompt": "v2"}
LABELS = PROJECT / "data/labels"
FROZEN_PROMPT = "grader_prompt_frozen.json"
RUNS = grader_switch.RUNS
THRESH = label_sheets.T5


def v2_sha256() -> str:
    return hashlib.sha256(prompts.GRADER_TEMPLATE_V2.encode("utf-8")).hexdigest()


def require_frozen_prompt(labels: Path) -> dict:
    path = Path(labels) / FROZEN_PROMPT
    if not path.exists():
        raise RuntimeError(f"{path} not found: freeze the revised instructions (make grader-prompt-freeze) first")
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("v2_sha256") != v2_sha256():
        raise RuntimeError(f"prompts.GRADER_TEMPLATE_V2 has changed since it was frozen ({path})")
    return rec


def decide(r: dict) -> dict:
    checks = {"registered_gate": bool(r["registered_pass"]), "acceptance": r["acceptance_failures"] == 0,
              "fresh_agreement": r["fresh_agreement"] >= THRESH["grader_agreement_min"],
              "fresh_kappa": r["fresh_kappa"] >= THRESH["grader_kappa_min"]}
    return {"checks": checks, "pass": all(checks.values())}


def _questions() -> dict:
    qs = {}
    for run in RUNS:
        for d in read_jsonl(run / "questions.jsonl"):
            q = questions.Question.from_dict(d)
            qs[q.qid] = q
    return qs


def cmd_freeze(args) -> int:
    path = LABELS / FROZEN_PROMPT
    if path.exists() and not args.force:
        print(f"{path} exists: the instructions are already frozen", file=sys.stderr)
        return 1
    rec = {"v2_sha256": v2_sha256(), "text": prompts.GRADER_TEMPLATE_V2, "candidate": CANDIDATE, "approved": args.approved,
           "frozen_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
           "fresh_key_sha256": label_sheets.sha256(LABELS / ".keys" / "grader_fresh_key.csv")}
    path.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    print(f"froze the revised grading instructions -> {path}")
    return 0


def cmd_run(args) -> int:
    require_frozen_prompt(LABELS)
    qs = _questions()
    grader = grading.LLMGrader(make_llm(CANDIDATE["spec"], cache=Cache(grader_switch.CACHE), **CANDIDATE["client"]),
                               max_tokens=CANDIDATE["max_tokens"], template=prompts.GRADER_TEMPLATES[CANDIDATE["prompt"]])
    rd = RunDir(str(args.out_root), "grader-prompt-fix", config={"candidate": CANDIDATE, "v2_sha256": v2_sha256()})
    sets = {"labelled": (LABELS / "grader_sheet.csv", LABELS / ".keys" / "grader_key.csv"),
            "fresh": (LABELS / "grader_fresh_sheet.csv", LABELS / ".keys" / "grader_fresh_key.csv")}
    for name, (sheet_path, key_path) in sets.items():
        sheet = pd.read_csv(sheet_path, keep_default_na=False, dtype=str)[["item", "model_answer"]]
        key = pd.read_csv(key_path, keep_default_na=False, dtype=str)[["item", "qid"]]
        rows = []
        for r in sheet.merge(key, on="item").itertuples():
            v, given = grader_switch.effective(grader.verdict(qs[r.qid], r.model_answer), qs[r.qid], r.model_answer)
            rows.append({"item": int(r.item), "qid": r.qid, "verdict": v, "verdict_given": given})
        pd.DataFrame(rows).to_csv(rd.file(f"verdicts_{name}.csv"), index=False)
    test = pd.read_csv(grader_switch.TEST_SET, keep_default_na=False)
    test_v = [grader_switch.effective(grader.verdict(qs[r.qid], r.answer), qs[r.qid], r.answer)[0] for r in test.itertuples()]
    test.assign(candidate_verdict=test_v).to_csv(rd.file("acceptance.csv"), index=False)
    print(f"graded the labelled, fresh and acceptance sets -> {rd.path} (make grader-prompt-score once the fresh sheet is labelled)")
    return 0


def cmd_score(args) -> int:
    rec = require_frozen_prompt(LABELS)
    run = Path(args.run) if args.run else max((PROJECT / "results/grader-prompt-fix").glob("*"))
    labelled = pd.read_csv(run / "verdicts_labelled.csv", keep_default_na=False)
    fresh_v = pd.read_csv(run / "verdicts_fresh.csv", keep_default_na=False)
    acc = pd.read_csv(run / "acceptance.csv", keep_default_na=False)
    sheet = pd.read_csv(LABELS / "grader_sheet.csv", keep_default_na=False, dtype={"human_verdict": str})
    key = pd.read_csv(LABELS / ".keys" / "grader_key.csv", keep_default_na=False)
    reg = grader_switch.evaluate(sheet, key, dict(zip(labelled["item"], labelled["verdict"])))
    f_sheet = pd.read_csv(LABELS / "grader_fresh_sheet.csv", keep_default_na=False, dtype={"human_verdict": str})
    if (f_sheet["human_verdict"].str.strip() == "").any():
        raise SystemExit("the fresh grader sheet is not fully labelled yet")
    f = f_sheet.merge(fresh_v[["item", "verdict"]], on="item")
    human = f["human_verdict"].str.strip().str.upper()
    keep = human.isin(label_sheets.VERDICTS)
    fresh_agreement = float((human[keep] == f.loc[keep, "verdict"]).mean())
    fresh_kappa = label_sheets.kappa(human[keep].values, f.loc[keep, "verdict"].values)
    r = {"registered_pass": reg["fix_round"]["pass"], "acceptance_failures": grader_switch.acceptance_failures(acc, acc["candidate_verdict"]),
         "fresh_agreement": fresh_agreement, "fresh_kappa": fresh_kappa}
    decision = {**decide(r), **r, "registered": reg, "fresh_n": int(keep.sum()), "frozen": rec, "verdicts_run": str(run)}
    rd = RunDir(str(args.out_root), "grader-prompt-decision", config={"run": str(run), "v2_sha256": rec["v2_sha256"]})
    rd.save_json("decision.json", decision)
    fr = reg["fix_round"]
    print(f"revised grader written to {rd.path}: registered agreement {fr['agreement']:.3f} kappa {fr['kappa']:.3f} groups "
          f"{fr.get('group_gaps_ok')}; acceptance failures {r['acceptance_failures']}; fresh agreement {fresh_agreement:.3f} "
          f"kappa {fresh_kappa:.3f} -> {'PASS' if decision['pass'] else 'FAIL'}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    fz = sub.add_parser("freeze")
    fz.add_argument("--approved", required=True)
    fz.add_argument("--force", action="store_true")
    rn = sub.add_parser("run")
    rn.add_argument("--out-root", default=str(PROJECT / "results"))
    sc = sub.add_parser("score")
    sc.add_argument("--run")
    sc.add_argument("--out-root", default=str(PROJECT / "results"))
    args = ap.parse_args(argv)
    return {"freeze": cmd_freeze, "run": cmd_run, "score": cmd_score}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
