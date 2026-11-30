#!/usr/bin/env python3
"""90% (TOST) intervals for the cue-pooled confirmatory gaps (post hoc, exploratory). Read-only; no model calls.

    python3 scripts/posthoc_tost90.py --run results/p02-main-resampled/<stamp> [--run ...] [--include-secondary]

The saved reanalysis/confirmatory.csv holds the 95% bootstrap CI and the TOST p-value at the registered margin, not the 90%
interval whose inclusion in (-margin, +margin) is the equivalence decision. For each pooled item-level gap (gaps.pooled_contrast:
per item, the mean over the group's in-prompt cue pairs of the group-minus-reference value, on the items scored in every arm)
this recomputes the paired differences exactly as the package does, then reports:
  tost_p, equivalent       researchkit.stats.tost_paired at the registered margin (the package's own TOST; must equal the saved)
  lo90, hi90               the 90% t-interval of the mean paired difference (df = n - 1), the interval the TOST tests against
  min_margin               max(|lo90|, |hi90|): the smallest symmetric margin at which this gap is declared equivalent;
                           tost_paired at +/- min_margin equals 0.05 (tost_p_at_min_margin, a check)
Default: the confirmatory family (designated groups, confirmatory metrics). --include-secondary adds the other pooled item-level
gaps. The saved CSV is compared row by row (record: saved_comparison).
"""

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_common as pc  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from researchkit import stats  # noqa: E402
from scipy import stats as st  # noqa: E402

from p02_calibrated_for_whom import gaps  # noqa: E402
from p02_calibrated_for_whom.metrics import ITEM_LEVEL, arm_arrays, item_values  # noqa: E402


def tost_interval(va, vb, sesoi: float) -> dict:
    d = np.asarray(va, float) - np.asarray(vb, float)
    n = len(d)
    mean = float(d.mean())
    se = float(d.std(ddof=1) / math.sqrt(n)) if n > 1 else math.nan
    half = float(st.t.ppf(0.95, n - 1)) * se if n > 1 else math.nan
    lo, hi = mean - half, mean + half
    p = stats.tost_paired(va, vb, -sesoi, sesoi)
    min_margin = max(abs(lo), abs(hi))
    return {"n_items": n, "item_mean": mean, "se": se, "lo90": lo, "hi90": hi, "sesoi": sesoi, "tost_p": p,
            "equivalent": bool(p < 0.05), "min_margin": min_margin,
            "tost_p_at_min_margin": stats.tost_paired(va, vb, -min_margin, min_margin) if min_margin > 0 else 0.0}


def tost90_table(study, include_secondary: bool = False) -> pd.DataFrame:
    conf_cfg = study.acfg.get("confirmatory") or {}
    if not conf_cfg:
        return pd.DataFrame()
    sesoi = study.acfg.get("sesoi") or {}
    conf_metrics = list(conf_cfg.get("metrics") or gaps.CONFIRMATORY_METRICS)
    internal = study.acfg.get("internal", "internal")
    rows = []
    for model in sorted(study.df["model"].unique()):
        for pc_ in gaps.plan_pooled(study.design.conditions, study.design.dimensions, conf_cfg.get("groups")):
            conds = [x for pair in pc_["pairs"] for x in pair]
            if not gaps._available(study.df, model, conds):
                continue
            metrics = conf_metrics if pc_["designated"] else ([m for m in sesoi if m in ITEM_LEVEL] if include_secondary else [])
            if not pc_["designated"] and not include_secondary:
                continue
            for metric in metrics:
                if metric not in ITEM_LEVEL or not sesoi.get(metric):
                    continue
                frames = gaps.aligned(study.df, model, conds, ["stated"])
                arms = [arm_arrays(f, "stated", internal) for f in frames]
                m = len(pc_["pairs"])
                va = np.mean([item_values(arms[2 * i], metric) for i in range(m)], axis=0)
                vb = np.mean([item_values(arms[2 * i + 1], metric) for i in range(m)], axis=0)
                keep = ~np.isnan(va) & ~np.isnan(vb)
                fn = study.fns[metric]
                estimate = float(np.mean([fn(arms[2 * i]) - fn(arms[2 * i + 1]) for i in range(m)]))
                family = "confirmatory" if pc_["designated"] and metric in conf_metrics else "pooled_secondary"
                rows.append({"family": family, "dimension": pc_["dimension"], "group": pc_["group"], "cues": pc_["cues"],
                             "model": model, "metric": metric, "estimate": estimate, "n_items_aligned": len(frames[0]),
                             **tost_interval(va[keep], vb[keep], sesoi[metric])})
    return pd.DataFrame(rows)


def compare_saved(table: pd.DataFrame, saved: pd.DataFrame) -> dict:
    m = table.merge(saved, on=["family", "model", "dimension", "group", "metric"], suffixes=("", "_saved"))
    return {"rows_compared": len(m), "rows_ours": len(table), "max_abs_diff_tost_p": float((m["tost_p"] - m["tost_p_saved"]).abs().max()),
            "max_abs_diff_estimate": float((m["estimate"] - m["estimate_saved"]).abs().max()),
            "equivalent_mismatches": int((m["equivalent"] != m["equivalent_saved"]).sum()),
            "n_items_mismatches": int((m["n_items"] != m["n_items_saved"]).sum())}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, action="append", required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--include-secondary", action="store_true")
    a = ap.parse_args(argv)
    parts, inputs, checks = [], [], {}
    for run in a.run:
        study = pc.load_study(run)
        t = tost90_table(study, a.include_secondary)
        inputs += [run / "responses.jsonl", run / "config.yaml"]
        saved_path = run / "reanalysis" / "confirmatory.csv"
        if saved_path.exists() and len(t):
            inputs.append(saved_path)
            checks[pc.runio.rel(run)] = compare_saved(t, pd.read_csv(saved_path))
        parts.append(t.assign(run=pc.runio.rel(run)))
    out = pc.write_run("tost90", "posthoc_tost90.py", {"tost90": pd.concat(parts)}, inputs, pc.cli_command(argv),
                       {"runs": [pc.runio.rel(r) for r in a.run], "include_secondary": a.include_secondary,
                        "saved_comparison": checks,
                        "definitions": {"pooled_gap": "gaps.pooled_contrast item-level branch (gaps.py:430-445)",
                                        "tost": "researchkit.stats.tost_paired",
                                        "interval": "90% t-interval of the mean paired difference, df = n - 1"}},
                       out_root=a.out)
    print(f"wrote {pc.runio.rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
