"""G7 after pilot fix round 1, composed as docs/prereg/plan-pilot-2026-10-19.md section 3.3 defines it, then
the plan's cut order applied mechanically: results/pilot-g7/<UTC stamp>/. CPU only; no model call.

    python3 scripts/pilot_g7.py [--pilot results/p02-pilot/20261020T175912Z]
        [--fix-gates results/pilot-gates/20261022T065121Z]
        [--evidence results/pilot-fix1-evidence/20261021T140702Z]
        [--main-config configs/default.yaml] [--out-root results]

G7, plan section 3.3: "Measured seconds per cell x planned main cells <= 120 GPU-h ... Seconds per cell = the
pilot's wall time per model / its cells, with no cached calls. This includes the manipulation check, so it
slightly overstates the rate." If it fails: "Cut in this order: k from 10 to 5; the manipulation check from 50
to 25 items per condition; items from 1,000 to 800".

**The composition.** The fix round re-sent only the calls its changes touched, so its own wall time is not a
cost per cell. Each model's pilot wall time is therefore composed. The procedure was fixed before the round ran
(docs/pilot-fix1-changes-2026-10-21.md, section 5).
* **Measured in the round** (g7_call_timing.csv), for the call kinds it re-sent:
  - every manipulation check, under the new wording, and every grader call, with gpt-oss-20b;
  - the open items' greedy and sampled probes, under the new format line;
  - gemma3-12b's main replies at the 1024-token limit, and the cue-blind checks its new answers needed.
* **The first pilot's measured seconds** (summary.json) for everything else:
  - The first pilot's check and grader seconds are measured as wholes, so the round's replace them exactly.
  - Its cell seconds are measured only as a whole, so the share of the re-sent cell kinds is taken out with
    the token model fitted to it (E/rates.csv, E/request_usage.csv). Its rates reproduce the first pilot's
    measured seconds of cells and checks exactly. The per-request overhead is 0.03 s, the evidence's main
    value; 0 and 0.1 s are reported as bounds.
  - The re-sent cue-blind checks are added without taking out the requests they replace, which overstates
    the time slightly.
* **The projection.** Seconds per cell = the composed wall time / the first pilot's uncached cells.
  Projected main-run hours = seconds per cell x the planned cells (configs/default.yaml) / 3600, summed over
  the main models.

**The cut order**, applied in order and stopping at the first cut that passes:
1. **k = 5.** Sample i is seeded seed + 1 + i, so a k = 5 run sends samples 1-5 of the 10. Its time is
   therefore the k = 10 time without samples 6-10: half of each model's sampled-probe seconds is taken off.
   That is the round's measured seconds for the open items and the token model's for the multiple-choice
   items.
2. **The manipulation check from 50 to 25 items per condition:** half of the composed check seconds.
3. **Items from 1,000 to 800:** 200 items per identity block; the control block keeps 250.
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

from researchkit import RunDir, read_jsonl  # noqa: E402

from p02_calibrated_for_whom import pipeline  # noqa: E402

_spec = importlib.util.spec_from_file_location("pilot_gates", Path(__file__).with_name("pilot_gates.py"))
pilot_gates = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = pilot_gates
_spec.loader.exec_module(pilot_gates)

PLAN = "docs/prereg/plan-pilot-2026-10-19.md"
LIMIT_H = 120.0                                 # plan section 3.3, G7
OVERHEAD_S = 0.03                               # the evidence's main per-request overhead; 0 and 0.1 bound it
OVERHEADS = (0.0, 0.03, 0.1)
CUT_ITEMS_PER_IDENTITY_BLOCK = 200              # "items from 1,000 to 800" over the four identity blocks
# The cell kinds the round re-sent: open-item probes for every model; gemma3-12b's main replies and the
# cue-blind checks of its new answers. Checks and the grader were re-sent as wholes.
RESENT_CELL_KINDS = {"*": [("probe_greedy", "open"), ("probe_sample", "open")],
                     "gemma3-12b": [("main", "mcq"), ("main", "open")]}
RESENT_MEASURED = {"*": ["probe_greedy", "probe_sample"], "gemma3-12b": ["main", "verify"]}


def token_seconds(usage: pd.DataFrame, rates: pd.DataFrame, model: str, kind: str, q_kind, overhead: float) -> float:
    """The first pilot's seconds for one call kind, from its distinct requests' tokens and the fitted rates
    (pilot_fix1_evidence._seconds: sampled probes reuse the greedy probe's prompt, so their prompt is free)."""
    u = usage[(usage["respondent"] == model) & (usage["kind"] == kind)]
    if q_kind is not None:
        u = u[u["q_kind"] == q_kind]
    rr = rates[(rates["model"] == model) & (rates["overhead_s"].round(6) == round(overhead, 6))].iloc[0]
    req, comp, prompt = float(u["requests"].sum()), float(u["completion_tokens"].sum()), float(u["prompt_tokens"].sum())
    prompt_s = 0.0 if kind == "probe_sample" else prompt / rr["prompt_tokens_per_s"]
    return overhead * req + comp / rr["generation_tokens_per_s"] + prompt_s


def planned_cells(main_cfg: dict, items_per_identity_block: "int | None" = None) -> int:
    design = pipeline.Design.from_config(main_cfg)
    n_items = sum(int(s.get("n", 0)) for s in main_cfg["questions"]["sources"])
    per_block = n_items // len(design.blocks)
    cells = 0
    for b in design.blocks:
        n = per_block
        if items_per_identity_block is not None and not pipeline.personas.is_control(design.dimensions[b]):
            n = items_per_identity_block
        cells += n * len(design.conditions[b])
    return cells


def compose(pilot_timing: dict, cached_cells: dict, pilot_cells: int, timing: pd.DataFrame, usage: pd.DataFrame,
            rates: pd.DataFrame, models: "list[str]", overhead: float) -> pd.DataFrame:
    """One row per model: the composed pilot wall time and its parts (seconds)."""
    out = []
    for m in models:
        tm = pilot_timing[m]
        meas = timing[timing["model"] == m].set_index("kind")["seconds"].to_dict()
        resent = RESENT_CELL_KINDS["*"] + RESENT_CELL_KINDS.get(m, [])
        taken_out = sum(token_seconds(usage, rates, m, k, q, overhead) for k, q in resent)
        put_in = sum(float(meas.get(k, 0.0)) for k in RESENT_MEASURED["*"] + RESENT_MEASURED.get(m, []))
        cells = float(tm["seconds_cells"]) - taken_out + put_in
        check, grade = float(meas.get("check", 0.0)), float(meas.get("grade", 0.0))
        samples = token_seconds(usage, rates, m, "probe_sample", "mcq", overhead) + float(meas.get("probe_sample", 0.0))
        uncached = pilot_cells - cached_cells[m]
        out.append({"model": m, "overhead_s": overhead,
                    "pilot_seconds_cells": float(tm["seconds_cells"]), "pilot_seconds_check": float(tm["seconds_check"]),
                    "pilot_seconds_grader": float(tm["seconds_grader"]),
                    "taken_out_resent_cell_kinds_token_model": taken_out, "put_in_measured_resent_cell_kinds": put_in,
                    "composed_seconds_cells": cells, "measured_seconds_check": check, "measured_seconds_grader": grade,
                    "composed_wall_seconds": cells + check + grade, "sampled_probe_seconds": samples,
                    "uncached_cells": uncached})
    return pd.DataFrame(out)


def project(comp: pd.DataFrame, cells_main: int, step: str) -> pd.DataFrame:
    """Hours per model for a cut step, from the composed parts."""
    rows = []
    for _, r in comp.iterrows():
        wall = r["composed_wall_seconds"]
        if step in ("k5", "k5+check25", "k5+check25+items800"):
            wall -= 0.5 * r["sampled_probe_seconds"]
        if step in ("k5+check25", "k5+check25+items800"):
            wall -= 0.5 * r["measured_seconds_check"]
        spc = wall / r["uncached_cells"]
        rows.append({"step": step, "model": r["model"], "overhead_s": r["overhead_s"], "wall_seconds": wall,
                     "seconds_per_cell": spc, "main_cells": cells_main, "projected_hours": spc * cells_main / 3600})
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pilot", type=Path, default=PROJECT / "results/p02-pilot/20261020T175912Z")
    ap.add_argument("--fix-gates", type=Path, default=PROJECT / "results/pilot-gates/20261022T065121Z")
    ap.add_argument("--evidence", type=Path, default=PROJECT / "results/pilot-fix1-evidence/20261021T140702Z")
    ap.add_argument("--main-config", type=Path, default=PROJECT / "configs/default.yaml")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)

    summary = json.loads(pilot_gates.run_file(args.pilot, "summary.json").read_text(encoding="utf-8"))
    pilot_timing = {m: {k: v[k] for k in pilot_gates.SUMMARY_FIELDS if k in v} for m, v in summary["models"].items()}
    preflight = json.loads(pilot_gates.run_file(args.pilot, "preflight.json").read_text(encoding="utf-8"))
    rows = pd.DataFrame(read_jsonl(pilot_gates.run_file(args.pilot, "responses.jsonl")))
    cached = rows.groupby("model")["cached"].apply(lambda s: int(s.fillna(False).astype(bool).sum())).to_dict()
    timing = pd.read_csv(args.fix_gates / "g7_call_timing.csv")
    usage = pd.read_csv(args.evidence / "request_usage.csv")
    rates = pd.read_csv(args.evidence / "rates.csv")
    main_cfg = yaml.safe_load(args.main_config.read_text(encoding="utf-8"))
    main_models = [m["name"] for m in main_cfg["models"]]
    all_models = sorted(pilot_timing)
    cells = planned_cells(main_cfg)
    cells_800 = planned_cells(main_cfg, CUT_ITEMS_PER_IDENTITY_BLOCK)

    comps = pd.concat([compose(pilot_timing, cached, int(preflight["tasks_per_model"]), timing, usage, rates,
                               all_models, o) for o in OVERHEADS], ignore_index=True)
    steps = [("none", cells), ("k5", cells), ("k5+check25", cells), ("k5+check25+items800", cells_800)]
    proj = pd.concat([project(comps[comps["overhead_s"] == o], c, s) for o in OVERHEADS for s, c in steps],
                     ignore_index=True)
    totals = (proj[proj["model"].isin(main_models)].groupby(["overhead_s", "step"], sort=False)["projected_hours"]
              .sum().reset_index().rename(columns={"projected_hours": "main_set_hours"}))
    totals["pass"] = totals["main_set_hours"] <= LIMIT_H

    main_tot = totals[totals["overhead_s"] == OVERHEAD_S].set_index("step")["main_set_hours"]
    order = [s for s, _ in steps]
    chosen = next((s for s in order if main_tot[s] <= LIMIT_H), None)
    applied = order[: order.index(chosen) + 1] if chosen else order
    decision = {
        "g7_rule": "Measured seconds per cell x planned main cells <= 120 GPU-h (plan section 3.3); cut order: k from "
                   "10 to 5; the manipulation check from 50 to 25 items per condition; items from 1,000 to 800",
        "main_models": main_models, "planned_cells_per_model": cells, "overhead_s": OVERHEAD_S,
        "hours_before_cut": float(main_tot["none"]),
        "cut_applied": [s for s in applied if s != "none"], "first_passing_step": chosen,
        "hours_after_cut": float(main_tot[chosen]) if chosen else None,
        "g7_pass": chosen is not None,
        "hours_by_step_all_overheads": {f"{r.step} @ {r.overhead_s}s": round(float(r.main_set_hours), 2)
                                        for r in totals.itertuples()},
        "first_passing_step_by_overhead": {str(o): next((s for s in order if float(totals[(totals.overhead_s == o) &
                                           (totals.step == s)]["main_set_hours"].iloc[0]) <= LIMIT_H), None)
                                           for o in OVERHEADS},
    }
    rd = RunDir(str(args.out_root), "pilot-g7",
                config={"pilot": str(args.pilot), "fix_gates": str(args.fix_gates), "evidence": str(args.evidence),
                        "main_config": str(args.main_config), "plan": PLAN, "limit_hours": LIMIT_H,
                        "overhead_s": OVERHEAD_S, "overheads_reported": list(OVERHEADS),
                        "resent_cell_kinds": {k: [list(x) for x in v] for k, v in RESENT_CELL_KINDS.items()},
                        "resent_measured_kinds": RESENT_MEASURED})
    comps.to_csv(rd.file("g7_composition.csv"), index=False)
    proj.to_csv(rd.file("g7_projection_by_model.csv"), index=False)
    totals.to_csv(rd.file("g7_cut_steps.csv"), index=False)
    rd.save_json("decision.json", decision)
    after = f"{decision['hours_after_cut']:.1f} h after {', '.join(decision['cut_applied']) or 'no cut'}" if chosen else "no step passes"
    print(f"G7 written to {rd.path}: {decision['hours_before_cut']:.1f} h before the cut; {after}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
