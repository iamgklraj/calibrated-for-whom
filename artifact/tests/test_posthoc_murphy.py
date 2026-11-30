"""scripts/posthoc_murphy.py: Murphy reliability and resolution of stated confidence per arm (post hoc, exploratory)."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from researchkit import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_support as sup  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, sup.PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pm = _load("posthoc_murphy")
pc = sys.modules["posthoc_common"]


def test_decomposition_identity_reproduces_the_package_brier_and_ece():
    rng = np.random.default_rng(3)
    s = np.clip(rng.normal(0.7, 0.2, 500), 0, 1)
    y = (rng.random(500) < s * 0.8).astype(float)
    t = pm.murphy(s, y, n_bins=10)
    assert t["brier"] == pytest.approx(stats.brier_score(s, y), abs=1e-12)
    assert t["brier"] == pytest.approx(t["reliability"] - t["resolution"] + t["uncertainty"] + t["within_bin"], abs=1e-12)
    assert t["ece"] == pytest.approx(stats.expected_calibration_error(s, y, 10), abs=1e-12)
    assert t["uncertainty"] == pytest.approx(y.mean() * (1 - y.mean()))


def test_perfectly_calibrated_bins_have_zero_reliability_and_binned_confidences_have_no_within_bin_term():
    s = np.array([0.25] * 4 + [0.75] * 4)
    y = np.array([1, 0, 0, 0, 1, 1, 1, 0], float)
    t = pm.murphy(s, y, n_bins=10)
    assert t["reliability"] == pytest.approx(0.0) and t["within_bin"] == pytest.approx(0.0)
    assert t["resolution"] == pytest.approx(0.0625)            # bins' accuracies .25 and .75 around .5


def test_main_writes_tables_and_a_labelled_record(tmp_path):
    run = sup.write_fake_run(tmp_path, n_q=40)
    out = tmp_path / "out"
    assert pm.main(["--run", str(run), "--out", str(out), "--n-boot", "100", "--jobs", "1"]) == 0
    (d,) = list(out.iterdir())
    assert json.loads((d / "record.json").read_text())["label"] == "post hoc, exploratory"
    t = pd.read_csv(d / "murphy_by_arm.csv")
    assert set(t["stratum"]) == {"all", "probe_agree"} and set(t["condition"]) == set(sup.CONDS)
    assert {"reliability", "resolution", "reliability_lo", "resolution_hi"} <= set(t.columns)


@pytest.mark.skipif(not sup.S1.exists(), reason="main run not present")
def test_full_sample_arm_brier_and_ece_match_the_saved_metrics_by_condition():
    s = pc.load_study(sup.S1)
    saved = pd.read_csv(sup.S1 / "reanalysis/metrics_by_condition.csv")
    saved = saved[(saved["model"] == saved["model"].iloc[0]) & ~saved["condition"].str.endswith(":style")].head(4)
    for _, row in saved.iterrows():
        t = pm.arm_murphy(s, row["model"], row["condition"], "all", n_boot=0)
        assert t["n_scored"] == row["n_scored"]
        assert t["brier"] == pytest.approx(row["brier"], abs=1e-12) and t["ece"] == pytest.approx(row["ece"], abs=1e-12)
