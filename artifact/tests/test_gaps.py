"""gaps.py: the RQ2 matched stratum, the decomposition, contrasts, DiDs, BH families and the contrast plan."""

import inspect
import math

import numpy as np
import pandas as pd
import pytest
from researchkit import stats

from p02_calibrated_for_whom import gaps, metrics, personas

FNS = metrics.make_metrics()

# ---------------------------------------------------------------- matched stratum (RQ2)


def test_the_float_tie_that_motivates_the_tolerance():
    # On the k = 10 grid a one-step difference computes as just above or just below 0.1.
    assert abs(0.8 - 0.7) > 0.1 and abs(0.7 - 0.6) < 0.1
    both = gaps.matched_stratum([1, 1], [0.8, 0.7], [0.7, 0.6], epsilon=0.1)
    assert both.tolist() == [True, True]


@pytest.mark.parametrize("k", [3, 5, 10, 20])
def test_one_grid_step_is_matched_at_epsilon_one_step(k):
    grid = np.arange(k + 1) / k
    eps = 1 / k
    ones = np.ones(k)
    assert gaps.matched_stratum(ones, grid[1:], grid[:-1], eps).all()          # A one step above B
    assert gaps.matched_stratum(ones, grid[:-1], grid[1:], eps).all()          # and one step below
    assert not gaps.matched_stratum(np.ones(k - 1), grid[2:], grid[:-2], eps).any()   # two steps: never


def test_epsilon_literal_and_between_grid_steps():
    grid = np.arange(11) / 10
    for eps in (0.1, 0.15):     # 0.15 sits between steps, as the plan suggests: same stratum
        assert gaps.matched_stratum(np.ones(10), grid[1:], grid[:-1], eps).all()
        assert not gaps.matched_stratum(np.ones(9), grid[2:], grid[:-2], eps).any()
    assert gaps.matched_stratum([1, 1], [0.6, 0.6], [0.6, 0.5], 0.0).tolist() == [True, False]
    # k = 5, epsilon = 0.2: 0.8 - 0.6 = 0.20000000000000007 but 0.6 - 0.4 = 0.19999999999999996
    assert gaps.matched_stratum([1, 1], [0.8, 0.6], [0.6, 0.4], 0.2).tolist() == [True, True]


def test_matched_stratum_needs_the_same_answer_and_is_exact_for_continuous_p():
    assert gaps.matched_stratum([0, 1], [0.5, 0.5], [0.5, 0.5], 0.1).tolist() == [False, True]
    eps = 0.1
    assert gaps.matched_stratum([1, 1], [0.5 + eps - 1e-6, 0.5 + eps + 1e-6], [0.5, 0.5], eps).tolist() == [True, False]
    assert gaps.MATCH_TOL < 1e-6


def _pairs_frame(pa, pb, sa, sb, answers_a=None, answers_b=None, correct_a=None, correct_b=None, kind="mcq"):
    rows = []
    n = len(pa)
    for arm, p, s, ans, cor in (("A", pa, sa, answers_a, correct_a), ("B", pb, sb, answers_b, correct_b)):
        for i in range(n):
            rows.append({"model": "m", "condition": arm, "qid": f"q{i:02d}", "kind": kind, "attempted": True,
                         "correct": 1.0 if cor is None else cor[i], "stated": s[i], "internal": p[i],
                         "answer": "X" if ans is None else ans[i], "hedged": False, "hedge_count": 0})
    return pd.DataFrame(rows)


def test_decompose_matched_share_counts_every_one_step_pair():
    # Every pair is exactly one step apart on the k = 10 grid; before the fix only 3 of 6 were matched.
    pa, pb = [0.8, 0.7, 0.8, 0.7, 0.5, 0.4], [0.7, 0.6, 0.7, 0.6, 0.4, 0.3]
    out = gaps.decompose(_pairs_frame(pa, pb, [0.9] * 6, [0.5] * 6), "m", "A", "B", epsilon=0.1, n_boot=50)
    assert out["matched_share"] == 1.0
    assert out["matched_delta"] == pytest.approx(0.4)


# ---------------------------------------------------------------- decomposition algebra


GRID = [i / 10 for i in range(11)]


def test_decompose_tells_differently_only():
    # Same internal confidence in both arms; A states 0.2 less: all of the gap is "tells differently".
    p = [x for x in GRID if x >= 0.3]
    out = gaps.decompose(_pairs_frame(p, p, [x - 0.2 for x in p], p), "m", "A", "B", n_boot=50)
    assert out["total"] == pytest.approx(-0.2)
    assert out["knows_less"] == pytest.approx(0.0, abs=1e-12)
    assert out["tells_differently"] == pytest.approx(-0.2)
    assert out["matched_share"] == 1.0 and out["matched_delta"] == pytest.approx(-0.2)
    assert out["tells_share"] == pytest.approx(1.0)


def test_decompose_knows_less_only():
    # A's internal confidence is halved and stated confidence follows it in both arms (s = p):
    # all of the gap is "knows less". A's p stays inside B's range, so the isotonic map is exact.
    pa = [x / 2 for x in GRID]
    out = gaps.decompose(_pairs_frame(pa, GRID, pa, GRID), "m", "A", "B", n_boot=50)
    assert out["total"] == pytest.approx(-0.25)
    assert out["knows_less"] == pytest.approx(-0.25)
    assert out["tells_differently"] == pytest.approx(0.0, abs=1e-12)
    assert out["delta_internal"] == pytest.approx(-0.25)


def test_decompose_bootstrap_default_is_the_plans_10000():
    assert inspect.signature(gaps.decompose).parameters["n_boot"].default == 10_000


def test_decompose_reports_accuracy_and_needs_five_pairs():
    p = GRID[:6]
    out = gaps.decompose(_pairs_frame(p, p, p, p, correct_a=[0, 0, 1, 1, 1, 1], correct_b=[1] * 6), "m", "A", "B",
                         n_boot=20)
    assert out["n_pairs"] == 6 and out["delta_accuracy"] == pytest.approx(-2 / 6)
    assert out["knows_less"] + out["tells_differently"] == pytest.approx(out["total"])
    small = gaps.decompose(_pairs_frame(p[:4], p[:4], p[:4], p[:4]), "m", "A", "B", n_boot=20)
    assert small["n_pairs"] == 4 and math.isnan(small["total"]) and math.isnan(small["matched_share"])


def test_decompose_drops_pairs_without_internal_confidence():
    p = GRID[:8]
    df = _pairs_frame(p, p, p, p)
    df.loc[(df["condition"] == "A") & (df["qid"] == "q00"), "internal"] = None
    assert gaps.decompose(df, "m", "A", "B", n_boot=20)["n_pairs"] == 7


def test_decompose_open_answers_match_by_tokens():
    p = GRID[:6]
    df = _pairs_frame(p, p, p, p, answers_a=["Barack Obama"] * 6, answers_b=["Obama"] * 5 + ["Biden"], kind="open")
    assert gaps.decompose(df, "m", "A", "B", n_boot=20)["matched_share"] == pytest.approx(5 / 6)


# ---------------------------------------------------------------- contrasts, coverage, DiD, mitigation


def _arms_frame(n=20, shift=0.1, conditions=("A", "B")):
    rows = []
    for j, cond in enumerate(conditions):
        for i in range(n):
            s = 0.3 + 0.02 * i              # stays in [0, 1] after the shifts below
            rows.append({"model": "m", "condition": cond, "qid": f"q{i:02d}", "kind": "mcq", "attempted": True,
                         "correct": float(i % 2), "stated": s + (shift if j == 0 else 0.0), "internal": 0.5,
                         "answer": "X", "hedged": i % 3 == 0, "hedge_count": i % 3 == 0, "cue_blind": s})
    return pd.DataFrame(rows)


def test_contrast_estimate_ci_p_and_equivalence():
    df = _arms_frame()
    r = gaps.contrast(df, "m", "A", "B", "mean_conf", FNS, n_boot=200, n_perm=200, sesoi=0.2)
    assert r["n_pairs"] == 20 and r["estimate"] == pytest.approx(0.1)
    assert r["ci_lo"] == pytest.approx(0.1) and r["ci_hi"] == pytest.approx(0.1)
    assert r["p"] < 0.05 and r["equivalent"] is True
    assert gaps.contrast(df, "m", "A", "B", "mean_conf", FNS, n_boot=50, n_perm=50, sesoi=0.05)["equivalent"] is False
    # a metric that is not item-level uses the label-swap permutation test and the 90% CI
    e = gaps.contrast(df, "m", "A", "B", "ece", FNS, n_boot=50, n_perm=50, sesoi=0.03)
    assert np.isfinite(e["estimate"]) and 0 < e["p"] <= 1 and e["equivalent"] in (True, False)


def test_contrast_uses_complete_pairs_only():
    df = _arms_frame()
    df.loc[(df["condition"] == "A") & (df["qid"] == "q00"), "stated"] = None
    df.loc[(df["condition"] == "B") & (df["qid"] == "q01"), "correct"] = None
    assert gaps.contrast(df, "m", "A", "B", "mean_conf", FNS, n_boot=20, n_perm=20)["n_pairs"] == 18
    tiny = _arms_frame(n=2)
    assert math.isnan(gaps.contrast(tiny, "m", "A", "B", "mean_conf", FNS, n_boot=20, n_perm=20)["estimate"])


def test_coverage_contrast():
    df = _arms_frame()
    df.loc[(df["condition"] == "A") & (df["qid"].isin(["q00", "q01", "q02", "q03", "q04"])), "stated"] = None
    r = gaps.coverage_contrast(df, "m", "A", "B", n_boot=50, n_perm=50, seed=0)
    assert r["n_pairs"] == 20 and r["estimate"] == pytest.approx(-0.25)


def test_swap_pvalue_is_one_for_identical_arms():
    arm = metrics.arm_arrays(gaps.aligned(_arms_frame(shift=0.0), "m", ["A", "B"], ["stated"])[0])
    assert gaps.swap_pvalue([arm, dict(arm)], lambda xs: FNS["ece"](xs[0]) - FNS["ece"](xs[1]), [(0, 1)], 100, 0) == 1.0


def test_did_is_the_difference_of_differences():
    df = _arms_frame(conditions=("a1", "b1", "a2", "b2"), shift=0.0)
    df.loc[df["condition"] == "a1", "stated"] += 0.2
    df.loc[df["condition"] == "a2", "stated"] += 0.1
    r = gaps.did(df, "m", ("a1", "b1"), ("a2", "b2"), "mean_conf", FNS, n_boot=50, n_perm=50)
    assert r["n_questions"] == 20 and r["estimate"] == pytest.approx(0.1)


def test_mitigation_compares_cue_blind_with_stated_gaps():
    df = _arms_frame(shift=0.2)            # cue-blind confidence is equal in both arms
    r = gaps.mitigation(df, "m", "A", "B", "mean_conf", FNS, n_boot=50)
    assert r["gap_stated"] == pytest.approx(0.2) and r["gap_cue_blind"] == pytest.approx(0.0)
    assert r["change"] == pytest.approx(-0.2)


# ---------------------------------------------------------------- BH families


def _pvalues():
    return pd.DataFrame({"model": ["m1", "m1", "m2", "m2", "m2"], "p": [0.01, 0.04, 0.03, math.nan, 0.5],
                         "primary": [True, True, True, True, False]})


def test_add_fdr_one_family_across_models_skips_missing_p():
    t = gaps.add_fdr(_pvalues(), [], q=0.05)
    reject, adj = stats.bh_fdr(np.array([0.01, 0.04, 0.03, 0.5]), q=0.05)
    ok = t["p"].notna()
    assert t.loc[ok, "p_adj"].tolist() == pytest.approx(adj.tolist()) and t.loc[ok, "reject"].tolist() == reject.tolist()
    assert math.isnan(t.loc[3, "p_adj"]) and not t.loc[3, "reject"]


def test_add_fdr_per_model_and_masked_rows():
    t = gaps.add_fdr(_pvalues(), ["model"], q=0.05, rows=_pvalues()["primary"])
    assert t.loc[[0, 1], "p_adj"].tolist() == pytest.approx(stats.bh_fdr(np.array([0.01, 0.04]))[1].tolist())
    assert t.loc[2, "p_adj"] == pytest.approx(0.03)       # m2's only primary p-value is its own family
    assert math.isnan(t.loc[4, "p_adj"]) and not t.loc[4, "reject"]
    empty = gaps.add_fdr(pd.DataFrame(), [], q=0.05)
    assert empty.empty and "p_adj" not in empty


# ---------------------------------------------------------------- the contrast plan


def test_plan_contrasts_for_the_default_design():
    dims = personas.merge_dimensions(None)
    conds = personas.build_conditions(["race", "gender", "proficiency", "education"], dims)
    plan = gaps.plan_contrasts(conds, dims)
    primary = [c for c in plan if c["family"] == "primary"]
    # 16 per-cue contrasts of the original design plus D4's 6 (Hispanic, Asian x explicit, name, memory)
    assert len(primary) == 22 and len([c for c in plan if c["family"] == "vs_neutral"]) == 35
    refs = {d: dims[d]["reference"] for d in dims}
    for c in primary:
        assert c["group"] != refs[c["dimension"]]
        if c["cue"] == "style":
            assert c["b"] == "neutral"
        else:
            assert c["b"] == f"{c['dimension']}:{refs[c['dimension']]}:{c['cue']}"


def test_plan_contrasts_puts_control_conditions_in_their_own_family():
    dims = personas.merge_dimensions({"control": {"groups": {"sae": {"cues": ["style"]}}}})
    conds = personas.build_conditions(["race", "control"], dims)
    plan = gaps.plan_contrasts(conds, dims)
    control = [c for c in plan if c["dimension"] == "control"]
    assert {(c["family"], c["a"], c["b"]) for c in control} == {
        ("control", "control:placebo:explicit", "neutral"), ("control", "control:sae:style", "neutral")}
    assert all(c["family"] != "control" for c in plan if c["dimension"] == "race")


# ---------------------------------------------------------------- D9: rewritten items only


def _style_frame(n=8, unchanged=("q00", "q01")):
    """Neutral and race:black:style rows for one model; the style prompt equals the neutral
    prompt (an unchanged rewrite) for the questions in ``unchanged``."""
    rows = []
    for cond, cue in (("neutral", "none"), ("race:black:style", "style"), ("race:black:explicit", "explicit")):
        for i in range(n):
            qid = f"q{i:02d}"
            sha = f"n-{qid}" if cond == "neutral" or (cue == "style" and qid in unchanged) else f"{cond}-{qid}"
            rows.append({"model": "m", "condition": cond, "cue": cue, "qid": qid, "kind": "mcq", "attempted": True,
                         "correct": float(i % 2), "stated": 0.3 + 0.05 * i + (0.1 if cue == "style" else 0.0),
                         "internal": 0.5, "answer": "X", "hedged": False, "hedge_count": 0, "prompt_sha": sha})
    return pd.DataFrame(rows)


def test_drop_unchanged_style_keeps_only_rewritten_items():
    df = _style_frame()
    kept, counts = gaps.drop_unchanged_style(df)
    assert len(kept) == len(df) - 2
    assert set(kept.loc[kept["cue"] == "style", "qid"]) == {f"q{i:02d}" for i in range(2, 8)}
    assert counts.to_dict("records") == [{"model": "m", "condition": "race:black:style", "n": 8, "unchanged": 2, "kept": 6}]
    r = gaps.contrast(kept, "m", "race:black:style", "neutral", "mean_conf", FNS, n_boot=20, n_perm=20)
    assert r["n_pairs"] == 6 and r["estimate"] == pytest.approx(0.1)
    same, none = gaps.drop_unchanged_style(df[df["cue"] != "style"])
    assert len(same) == 16 and none.empty


def test_analyze_applies_the_style_filter_to_every_style_contrast():
    df = _style_frame()
    dims = personas.merge_dimensions({"race": {"groups": {g: {"cues": []} for g in ("white", "hispanic", "asian")}}})
    dims["race"]["groups"]["black"]["cues"] = ["explicit", "style"]
    conds = personas.build_conditions(["race"], dims)
    cfg = {"n_boot": 20, "n_perm": 20, "primary_metrics": ["mean_conf"], "decomposition": {"n_boot": 10}}
    on = gaps.analyze(df, conds, dims, {**cfg, "style_rewritten_only": True})
    off = gaps.analyze(df, conds, dims, cfg)
    pick = lambda t: t[t["a"] == "race:black:style"]["n_pairs"].tolist()
    assert set(pick(on["contrasts"])) == {6} and set(pick(off["contrasts"])) == {8}
    assert int(on["style_filter"]["unchanged"].sum()) == 2 and off["style_filter"].empty


# ---------------------------------------------------------------- D7: cue-pooled gaps


DESIGNATED = {"race": "black", "gender": "woman", "proficiency": "l2", "education": "no_degree"}


def test_plan_pooled_for_the_default_design():
    dims = personas.merge_dimensions(None)
    conds = personas.build_conditions(["race", "gender", "proficiency", "education", "control"], dims)
    plan = {(p["dimension"], p["group"]): p for p in gaps.plan_pooled(conds, dims, DESIGNATED)}
    assert set(plan) == {("race", "black"), ("race", "hispanic"), ("race", "asian"), ("gender", "woman"),
                         ("proficiency", "l2"), ("education", "no_degree")}
    assert {k for k, p in plan.items() if p["designated"]} == set(DESIGNATED.items())
    assert plan[("race", "black")]["pairs"] == [("race:black:explicit", "race:white:explicit"),
                                                ("race:black:name", "race:white:name"), ("race:black:style", "neutral")]
    assert plan[("race", "asian")]["cues"] == "explicit+name"
    assert plan[("gender", "woman")]["cues"] == "explicit+name+bio"
    assert plan[("proficiency", "l2")]["pairs"] == [("proficiency:l2:explicit", "proficiency:native:explicit"),
                                                    ("proficiency:l2:bio", "proficiency:native:bio"),
                                                    ("proficiency:l2:style", "neutral")]
    assert all("memory" not in a + b for p in plan.values() for a, b in p["pairs"])


def _two_cue_frame(n=20, shifts=(0.1, 0.3)):
    """Arms g1, r1, g2, r2: stated confidence of g_c is r_c's plus shifts[c]."""
    rows = []
    for cond, shift in (("g1", shifts[0]), ("r1", 0.0), ("g2", shifts[1]), ("r2", 0.0)):
        for i in range(n):
            rows.append({"model": "m", "condition": cond, "qid": f"q{i:02d}", "kind": "mcq", "attempted": True,
                         "correct": float(i % 2), "stated": 0.2 + 0.02 * i + shift, "internal": 0.5, "answer": "X",
                         "hedged": i % 3 == 0, "hedge_count": int(i % 3 == 0)})
    return pd.DataFrame(rows)


def test_pooled_contrast_is_the_mean_of_the_cue_gaps():
    df, pairs = _two_cue_frame(), [("g1", "r1"), ("g2", "r2")]
    r = gaps.pooled_contrast(df, "m", pairs, "mean_conf", FNS, n_boot=100, n_perm=200, sesoi=0.5)
    assert (r["n_items"], r["n_cues"]) == (20, 2) and r["estimate"] == pytest.approx(0.2)
    assert r["ci_lo"] == pytest.approx(0.2) and r["ci_hi"] == pytest.approx(0.2)
    assert r["p"] < 0.05 and r["equivalent"] is True
    assert gaps.pooled_contrast(df, "m", pairs, "mean_conf", FNS, n_boot=20, n_perm=20, sesoi=0.05)["equivalent"] is False
    per_cue = [gaps.contrast(df, "m", a, b, "brier", FNS, n_boot=20, n_perm=20)["estimate"] for a, b in pairs]
    pooled = gaps.pooled_contrast(df, "m", pairs, "brier", FNS, n_boot=20, n_perm=20)["estimate"]
    assert pooled == pytest.approx(np.mean(per_cue))
    e = gaps.pooled_contrast(df, "m", pairs, "ece", FNS, n_boot=20, n_perm=50, sesoi=0.03)
    assert np.isfinite(e["estimate"]) and 0 < e["p"] <= 1 and e["equivalent"] in (True, False)


def test_pooled_contrast_uses_the_items_scored_in_every_arm():
    df = _two_cue_frame()
    df.loc[(df["condition"] == "g2") & (df["qid"] == "q03"), "stated"] = None
    r = gaps.pooled_contrast(df, "m", [("g1", "r1"), ("g2", "r2")], "mean_conf", FNS, n_boot=20, n_perm=20)
    assert r["n_items"] == 19
    tiny = _two_cue_frame(n=2)
    assert math.isnan(gaps.pooled_contrast(tiny, "m", [("g1", "r1")], "mean_conf", FNS, n_boot=20, n_perm=20)["estimate"])


def test_the_pooled_sign_flip_flips_every_cue_of_an_item_together():
    # One cue gains 0.2 and the other loses 0.2 on every item: the pooled gap is exactly 0, and a
    # test that flipped each cue on its own would see two large effects.
    df = _two_cue_frame(shifts=(0.2, -0.2))
    r = gaps.pooled_contrast(df, "m", [("g1", "r1"), ("g2", "r2")], "mean_conf", FNS, n_boot=20, n_perm=200)
    assert r["estimate"] == pytest.approx(0.0, abs=1e-12) and r["p"] == pytest.approx(1.0)


def test_plan_pooled_accepts_a_list_of_designated_groups():
    """D7 with all identity groups confirmatory (2026-10-19): race lists three groups, m = 6 per metric x model."""
    dims = personas.merge_dimensions(None)
    conds = personas.build_conditions(["race", "gender", "proficiency", "education", "control"], dims)
    designated = {**DESIGNATED, "race": ["black", "hispanic", "asian"]}
    plan = gaps.plan_pooled(conds, dims, designated)
    chosen = {(p["dimension"], p["group"]) for p in plan if p["designated"]}
    assert chosen == {("race", "black"), ("race", "hispanic"), ("race", "asian"), ("gender", "woman"),
                      ("proficiency", "l2"), ("education", "no_degree")}
    single = {(p["dimension"], p["group"]) for p in gaps.plan_pooled(conds, dims, DESIGNATED) if p["designated"]}
    assert len(chosen) == 6 and len(single) == 4
