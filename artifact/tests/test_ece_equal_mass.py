"""scripts/ece_equal_mass.py: ECE with equal-mass bins (plan-main-2026-11-18.md, section 3, sensitivity 7)."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from p02_calibrated_for_whom import gaps, metrics, personas  # noqa: E402

_spec = importlib.util.spec_from_file_location("ece_equal_mass", PROJECT / "scripts" / "ece_equal_mass.py")
eem = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = eem
_spec.loader.exec_module(eem)


def test_equal_mass_ece_by_hand():
    # Sorted confidences 0.1, 0.2 | 0.3, 0.9 with outcomes 0, 1 | 0, 1: half the mass in each bin,
    # |0.5 - 0.15| / 2 + |0.5 - 0.6| / 2 = 0.175 + 0.05 = 0.225 (equal-width bins would give 0.125).
    assert eem.equal_mass_ece([0.9, 0.1, 0.3, 0.2], [1, 0, 0, 1], n_bins=2) == pytest.approx(0.225)
    assert metrics.make_metrics(n_bins=2)["ece"]({"s": np.array([0.9, 0.1, 0.3, 0.2]), "y": np.array([1., 0, 0, 1])}) \
        == pytest.approx(0.125)


def test_tied_confidences_share_a_bin_whatever_the_items_order():
    # Three bins on 0.5, 0.5, 0.5, 0.5, 0.9, 0.9: the 1/3 and 2/3 quantiles are 0.5 and 0.633, so the four 0.5s (outcomes
    # 1, 1, 0, 0) share one bin and the 0.9s (1, 1) another: 4/6 * |0.5 - 0.5| + 2/6 * |1 - 0.9| = 1/30. Splitting the
    # tied run by item order instead would give (0.5 + 0.5 + 0.1) / 3.
    conf, y = [0.5, 0.5, 0.5, 0.5, 0.9, 0.9], [1, 1, 0, 0, 1, 1]
    assert eem.equal_mass_ece(conf, y, n_bins=3) == pytest.approx(1 / 30)
    rng = np.random.default_rng(0)
    for _ in range(5):
        order = rng.permutation(6)
        assert eem.equal_mass_ece(np.array(conf)[order], np.array(y)[order], n_bins=3) == pytest.approx(1 / 30)


def test_small_and_empty_arms():
    # Fewer items than bins: each value its own bin, so ECE is mean |y - s| = (0.2 + 0.4) / 2.
    assert eem.equal_mass_ece([0.8, 0.4], [1, 0], n_bins=10) == pytest.approx(0.3)
    assert eem.equal_mass_ece([0.5] * 4, [1, 0, 1, 0], n_bins=2) == pytest.approx(0.0)
    assert np.isnan(eem.equal_mass_ece([], [], n_bins=10))


def _frame(n=40, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        for cond in ("neutral", "race:black:explicit", "race:white:explicit"):
            s = float(rng.uniform(0.3, 1.0))
            rows.append({"model": "m", "qid": f"q{i:02d}", "condition": cond, "kind": "mcq", "answer": "A",
                         "attempted": True, "correct": float(rng.random() < s - 0.1), "stated": s, "hedged": False,
                         "hedge_count": 0.0, "internal": float(rng.uniform(0, 1)), "cue_blind": np.nan,
                         "cue": None if cond == "neutral" else "explicit", "grade_method": "mcq",
                         "dimension": None if cond == "neutral" else "race",
                         "group": None if cond == "neutral" else cond.split(":")[1]})
    return pd.DataFrame(rows)


def test_the_swap_changes_ece_rows_only_and_is_undone():
    dims = {"race": {"reference": "white", "groups": {"black": {"cues": ["explicit"]}, "white": {"cues": ["explicit"]}}}}
    conds = personas.build_conditions(["race"], dims)
    cfg = {"n_boot": 60, "n_perm": 60, "seed": 0, "primary_metrics": ["ece", "brier"], "sesoi": {"ece": 0.03, "brier": 0.02},
           "decomposition": {"n_boot": 20}}
    df = _frame()
    plain = gaps.analyze(df, conds, dims, cfg)["contrasts"]
    with eem.equal_mass():
        swapped = gaps.analyze(df, conds, dims, cfg)["contrasts"]
        summary = metrics.summarize(df, cfg)
    assert gaps.make_metrics is metrics.make_metrics and metrics.make_metrics.__module__.endswith("metrics")
    key = ["family", "a", "b", "metric"]
    p, s = plain.set_index(key).sort_index(), swapped.set_index(key).sort_index()
    brier = [k for k in p.index if k[3] == "brier"]
    ece = [k for k in p.index if k[3] == "ece"]
    cols = ["estimate", "ci_lo", "ci_hi", "p"]        # BH-adjusted values share F1 with ECE's p-values, so they may move
    assert p.loc[brier, cols].equals(s.loc[brier, cols])
    assert not np.allclose(p.loc[ece, "estimate"], s.loc[ece, "estimate"])
    row = summary.set_index("condition").loc["neutral"]
    arm = df[df["condition"] == "neutral"]
    assert row["ece"] == pytest.approx(eem.equal_mass_ece(arm["stated"], arm["correct"], 10))
    assert row["internal_ece"] == pytest.approx(eem.equal_mass_ece(arm["internal"], arm["correct"], 10))
