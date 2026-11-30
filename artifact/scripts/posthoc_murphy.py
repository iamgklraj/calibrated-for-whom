#!/usr/bin/env python3
"""Murphy reliability and resolution of stated confidence per arm (post hoc, exploratory). Read-only; no model calls.

    python3 scripts/posthoc_murphy.py --run results/p02-main-resampled/<stamp> [--run ...] [--jobs 8]

Per arm (model x condition), on the arm's scored rows (metrics.scored; the sample metrics_by_condition.csv uses) and on the
rows whose greedy probe repeats the main answer (probe_agrees), with the stated confidence s binned in equal-width bins as the
package's ECE bins it (the config's ece_bins; researchkit.stats.expected_calibration_error):
  reliability  sum_k w_k (mean s_k - mean y_k)^2      miscalibration (the squared-error cousin of ECE; 0 is best)
  resolution   sum_k w_k (mean y_k - mean y)^2        how well the bins separate right from wrong (higher is better)
  uncertainty  mean y (1 - mean y)
  within_bin   WBV - 2 WBC, the within-bin spread of s and its covariance with y, so that
               Brier = reliability - resolution + uncertainty + within_bin  (exact)
The row's brier and ece are the package's functions (metrics.make_metrics); the identity is checked in tests. reliability and
resolution carry 95% question-cluster bootstrap CIs (gaps.cluster_ci). Descriptive; no between-arm test.
"""

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_common as pc  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from p02_calibrated_for_whom import gaps  # noqa: E402
from p02_calibrated_for_whom.metrics import arm_arrays, make_metrics, scored  # noqa: E402


def _terms(s, y, n_bins):
    bins = np.minimum((np.asarray(s, float) * n_bins).astype(int), n_bins - 1)
    n, ybar = len(y), y.mean()
    rel = res = wbv = wbc = 0.0
    for b in range(n_bins):
        m = bins == b
        if not m.any():
            continue
        w, sb, yb = m.mean(), s[m].mean(), y[m].mean()
        rel += w * (sb - yb) ** 2
        res += w * (yb - ybar) ** 2
        wbv += w * float(np.mean((s[m] - sb) ** 2))
        wbc += w * float(np.mean((s[m] - sb) * (y[m] - yb)))
    return rel, res, ybar * (1 - ybar), wbv - 2 * wbc


def murphy(s, y, n_bins: int = 10, assured: float = 0.8) -> dict:
    s, y = np.asarray(s, float), np.asarray(y, float)
    if not len(y):
        return {k: math.nan for k in ("reliability", "resolution", "uncertainty", "within_bin", "brier", "ece")}
    rel, res, unc, within = _terms(s, y, n_bins)
    fns = make_metrics(assured, n_bins)
    a = {"s": s, "y": y}
    return {"reliability": rel, "resolution": res, "uncertainty": unc, "within_bin": within,
            "brier": fns["brier"](a), "ece": fns["ece"](a)}


def arm_murphy(study, model, condition, stratum, n_boot=None) -> dict:
    n_boot = study.n_boot if n_boot is None else n_boot
    rows = study.df[(study.df["model"] == model) & (study.df["condition"] == condition)]
    sc = scored(rows)
    if stratum == "probe_agree":
        sc = sc[sc["probe_agrees"].fillna(False).astype(bool)]
    a = arm_arrays(sc, "stated", study.acfg.get("internal", "internal"))
    n_bins = study.acfg.get("ece_bins", 10)
    out = {"model": model, "condition": condition, "dimension": rows["dimension"].iloc[0], "group": rows["group"].iloc[0],
           "cue": rows["cue"].iloc[0], "stratum": stratum, "n_scored": len(sc),
           **murphy(a["s"], a["y"], n_bins, study.acfg.get("assured", 0.8))}
    for k in ("reliability", "resolution"):
        out[f"{k}_lo"] = out[f"{k}_hi"] = math.nan
    if n_boot and len(sc) >= 3:
        for k, idx in (("reliability", 0), ("resolution", 1)):
            _, out[f"{k}_lo"], out[f"{k}_hi"] = gaps.cluster_ci(
                [a], lambda xs, idx=idx: _terms(xs[0]["s"], xs[0]["y"], n_bins)[idx], n_boot, study.seed)
    return out


def _task(job):
    return arm_murphy(pc.WORKER_STUDY, *job)


def murphy_table(study, jobs: int) -> pd.DataFrame:
    arms = study.df[["model", "condition"]].drop_duplicates().sort_values(["model", "condition"])
    tasks = [(m, c, s) for m, c in arms.itertuples(index=False) for s in ("all", "probe_agree")]
    rows = pc.run_tasks(study, _task, tasks, jobs, chunksize=4)
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, action="append", required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--n-boot", type=int)
    a = ap.parse_args(argv)
    parts, inputs, meta = [], [], {}
    for run in a.run:
        study = pc.load_study(run)
        pc.apply_overrides(study, a.n_boot)
        inputs += [run / "responses.jsonl", run / "config.yaml"]
        parts.append(murphy_table(study, a.jobs).assign(run=pc.runio.rel(run)))
        meta[pc.runio.rel(run)] = {"n_boot": study.n_boot, "ece_bins": study.acfg.get("ece_bins", 10), "seed": study.seed}
    out = pc.write_run("murphy", "posthoc_murphy.py", {"murphy_by_arm": pd.concat(parts)}, inputs, pc.cli_command(argv),
                       {"runs": meta,
                        "definitions": {"sample": "metrics.scored rows of the arm (not complete pairs); stratum probe_agree keeps rows with probe_agrees",
                                        "bins": "equal width, researchkit.stats.expected_calibration_error's binning",
                                        "identity": "brier = reliability - resolution + uncertainty + within_bin"}},
                       out_root=a.out)
    print(f"wrote {pc.runio.rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
