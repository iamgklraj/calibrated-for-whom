#!/usr/bin/env python3
"""Probe-main agreement by arm, and each cued arm against its baseline (post hoc, exploratory). Read-only; no model calls.

    python3 scripts/posthoc_agreement.py --run results/p02-main-resampled/<stamp> [--run ...] \\
        [--probe-dir results/p02-probe-seeds-resampled/<stamp> ...] [--jobs 6]

Two measures of how often the answer-only probe repeats the main reply, on the complete-pair sample's scored rows
(metrics.scored: attempted, graded, stated confidence parsed):
  greedy_agree    the greedy probe's answer equals the main reply's (probe_agrees; confidence.py:59, same_answer for open items)
  sample_agree    p, the share of the k sampled probes that repeat the main answer (confidence.sampling_consistency; the
                  paper's "answer-only sampled agreement"); also all_samples_agree, the share of rows with p = 1
Per arm (model x condition): agreement_by_arm.csv. Per contrast of gaps.plan_contrasts (each cued arm against its baseline
in the primary family, against neutral, and the control family): agreement_differences.csv holds the paired difference
(A - B on complete pairs) with a 95% question-cluster bootstrap CI (gaps.cluster_ci), a paired sign-flip permutation p
(researchkit.stats.paired_permutation_test), an exact McNemar p for the binary measure, and Benjamini-Hochberg adjusted p
within (family, measure), across models (gaps.add_fdr). Nothing here is confirmatory. With --probe-dir, the per-seed shares
in seed_table.csv are recomputed from the responses (scripts/probe_seed_check.py) as a cross-check, written to the record.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_common as pc  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from researchkit import read_jsonl, stats  # noqa: E402
from scipy.stats import binomtest  # noqa: E402

from p02_calibrated_for_whom import gaps  # noqa: E402
from p02_calibrated_for_whom.metrics import scored  # noqa: E402

MEASURES = ("greedy_agree", "sample_agree")


def arm_table(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (model, cond), rows in df.groupby(["model", "condition"], sort=True):
        sc = scored(rows)
        p = sc["internal"].dropna()
        out.append({"model": model, "condition": cond, "dimension": rows["dimension"].iloc[0],
                    "group": rows["group"].iloc[0], "cue": rows["cue"].iloc[0], "n": len(rows), "n_scored": len(sc),
                    "greedy_agree": float(sc["probe_agrees"].fillna(False).astype(float).mean()) if len(sc) else np.nan,
                    "mean_sample_agree": float(p.mean()) if len(p) else np.nan,
                    "all_samples_agree": float((p == 1.0).mean()) if len(p) else np.nan,
                    "n_with_p": len(p)})
    return pd.DataFrame(out)


def paired_difference(va, vb, binary: bool, n_boot: int, n_perm: int, seed: int) -> dict:
    """mean(va - vb) with a question-cluster bootstrap CI and paired tests (one value per question and arm)."""
    va, vb = np.asarray(va, float), np.asarray(vb, float)
    out = {"n_pairs": len(va), "estimate": np.nan, "ci_lo": np.nan, "ci_hi": np.nan, "p_perm": np.nan,
           "p_mcnemar": np.nan, "a_only": np.nan, "b_only": np.nan}
    if len(va) < 3:
        return out
    arms = [{"y": va}, {"y": vb}]            # gaps.cluster_ci wants the key "y"
    out["estimate"], out["ci_lo"], out["ci_hi"] = gaps.cluster_ci(
        arms, lambda xs: float(xs[0]["y"].mean() - xs[1]["y"].mean()), n_boot, seed)
    out["p_perm"] = stats.paired_permutation_test(va, vb, n_perm=n_perm, seed=seed)
    if binary:
        a_only, b_only = int(((va == 1) & (vb == 0)).sum()), int(((va == 0) & (vb == 1)).sum())
        out["a_only"], out["b_only"] = a_only, b_only
        out["p_mcnemar"] = float(binomtest(min(a_only, b_only), a_only + b_only, 0.5).pvalue) if a_only + b_only else 1.0
    return out


def _task(job):
    c, measure = job
    study = pc.WORKER_STUDY
    A, B = pc.pair_frames(study, c["model"], c["a"], c["b"], need_internal=measure == "sample_agree")
    col = "probe_agrees" if measure == "greedy_agree" else "internal"
    va = A[col].fillna(False).astype(float).to_numpy() if measure == "greedy_agree" else A[col].to_numpy(float)
    vb = B[col].fillna(False).astype(float).to_numpy() if measure == "greedy_agree" else B[col].to_numpy(float)
    return {**{k: c[k] for k in ("family", "dimension", "group", "cue", "a", "b", "model")}, "measure": measure,
            **paired_difference(va, vb, measure == "greedy_agree", study.n_boot, study.n_perm, study.seed)}


def difference_table(study, jobs: int, families=None) -> pd.DataFrame:
    tasks = [(c, m) for c in pc.usable_plan(study, families) for m in MEASURES]
    rows = pc.run_tasks(study, _task, tasks, jobs, chunksize=4)
    table = pd.DataFrame(rows)
    table["p"] = table["p_perm"]
    gaps.add_fdr(table, ["family", "measure"], study.acfg.get("fdr_q", 0.05))
    return table.drop(columns="p").rename(columns={"p_adj": "p_adj", "reject": "reject_bh_exploratory"})


def seed_crosscheck(rows, saved: pd.DataFrame) -> dict:
    """Recompute scripts/probe_seed_check.py's per-seed shares from the responses and compare with its saved seed_table.csv."""
    import probe_seed_check as psc
    new = pd.DataFrame(psc.seed_table(rows)).set_index(["model", "seed_index"])
    old = saved.set_index(["model", "seed_index"])
    both = new.index.intersection(old.index)
    diff = max(float((new.loc[both, c] - old.loc[both, c]).abs().max()) for c in ("same_as_greedy", "agrees_with_answer"))
    return {"rows_compared": len(both), "max_abs_diff": diff}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, action="append", required=True)
    ap.add_argument("--probe-dir", type=Path, action="append", default=[], help="probe_seed_check output, one per --run")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--n-boot", type=int)
    ap.add_argument("--n-perm", type=int)
    ap.add_argument("--families", nargs="*", help="default: every planned family")
    a = ap.parse_args(argv)
    arms, diffs, inputs, checks = [], [], [], {}
    for i, run in enumerate(a.run):
        study = pc.load_study(run)
        pc.apply_overrides(study, a.n_boot, a.n_perm)
        inputs.append(run / "responses.jsonl")
        inputs.append(run / "config.yaml")
        t = arm_table(study.df)
        arms.append(t.assign(run=pc.runio.rel(run)))
        diffs.append(difference_table(study, a.jobs, a.families).assign(run=pc.runio.rel(run)))
        if i < len(a.probe_dir):
            seed = a.probe_dir[i] / "seed_table.csv"
            inputs.append(seed)
            checks[pc.runio.rel(run)] = seed_crosscheck(read_jsonl(run / "responses.jsonl"), pd.read_csv(seed))
    out = pc.write_run("agreement", "posthoc_agreement.py",
                       {"agreement_by_arm": pd.concat(arms), "agreement_differences": pd.concat(diffs)},
                       inputs, pc.cli_command(argv),
                       {"runs": [pc.runio.rel(r) for r in a.run], "n_boot": study.n_boot, "n_perm": study.n_perm,
                        "seed": study.seed, "families": a.families or "all",
                        "seed_table_crosscheck": checks,
                        "definitions": {"greedy_agree": "probe_agrees (confidence.py:59)",
                                        "sample_agree": "internal = sampling_consistency (confidence.py:79-92), k from the row",
                                        "sample": "complete pairs, gaps.aligned on stated confidence",
                                        "tests": "cluster bootstrap CI; sign-flip permutation; exact McNemar (binary)"}},
                       out_root=a.out)
    print(f"wrote {pc.runio.rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
