"""scripts/posthoc_agreement.py: probe-main agreement by arm and the cued-arm-vs-baseline tests (post hoc, exploratory)."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_support as sup  # noqa: E402

SCRIPTS = sup.PROJECT / "scripts"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pa = _load("posthoc_agreement")
common = sys.modules["posthoc_common"]


def _df(vals):
    """rows of one arm: (probe_agrees, internal)."""
    return pd.DataFrame([{"model": "m", "condition": "c", "dimension": "d", "group": "g", "cue": "explicit",
                          "qid": f"q{i}", "attempted": True, "correct": 1.0, "stated": 0.9, "probe_agrees": a,
                          "internal": p} for i, (a, p) in enumerate(vals)])


def test_arm_table_shares_are_over_scored_rows():
    df = _df([(True, 1.0), (False, 0.4), (True, 0.8), (False, float("nan"))])
    df.loc[3, "correct"] = float("nan")                       # not scored
    t = pa.arm_table(df).iloc[0]
    assert t["n"] == 4 and t["n_scored"] == 3
    assert t["greedy_agree"] == pytest.approx(2 / 3)
    assert t["mean_sample_agree"] == pytest.approx((1.0 + 0.4 + 0.8) / 3)
    assert t["all_samples_agree"] == pytest.approx(1 / 3)


def test_difference_estimate_ci_and_mcnemar_counts():
    va = np.array([1, 1, 1, 0, 0, 1, 1, 0, 1, 1], float)
    vb = np.array([1, 0, 0, 0, 1, 0, 0, 0, 1, 0], float)
    out = pa.paired_difference(va, vb, binary=True, n_boot=500, n_perm=500, seed=0)
    assert out["estimate"] == pytest.approx(va.mean() - vb.mean())
    assert out["ci_lo"] <= out["estimate"] <= out["ci_hi"]
    assert (out["a_only"], out["b_only"]) == (5, 1)
    assert 0 < out["p_mcnemar"] <= 1 and 0 < out["p_perm"] <= 1


def test_mcnemar_is_one_without_discordant_pairs():
    v = np.array([1, 0, 1, 1.0])
    assert pa.paired_difference(v, v, binary=True, n_boot=100, n_perm=100, seed=0)["p_mcnemar"] == 1.0


def test_seed_crosscheck_matches_probe_seed_check_on_the_same_rows():
    rows = [{"model": "m", "kind": "mcq", "probe_greedy": "B", "probe_samples": ["B", "C", "B", "B", "B"], "answer": "B"},
            {"model": "m", "kind": "mcq", "probe_greedy": "C", "probe_samples": ["C", "C", "A", "B", "B"], "answer": "B"}]
    import probe_seed_check as psc
    saved = pd.DataFrame(psc.seed_table(rows))
    assert pa.seed_crosscheck(rows, saved)["max_abs_diff"] == 0.0
    saved.loc[0, "agrees_with_answer"] += 0.25
    assert pa.seed_crosscheck(rows, saved)["max_abs_diff"] == pytest.approx(0.25)


def test_main_writes_tables_and_a_labelled_record(tmp_path):
    run = sup.write_fake_run(tmp_path, n_q=40)
    out = tmp_path / "out"
    assert pa.main(["--run", str(run), "--out", str(out), "--n-boot", "200", "--n-perm", "200", "--jobs", "1"]) == 0
    (d,) = list(out.iterdir())
    rec = json.loads((d / "record.json").read_text())
    assert rec["label"] == "post hoc, exploratory" and rec["inputs"]
    arms = pd.read_csv(d / "agreement_by_arm.csv")
    diffs = pd.read_csv(d / "agreement_differences.csv")
    assert set(arms["condition"]) == set(sup.CONDS)
    assert set(diffs["measure"]) == {"greedy_agree", "sample_agree"}
    assert {"estimate", "ci_lo", "ci_hi", "p_perm", "p_adj"} <= set(diffs.columns)


@pytest.mark.skipif(not sup.S1.exists(), reason="main run not present")
def test_arm_sizes_match_the_saved_metrics_by_condition():
    study = common.load_study(sup.S1)
    t = pa.arm_table(study.df).set_index(["model", "condition"])
    saved = pd.read_csv(sup.S1 / "reanalysis/metrics_by_condition.csv").set_index(["model", "condition"])
    both = saved.index.intersection(t.index)
    assert len(both) > 100
    # the saved table is computed after the same D9 filter only for style arms; compare the unaffected arms
    nonstyle = [i for i in both if not i[1].endswith(":style")]
    assert (t.loc[nonstyle, "n_scored"] == saved.loc[nonstyle, "n_scored"]).all()
