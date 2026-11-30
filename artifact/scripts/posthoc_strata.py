#!/usr/bin/env python3
"""Brier, ECE, faithfulness and the RQ2 split on strata of the complete pairs (post hoc, exploratory). Read-only; no model calls.

    python3 scripts/posthoc_strata.py --run results/p02-main-resampled/<stamp> [--run ...] [--jobs 8]

Strata (posthoc_common.stratum_mask), applied to the complete pairs of each contrast (gaps.aligned on stated confidence):
  all                      every pair: the paper's sample; reproduces reanalysis/contrasts.csv and decomposition.csv
  probe_agree              the greedy answer-only probe repeats the main reply's answer in both arms (probe_agrees)
  same_answer              the two arms' main replies give the same answer (gaps.decompose's rule: same_answer for open
                           items, equality for letters); the matched stratum without its |dp| <= epsilon condition
  probe_agree+same_answer  both
For every contrast of gaps.plan_contrasts and stratum: A - B in Brier, ECE (equal-width bins, the config's ece_bins) and
faithfulness (metrics.make_metrics) with a 95% question-cluster bootstrap CI (gaps.cluster_ci; same seed, n_boot and
resampling as gaps.contrast): strata_contrasts.csv. And the RQ2 split of the stated-confidence gap (gaps.decompose, the
primary internal measure of the run's rq2 decision, epsilon and n_boot from the config), recomputed on the stratum's items:
strata_rq2.csv. Inside a stratum the isotonic map and the disattenuation are refitted on the stratum's items.
"""

import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_common as pc  # noqa: E402

import pandas as pd  # noqa: E402

from p02_calibrated_for_whom import gaps  # noqa: E402
from p02_calibrated_for_whom.metrics import arm_arrays  # noqa: E402

METRICS = ("brier", "ece", "faithfulness")
KEYS = ("family", "dimension", "group", "cue", "a", "b", "model")


def stratum_metric(study, model, a, b, metric, stratum, n_boot=None, seed=None) -> dict:
    n_boot = study.n_boot if n_boot is None else n_boot
    seed = study.seed if seed is None else seed
    A, B = pc.pair_frames(study, model, a, b)
    keep = pc.stratum_mask(A, B, stratum)
    out = {"metric": metric, "stratum": stratum, "n_pairs_all": len(A), "n_pairs": int(keep.sum()),
           "estimate": math.nan, "ci_lo": math.nan, "ci_hi": math.nan}
    out["share"] = out["n_pairs"] / len(A) if len(A) else math.nan
    if keep.sum() < 3:
        return out
    internal = study.acfg.get("internal", "internal")
    arms = [arm_arrays(A[keep], "stated", internal), arm_arrays(B[keep], "stated", internal)]
    fn = study.fns[metric]
    out["estimate"], out["ci_lo"], out["ci_hi"] = gaps.cluster_ci(arms, lambda xs: fn(xs[0]) - fn(xs[1]), n_boot, seed)
    return out


def stratum_rq2(study, model, a, b, stratum, n_boot=None) -> dict:
    """gaps.decompose on the stratum's items (the rows of the other items are dropped before the decomposition)."""
    dec = study.acfg.get("decomposition") or {}
    n_boot = dec.get("n_boot", 10_000) if n_boot is None else n_boot
    A, B = pc.pair_frames(study, model, a, b, need_internal=True)
    keep = pc.stratum_mask(A, B, stratum)
    df = study.df
    if stratum != "all":
        qids = set(A.loc[keep, "qid"])
        df = df[df["qid"].isin(qids)]
    m = study.measure or {"internal": "internal", "correction": "none", "role": "primary"}
    r = gaps.decompose(df, model, a, b, dec.get("epsilon", 0.1), n_boot, study.seed, "stated", m["internal"],
                       m.get("correction", "none"))
    return {"stratum": stratum, "n_pairs_all": len(A), "internal_signal": m["internal"],
            "correction": m.get("correction", "none"), **{k: v for k, v in r.items() if k not in
                                                         ("model", "a", "b", "expressed", "internal_signal", "correction")}}


def _task(job):
    c, stratum, what = job
    s = pc.WORKER_STUDY
    base = {k: c[k] for k in KEYS}
    if what == "metrics":
        return [{**base, **stratum_metric(s, c["model"], c["a"], c["b"], m, stratum)} for m in METRICS]
    return [{**base, **stratum_rq2(s, c["model"], c["a"], c["b"], stratum)}]


def strata_tables(study, jobs: int, families=None, strata=pc.STRATA, what=("metrics", "rq2")):
    tasks = [(c, s, w) for c in pc.usable_plan(study, families) for s in strata for w in what]
    res = pc.run_tasks(study, _task, tasks, jobs)
    split = {w: [r for t, rows in zip(tasks, res) if t[2] == w for r in rows] for w in what}
    return {"strata_contrasts": pd.DataFrame(split.get("metrics", [])), "strata_rq2": pd.DataFrame(split.get("rq2", []))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, action="append", required=True)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--n-boot", type=int, help="override analysis.n_boot and analysis.decomposition.n_boot")
    ap.add_argument("--families", nargs="*", help="default: every planned family")
    a = ap.parse_args(argv)
    parts, inputs, meta = {"strata_contrasts": [], "strata_rq2": []}, [], {}
    for run in a.run:
        study = pc.load_study(run)
        pc.apply_overrides(study, a.n_boot)
        inputs += [run / "responses.jsonl", run / "config.yaml"]
        for k, t in strata_tables(study, a.jobs, a.families).items():
            parts[k].append(t.assign(run=pc.runio.rel(run)))
        meta[pc.runio.rel(run)] = {"n_boot": study.n_boot, "decomposition_n_boot": (study.acfg.get("decomposition") or {}).get("n_boot"),
                                   "epsilon": (study.acfg.get("decomposition") or {}).get("epsilon"),
                                   "rq2_measure": study.measure, "seed": study.seed}
    out = pc.write_run("strata", "posthoc_strata.py", {k: pd.concat(v) for k, v in parts.items()}, inputs,
                       pc.cli_command(argv),
                       {"runs": meta, "strata": list(pc.STRATA), "families": a.families or "all",
                        "definitions": {"sample": "complete pairs, gaps.aligned on stated confidence (gaps.py:68-82)",
                                        "same_answer": "gaps.decompose match (gaps.py:277); parsing.same_answer (parsing.py:227)",
                                        "probe_agree": "probe_agrees (confidence.py:59), both arms",
                                        "ci": "gaps.cluster_ci, question clusters, seed from config",
                                        "rq2": "gaps.decompose with the run's primary internal measure (rq2 decision)"}},
                       out_root=a.out)
    print(f"wrote {pc.runio.rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
