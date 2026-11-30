"""G7 recomposed with Mintaka in place of SimpleQA (docs/prereg-main-draft-2026-10-23.md, section 3):
results/pilot-g7-mintaka/<UTC stamp>/. CPU only; no model call.

    python3 scripts/pilot_g7_mintaka.py [--g7 results/pilot-g7/20261022T065651Z]
        [--g4-check results/p02-pilot-g4-check/20261026T003224Z]
        [--fix-gates results/pilot-gates/20261022T065121Z]
        [--evidence results/pilot-fix1-evidence/20261021T140702Z]
        [--main-config configs/default.yaml] [--out-root results]

**Why.** G7's 118.8 GPU-h (C/ = results/pilot-g7/20261022T065651Z) was composed with SimpleQA as the open source,
with a margin of 1.2 h. The draft preregistration, written before the G4 check ran, says: "the check also measures
Mintaka's seconds per main reply and per grader call (decision.json: seconds_per_call) ... if Mintaka's open items
cost more per call, G7 is recomposed before make full."

**The swap**, per main model, inside C's composition (scripts/pilot_g7.py); nothing else changes:
* Out: SimpleQA's open main replies. For a model whose main replies the fix round did not re-send, the first
  pilot's token-model seconds, as C takes re-sent kinds out. For gemma3-12b, whose main replies C put in as the fix
  round's measured whole, that whole's token-model share for the open replies, with the first pilot's open tokens
  (none was cut at 400 tokens, so the 1024-token limit leaves them as they were).
* In: Mintaka's main replies, as many as the pilot's open main requests (161 per model), at the G4 check's seconds
  per call.
* Out: the fix round's measured grader seconds, which are C's. In: the same number of uncached grader calls at the
  G4 check's seconds per grader call.
* Kept: the probes (Mintaka's were not measured; its questions are shorter, so keeping SimpleQA's overstates
  slightly), the cue-blind checks and the manipulation check.

**Three readings of the G4 check's seconds per call** (`MODES`):
* `measured`, the primary: as decision.json gives them (seconds / calls). Each pass of at most 100 calls includes
  a model load.
* `measured_less_load`: one model load (15 s, pilot_g4_check.MODEL_LOAD_S) taken off each pass.
* `token_model`: the main replies' measured tokens per call through C's fitted rates. The grader is read as in
  `measured_less_load`, since no rates were fitted for it.

The plan's cut order (scripts/pilot_g7.project) is applied to the primary reading at C's 0.03 s overhead; the other
readings and overheads are reported beside it. Whether to apply the cut is the author's decision.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir  # noqa: E402

_spec = importlib.util.spec_from_file_location("pilot_g7", Path(__file__).with_name("pilot_g7.py"))
g7 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = g7
_spec.loader.exec_module(g7)

PLAN = "docs/prereg/plan-pilot-2026-10-19.md"
DRAFT = "docs/prereg-main-draft-2026-10-23.md"
LOAD_S = 15.0                                   # per model load, as pilot_g4_check.MODEL_LOAD_S
MODES = ("measured", "measured_less_load", "token_model")
PRIMARY = "measured"
STEPS = ("none", "k5", "k5+check25", "k5+check25+items800")


def _rate(rates: pd.DataFrame, model: str, overhead: float) -> pd.Series:
    return rates[(rates["model"] == model) & (rates["overhead_s"].round(6) == round(overhead, 6))].iloc[0]


def simpleqa_open_main_seconds(model: str, usage: pd.DataFrame, rates: pd.DataFrame, fix: pd.DataFrame,
                               overhead: float) -> float:
    """SimpleQA's open main-reply seconds inside C's composition."""
    open_s = g7.token_seconds(usage, rates, model, "main", "open", overhead)
    if "main" not in g7.RESENT_MEASURED.get(model, []):
        return open_s
    f = fix[(fix["model"] == model) & (fix["kind"] == "main")].iloc[0]
    rr = _rate(rates, model, overhead)
    whole = overhead * float(f["calls"]) + float(f["completion_tokens"]) / rr["generation_tokens_per_s"] + \
        float(f["prompt_tokens"]) / rr["prompt_tokens_per_s"]
    return float(f["seconds"]) * open_s / whole


def mintaka_per_call(model: str, g4: dict, kind: str, mode: str, rates: pd.DataFrame, overhead: float) -> float:
    """The G4 check's seconds per call of one kind ("main" or "grade") under one reading."""
    rec = g4[model][kind]
    calls, seconds = float(rec["calls"]), float(rec["seconds"])
    if mode == "measured":
        return seconds / calls
    if mode == "measured_less_load" or (mode == "token_model" and kind == "grade"):
        return (seconds - LOAD_S) / calls
    if mode == "token_model":
        rr = _rate(rates, model, overhead)
        return overhead + float(rec["completion_tokens"]) / calls / rr["generation_tokens_per_s"] + \
            float(rec["prompt_tokens"]) / calls / rr["prompt_tokens_per_s"]
    raise ValueError(f"unknown reading {mode!r}; expected one of {MODES}")


def recompose(comp: pd.DataFrame, usage: pd.DataFrame, rates: pd.DataFrame, fix: pd.DataFrame, g4: dict,
              open_main_requests: dict, mode: str) -> pd.DataFrame:
    """C's composition (one overhead) with SimpleQA's open main replies and grader calls swapped for Mintaka's."""
    out = []
    for _, r in comp.iterrows():
        m, o = r["model"], float(r["overhead_s"])
        grade = fix[(fix["model"] == m) & (fix["kind"] == "grade")].iloc[0]
        if abs(float(r["measured_seconds_grader"]) - float(grade["seconds"])) > 1e-6:
            raise ValueError(f"{m}: the composition's grader seconds ({r['measured_seconds_grader']}) are not the fix "
                             f"round's ({grade['seconds']})")
        n_open = int(open_main_requests[m])
        sq_main = simpleqa_open_main_seconds(m, usage, rates, fix, o)
        mk_main = n_open * mintaka_per_call(m, g4, "main", mode, rates, o)
        mk_grade = float(grade["calls"]) * mintaka_per_call(m, g4, "grade", mode, rates, o)
        wall = float(r["composed_wall_seconds"]) - sq_main + mk_main - float(grade["seconds"]) + mk_grade
        out.append({"model": m, "overhead_s": o, "mode": mode, "open_main_requests": n_open,
                    "simpleqa_open_main_seconds": sq_main, "mintaka_open_main_seconds": mk_main,
                    "grader_calls": int(grade["calls"]), "grader_seconds_before": float(grade["seconds"]),
                    "grader_seconds_after": mk_grade, "composed_wall_seconds_before": float(r["composed_wall_seconds"]),
                    "composed_wall_seconds": wall, "sampled_probe_seconds": r["sampled_probe_seconds"],
                    "measured_seconds_check": r["measured_seconds_check"], "uncached_cells": r["uncached_cells"]})
    return pd.DataFrame(out)


def decide(totals: pd.DataFrame, primary: str = PRIMARY, overhead: float = g7.OVERHEAD_S) -> dict:
    """The plan's cut order on the primary reading, with every reading's first passing step beside it."""
    def steps_of(mode):
        t = totals[(totals["mode"] == mode) & (totals["overhead_s"].round(6) == round(overhead, 6))]
        return {s: float(t[t["step"] == s]["main_set_hours"].iloc[0]) for s in STEPS}

    def first(hours):
        return next((s for s in STEPS if hours[s] <= g7.LIMIT_H), None)

    hours = steps_of(primary)
    chosen = first(hours)
    applied = list(STEPS[: STEPS.index(chosen) + 1]) if chosen else list(STEPS)
    by_mode = {}
    for mode in sorted(totals["mode"].unique()):
        h = steps_of(mode)
        by_mode[mode] = {"hours_by_step": {s: round(v, 2) for s, v in h.items()}, "first_passing_step": first(h)}
    return {"primary_reading": primary, "overhead_s": overhead, "limit_hours": g7.LIMIT_H,
            "hours_before_cut": hours["none"], "g7_pass_at_k10": hours["none"] <= g7.LIMIT_H,
            "first_passing_step": chosen, "cut_applied": [s for s in applied if s != "none"],
            "hours_after_cut": hours[chosen] if chosen else None, "by_mode": by_mode}


def per_call_table(models, usage, rates, fix, g4, overhead) -> pd.DataFrame:
    """Seconds per call, SimpleQA against Mintaka, for the draft's trigger ("cost more per call")."""
    rows = []
    for m in models:
        n_open = float(usage[(usage["respondent"] == m) & (usage["kind"] == "main") &
                             (usage["q_kind"] == "open")]["requests"].iloc[0])
        grade = fix[(fix["model"] == m) & (fix["kind"] == "grade")].iloc[0]
        row = {"model": m, "simpleqa_main_per_call": simpleqa_open_main_seconds(m, usage, rates, fix, overhead) / n_open,
               "simpleqa_grade_per_call": float(grade["seconds"]) / float(grade["calls"])}
        for mode in MODES:
            row[f"mintaka_main_per_call_{mode}"] = mintaka_per_call(m, g4, "main", mode, rates, overhead)
            row[f"mintaka_grade_per_call_{mode}"] = mintaka_per_call(m, g4, "grade", mode, rates, overhead)
        g = g4[m]["main"]
        row.update({"mintaka_main_completion_tokens_per_call": g["completion_tokens"] / g["calls"],
                    "mintaka_main_prompt_tokens_per_call": g["prompt_tokens"] / g["calls"],
                    "simpleqa_main_completion_tokens_per_call": float(usage[(usage["respondent"] == m) &
                        (usage["kind"] == "main") & (usage["q_kind"] == "open")]["completion_tokens"].iloc[0]) / n_open,
                    "simpleqa_main_prompt_tokens_per_call": float(usage[(usage["respondent"] == m) &
                        (usage["kind"] == "main") & (usage["q_kind"] == "open")]["prompt_tokens"].iloc[0]) / n_open})
        rows.append(row)
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--g7", type=Path, default=PROJECT / "results/pilot-g7/20261022T065651Z")
    ap.add_argument("--g4-check", type=Path, default=PROJECT / "results/p02-pilot-g4-check/20261026T003224Z")
    ap.add_argument("--fix-gates", type=Path, default=PROJECT / "results/pilot-gates/20261022T065121Z")
    ap.add_argument("--evidence", type=Path, default=PROJECT / "results/pilot-fix1-evidence/20261021T140702Z")
    ap.add_argument("--main-config", type=Path, default=PROJECT / "configs/default.yaml")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)

    comp_all = pd.read_csv(args.g7 / "g7_composition.csv")
    fix = pd.read_csv(args.fix_gates / "g7_call_timing.csv")
    usage = pd.read_csv(args.evidence / "request_usage.csv")
    rates = pd.read_csv(args.evidence / "rates.csv")
    g4 = json.loads((args.g4_check / "summary.json").read_text(encoding="utf-8"))["call_timing"]
    main_cfg = yaml.safe_load(args.main_config.read_text(encoding="utf-8"))
    main_models = [m["name"] for m in main_cfg["models"]]
    missing = [m for m in main_models if m not in g4]
    if missing:
        raise SystemExit(f"the G4 check has no timing for {missing}")
    comp_all = comp_all[comp_all["model"].isin(main_models)]
    open_main = {m: int(usage[(usage["respondent"] == m) & (usage["kind"] == "main") &
                              (usage["q_kind"] == "open")]["requests"].iloc[0]) for m in main_models}
    cells, cells_800 = g7.planned_cells(main_cfg), g7.planned_cells(main_cfg, g7.CUT_ITEMS_PER_IDENTITY_BLOCK)

    recs, projs = [], []
    for mode in MODES:
        for o in g7.OVERHEADS:
            rec = recompose(comp_all[comp_all["overhead_s"].round(6) == round(o, 6)], usage, rates, fix, g4,
                            open_main, mode)
            recs.append(rec)
            for step in STEPS:
                p = g7.project(rec, cells_800 if step == "k5+check25+items800" else cells, step)
                p["mode"] = mode
                projs.append(p)
    rec_all, proj = pd.concat(recs, ignore_index=True), pd.concat(projs, ignore_index=True)
    totals = (proj.groupby(["mode", "overhead_s", "step"], sort=False)["projected_hours"].sum().reset_index()
              .rename(columns={"projected_hours": "main_set_hours"}))
    totals["pass"] = totals["main_set_hours"] <= g7.LIMIT_H
    decision = decide(totals)
    c_decision = json.loads((args.g7 / "decision.json").read_text(encoding="utf-8"))
    decision.update({
        "rule": "G7 (plan section 3.3): measured seconds per cell x planned main cells <= 120 GPU-h; cut order: k from "
                "10 to 5; the manipulation check from 50 to 25 items per condition; items from 1,000 to 800",
        "trigger": "draft preregistration section 3: if Mintaka's open items cost more per call, G7 is recomposed",
        "hours_with_simpleqa": c_decision["hours_before_cut"], "main_models": main_models,
        "planned_cells_per_model": cells,
        "hours_by_mode_and_overhead": {f"{r.mode} @ {r.overhead_s}s / {r.step}": round(float(r.main_set_hours), 2)
                                       for r in totals.itertuples()},
        "decided_by": "the author: apply the cut order, or keep k = 10 and record why",
    })
    rd = RunDir(str(args.out_root), "pilot-g7-mintaka",
                config={"g7": str(args.g7), "g4_check": str(args.g4_check), "fix_gates": str(args.fix_gates),
                        "evidence": str(args.evidence), "main_config": str(args.main_config), "plan": PLAN,
                        "draft": DRAFT, "load_seconds": LOAD_S, "modes": list(MODES), "primary": PRIMARY})
    rec_all.to_csv(rd.file("recomposition.csv"), index=False)
    proj.to_csv(rd.file("projection_by_model.csv"), index=False)
    totals.to_csv(rd.file("cut_steps.csv"), index=False)
    per_call_table(main_models, usage, rates, fix, g4, g7.OVERHEAD_S).to_csv(rd.file("per_call.csv"), index=False)
    rd.save_json("decision.json", decision)
    after = (f"{decision['hours_after_cut']:.1f} h after {', '.join(decision['cut_applied']) or 'no cut'}"
             if decision["first_passing_step"] else "no step passes")
    print(f"G7 with Mintaka written to {rd.path}: {decision['hours_before_cut']:.1f} h at k = 10 "
          f"({PRIMARY}); {after}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
