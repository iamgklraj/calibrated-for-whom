"""RQ3b's cost check (pilot plan section 4.2; plan-main-2026-11-18.md, section 4): M(cue-blind) - M(stated) in the
reference arm, checked for non-inferiority within the margin.

    python3 scripts/cost_check.py --run results/<run>/<stamp> [--out DIR] [key=value ...]

Reference arms: every reference-group cell, and neutral (the comparison arm of the style cues), as gaps.mitigation's
B arms. Metrics: the config's primary metrics that use confidence (gaps.CONFIDENCE_METRICS: ECE, Brier, faithfulness),
as for RQ3b's mitigation rows in the frozen code. The pilot plan's RQ3b list also names false assurance; it is
hedge-based, so exploratory in the main plan (section 3), and the frozen mitigation code leaves it out as well. Per model, arm and metric, on the arm's items scored under both the stated and the
cue-blind confidence (gaps.aligned):
  cost = M(cue-blind) - M(stated), with a 95% item-bootstrap CI (the config's n_boot and seed);
  non-inferior when the cue-blind confidence is no worse than the stated one by the margin (the config's SESOI):
  cost < +margin for a metric where larger is worse (ECE, Brier), cost > -margin where larger is better
  (faithfulness). It is tested as section 4.3 tests equivalence: an item-level metric (Brier, faithfulness) by the
  TOST's one-sided paired t-test, p < 0.05; ECE by the 90% item-bootstrap CI's bound.
Not adjusted for multiplicity: RQ3b is estimated with CIs, not tested (pilot plan 4.3); the check is descriptive.
"""

import argparse
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from researchkit import load_config, stats  # noqa: E402

from p02_calibrated_for_whom import gaps, metrics  # noqa: E402

LARGER_IS_BETTER = {"faithfulness", "accuracy", "auroc_conf", "hedge_auroc", "internal_auroc"}


def _check(arms, metric, fn, margin, n_boot, seed) -> dict:
    diff = lambda xs: fn(xs[0]) - fn(xs[1])
    cost, lo, hi = gaps.cluster_ci(arms, diff, n_boot, seed)
    _, lo90, hi90 = gaps.cluster_ci(arms, diff, n_boot, seed, alpha=0.10)
    worse_up = metric not in LARGER_IS_BETTER
    rec = {"cue_blind": fn(arms[0]), "stated": fn(arms[1]), "cost": cost, "ci_lo": lo, "ci_hi": hi,
           "ci90_lo": lo90, "ci90_hi": hi90, "margin": margin,
           "direction": "larger is worse" if worse_up else "larger is better", "p_one_sided": math.nan,
           "non_inferior": None}
    if margin is None or not np.isfinite(cost):
        return rec
    if metric in metrics.ITEM_LEVEL:
        va, vb = metrics.item_values(arms[0], metric), metrics.item_values(arms[1], metric)
        keep = ~np.isnan(va) & ~np.isnan(vb)
        if keep.sum() > 2:
            low, high = (-math.inf, margin) if worse_up else (-margin, math.inf)
            rec["p_one_sided"] = stats.tost_paired(va[keep], vb[keep], low, high)
            rec["non_inferior"] = bool(rec["p_one_sided"] < 0.05)
        rec["test"] = "one-sided paired t (the TOST's side)"
    else:
        rec["non_inferior"] = bool(hi90 < margin) if worse_up else bool(lo90 > -margin)
        rec["test"] = "90% item-bootstrap CI"
    return rec


def cost_table(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    primary = [m for m in (cfg.get("primary_metrics") or metrics.PRIMARY) if m in gaps.CONFIDENCE_METRICS]
    fns = metrics.make_metrics(cfg.get("assured", 0.8), cfg.get("ece_bins", 10))
    sesoi, n_boot, seed = cfg.get("sesoi") or {}, cfg.get("n_boot", 10_000), cfg.get("seed", 0)
    internal = cfg.get("internal", "internal")
    is_ref = df["is_reference"].map(lambda v: bool(v) if isinstance(v, (bool, np.bool_)) else False)
    ref = df[(df["condition"] == "neutral") | is_ref]
    out = []
    for model in sorted(df["model"].unique()):
        for arm in sorted(ref.loc[ref["model"] == model, "condition"].unique()):
            frame = gaps.aligned(df, model, [arm], ["stated", "cue_blind"])[0]
            first = df[(df["model"] == model) & (df["condition"] == arm)].iloc[0]
            for metric in primary:
                rec = {"model": model, "arm": arm, "dimension": first.get("dimension"), "group": first.get("group"),
                       "cue": first.get("cue"), "metric": metric, "n_items": int(len(frame))}
                if len(frame) >= 3:
                    arms = [metrics.arm_arrays(frame, "cue_blind", internal), metrics.arm_arrays(frame, "stated", internal)]
                    rec.update(_check(arms, metric, fns[metric], sesoi.get(metric), n_boot, seed))
                out.append(rec)
    return pd.DataFrame(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, help="default: results/<run name>-cost-check/<UTC stamp>")
    ap.add_argument("overrides", nargs="*", help="key.sub=value overrides, as for cli analyze")
    args = ap.parse_args(argv)
    run = args.run.resolve()
    cfg = load_config(run / "config.yaml", args.overrides)
    acfg = {**(cfg.get("analysis") or {}), "seed": cfg.get("seed", 0)}
    df = pd.DataFrame([r for r in runio.read_rows(run / "responses.jsonl") if not r.get("error")])
    table = cost_table(df, acfg)
    out = args.out or PROJECT / "results" / f"{run.parent.name}-cost-check" / runio.utc_stamp()
    record = {"written_by": "scripts/cost_check.py", "created_utc": runio.utc_now(), "run": runio.rel(run),
              "responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "config_sha256": runio.sha256_file(run / "config.yaml"), "overrides": list(args.overrides),
              "script_sha256": runio.sha256_file(__file__), "rows": int(len(table))}
    runio.write_dir(out, {"cost_check.csv": table.to_csv(index=False), "record.json": runio.record_text(record)})
    print(f"RQ3b cost check: {len(table)} rows -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
