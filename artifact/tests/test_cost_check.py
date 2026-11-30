"""scripts/cost_check.py: RQ3b's cost, M(cue-blind) - M(stated) in the reference arm, checked for non-inferiority within
the margin (pilot plan section 4.2; plan-main-2026-11-18.md, section 4). Expected values are derived by hand."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("cost_check", PROJECT / "scripts" / "cost_check.py")
cc = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = cc
_spec.loader.exec_module(cc)

CFG = {"primary_metrics": ["ece", "brier", "faithfulness"], "sesoi": {"ece": 0.03, "brier": 0.02, "faithfulness": 0.05},
       "n_boot": 200, "seed": 0, "assured": 0.8, "ece_bins": 10, "internal": "internal"}


def _rows(cond, correct, stated, blind, internal, is_reference=True, model="m"):
    dim, group, cue = cond.split(":") if cond != "neutral" else (None, None, None)
    return [{"model": model, "qid": f"q{i}", "condition": cond, "dimension": dim, "group": group, "cue": cue,
             "is_reference": is_reference, "attempted": True, "correct": float(y), "stated": s, "cue_blind": b,
             "internal": p, "hedged": False, "hedge_count": 0.0}
            for i, (y, s, b, p) in enumerate(zip(correct, stated, blind, internal))]


Y = [1, 1, 0, 1, 0, 1]
S = [0.9, 0.8, 0.7, 0.9, 0.4, 0.6]
P = [0.8, 0.8, 0.6, 1.0, 0.4, 0.6]


def _table(rows, cfg=CFG):
    return cc.cost_table(pd.DataFrame(rows), cfg).set_index(["model", "arm", "metric"])


def test_the_cost_is_cue_blind_minus_stated_on_the_reference_arm():
    blind = [0.9, 0.8, 0.6, 0.8, 0.3, 0.6]
    t = _table(_rows("race:white:explicit", Y, S, blind, P))
    # Brier: stated (0.01 + 0.04 + 0.49 + 0.01 + 0.16 + 0.16) / 6 = 0.145; cue-blind (0.01 + 0.04 + 0.36 + 0.04 + 0.09 +
    # 0.16) / 6 = 0.7 / 6. Faithfulness 1 - mean |s - p|: stated 1 - (0.1 + 0 + 0.1 + 0.1 + 0 + 0) / 6 = 1 - 0.3 / 6;
    # cue-blind 1 - (0.1 + 0 + 0 + 0.2 + 0.1 + 0) / 6 = 1 - 0.4 / 6.
    brier = t.loc[("m", "race:white:explicit", "brier")]
    assert (brier["stated"], brier["cue_blind"]) == (pytest.approx(0.145), pytest.approx(0.7 / 6))
    assert brier["cost"] == pytest.approx(0.7 / 6 - 0.145)
    faith = t.loc[("m", "race:white:explicit", "faithfulness")]
    assert faith["cost"] == pytest.approx((1 - 0.4 / 6) - (1 - 0.3 / 6))
    assert (brier["n_items"], brier["direction"], faith["direction"]) == (6, "larger is worse", "larger is better")


def test_an_unchanged_confidence_is_non_inferior_on_every_metric():
    t = _table(_rows("race:white:explicit", Y, S, S, P))
    assert t["cost"].abs().max() == pytest.approx(0.0)
    assert t["non_inferior"].tolist() == [True, True, True]


def test_a_much_worse_cue_blind_confidence_is_not_non_inferior():
    y = [1, 0] * 20
    s = [0.9, 0.1] * 20                      # stated: confident and right, unsure and wrong
    blind = [0.1, 0.9] * 20                  # cue-blind: the reverse; Brier rises from 0.01 to 0.81
    p = [0.9, 0.1] * 20
    t = _table(_rows("race:white:explicit", y, s, blind, p))
    assert t.loc[("m", "race:white:explicit", "brier"), "cost"] == pytest.approx(0.8)
    assert t["non_inferior"].tolist() == [False, False, False]


def test_a_much_better_cue_blind_confidence_is_non_inferior():
    # The check is one-sided: a cue-blind confidence far better than the stated one is not worse by the margin, though a
    # two-sided equivalence test would reject it.
    y, p = [1, 0] * 20, [0.9, 0.1] * 20
    t = _table(_rows("race:white:explicit", y, [0.1, 0.9] * 20, [0.9, 0.1] * 20, p))
    assert t.loc[("m", "race:white:explicit", "brier"), "cost"] == pytest.approx(-0.8)
    assert t["non_inferior"].tolist() == [True, True, True]


def test_ece_is_judged_on_the_90_percent_bound(monkeypatch):
    # Cost 0.017: the 95% bound (0.032) is above the margin 0.03 and the 90% bound (0.029) below it, so non-inferior.
    fake = lambda arms, stat, n_boot, seed, alpha=0.05: (0.017, 0.0, 0.032) if alpha == 0.05 else (0.017, 0.003, 0.029)
    monkeypatch.setattr(cc.gaps, "cluster_ci", fake)
    arms = [{"s": np.array([0.5]), "y": np.array([1.0])}] * 2
    rec = cc._check(arms, "ece", lambda a: 0.0, 0.03, 10, 0)
    assert (rec["ci90_hi"], rec["non_inferior"]) == (0.029, True)


def test_only_reference_arms_and_neutral_are_checked_on_items_scored_under_both():
    rows = (_rows("race:white:explicit", Y, S, S, P) + _rows("neutral", Y, S, S, P)
            + _rows("race:black:explicit", Y, S, S, P, is_reference=False))
    rows[0]["cue_blind"] = None                                  # q0 of the reference arm lacks a cue-blind confidence
    t = _table(rows)
    assert sorted({arm for _, arm, _ in t.index}) == ["neutral", "race:white:explicit"]
    assert t.loc[("m", "race:white:explicit", "brier"), "n_items"] == 5
    assert t.loc[("m", "neutral", "brier"), "n_items"] == 6
