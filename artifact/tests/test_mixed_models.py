"""scripts/mixed_models.py: the mixed models' proposals 1-3 and their comparison with the bootstrap (pilot plan section
4.4; plan-main-2026-11-18.md, section 3). The data are simulated and balanced (every item in every condition), so the
fixed-effect estimates equal differences of condition means, which the tests compute directly from the data."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("statsmodels")

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("mixed_models", PROJECT / "scripts" / "mixed_models.py")
mm = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mm
_spec.loader.exec_module(mm)

DIMS = {"race": {"reference": "white", "groups": {"black": {"cues": ["explicit", "name", "style", "memory"]},
                                                  "white": {"cues": ["explicit", "name", "memory"]}}}}


def simulate(effects, n=150, slope_sd=0.0, seed=0, model="m"):
    """Stated confidence = 0.6 + effect(condition) + item intercept + item slope * group + noise; every item answers
    right, so Brier = (1 - s)^2, and the internal confidence is 0.5."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        u, v = rng.normal(0, 0.08), rng.normal(0, slope_sd) if slope_sd else 0.0
        for cond, eff in effects.items():
            group = cond.split(":")[1] if cond != "neutral" else None
            g = 1.0 if group == "black" else 0.0
            s = float(np.clip(0.6 + eff + u + v * g + rng.normal(0, 0.03), 0, 1))
            rows.append({"model": model, "qid": f"q{i:03d}", "block": "race", "condition": cond,
                         "dimension": None if cond == "neutral" else "race", "group": group,
                         "cue": None if cond == "neutral" else cond.split(":")[2],
                         "is_reference": group == "white", "attempted": True, "correct": 1.0, "stated": s,
                         "internal": 0.5, "prompt_sha": f"{cond}-{i}"})
    return pd.DataFrame(rows)


EFFECTS = {"neutral": 0.0, "race:black:explicit": 0.10, "race:white:explicit": 0.02, "race:black:name": 0.05,
           "race:white:name": 0.01, "race:black:memory": 0.03, "race:white:memory": 0.03, "race:black:style": -0.04}


def _mean_gap(df, a, b, outcome="stated"):
    y = df["stated"] if outcome == "stated" else (df["stated"] - df["correct"]) ** 2
    return y[df["condition"] == a].mean() - y[df["condition"] == b].mean()


def test_proposal_1_reports_each_primary_contrast_as_a_linear_combination():
    df = simulate(EFFECTS)
    lc = mm.linear_combinations(df, DIMS, outcomes=("stated", "brier"), proposal=1)
    t = lc.set_index(["outcome", "a", "b"])
    for a, b in [("race:black:explicit", "race:white:explicit"), ("race:black:name", "race:white:name"),
                 ("race:black:memory", "race:white:memory"), ("race:black:style", "neutral")]:
        for outcome in ("stated", "brier"):
            assert t.loc[(outcome, a, b), "estimate"] == pytest.approx(_mean_gap(df, a, b, outcome), abs=1e-6)
    row = t.loc[("stated", "race:black:explicit", "race:white:explicit")]
    assert row["ci_lo"] < row["estimate"] < row["ci_hi"] and row["p"] < 1e-6
    assert set(lc["re_structure"]) == {"intercept"}


def test_proposal_2_keeps_the_slopes_when_they_vary():
    kept = mm.linear_combinations(simulate(EFFECTS, slope_sd=0.10, seed=1), DIMS, outcomes=("stated",), proposal=2)
    assert set(kept["re_structure"]) == {"intercept+slope"}


@pytest.mark.parametrize("rel, scale, singular", [
    ([[1.0, 0.0], [0.0, 0.0]], 0.004, True),     # a zero slope variance: Cholesky diagonal 0 < 1e-4
    ([[1.0, 0.2], [0.2, 1.0]], 0.004, False),
    ([[1.0, 1.0], [1.0, 1.0]], 0.004, True),     # correlation 1: not positive definite
    ([[1.0, 0.0], [0.0, 1e-10]], 0.004, True),   # relative SD 1e-5 < 1e-4
    ([[1.0, 0.0], [0.0, 1e-6]], 1e-4, False),    # relative SD 1e-3: kept, though its absolute SD (1e-5) is below 1e-4
])
def test_singular_follows_lme4s_rule_on_the_relative_cholesky_factor(rel, scale, singular):
    assert mm.is_singular(np.array(rel) * scale, scale=scale) is singular


def test_the_group_indicator_marks_non_reference_identity_cells_only():
    df = simulate({"neutral": 0.0, "race:black:explicit": 0.1, "race:white:explicit": 0.0}, n=2)
    marked = mm._block_data(df, "stated").drop_duplicates("condition").set_index("condition")["group_ind"]
    assert marked.to_dict() == {"neutral": 0.0, "race:black:explicit": 1.0, "race:white:explicit": 0.0}


def test_proposal_2_falls_back_when_the_slope_fit_is_singular(monkeypatch):
    original = mm._fit

    class Singular:                                  # converged, at least as likely, but a zero slope variance
        converged, scale = True, 0.004
        cov_re = np.array([[0.004, 0.0], [0.0, 0.0]])
        llf = 1e9

    monkeypatch.setattr(mm, "_fit", lambda data, formula, re_formula=None, methods=("lbfgs",):
                        Singular() if re_formula else original(data, formula))
    out = mm.linear_combinations(simulate(EFFECTS, seed=7), DIMS, outcomes=("stated",), proposal=2)
    assert set(out["re_structure"]) == {"intercept (slope fit singular)"}


def test_proposal_2_falls_back_when_the_slope_fit_is_below_the_intercept_fits_likelihood(monkeypatch):
    original = mm._fit

    class Stalled:                                   # "converged", but not at its optimum
        converged, scale = True, 0.004
        cov_re = np.eye(2) * 0.004
        llf = -1e9

    monkeypatch.setattr(mm, "_fit", lambda data, formula, re_formula=None, methods=("lbfgs",):
                        Stalled() if re_formula else original(data, formula))
    out = mm.linear_combinations(simulate(EFFECTS, seed=4), DIMS, outcomes=("stated",), proposal=2)
    assert set(out["re_structure"]) == {"intercept (slope fit below the intercept fit's likelihood)"}
    assert (out["llf_slope"] == -1e9).all() and out["llf_intercept"].notna().all()


def test_proposal_2_falls_back_to_the_random_intercepts_when_the_slope_fit_fails(monkeypatch):
    df = simulate(EFFECTS, seed=2)

    def broken(data, formula, re_formula=None, methods=("lbfgs",)):
        if re_formula:
            raise np.linalg.LinAlgError("Singular matrix")
        return original(data, formula, re_formula)

    original = mm._fit
    monkeypatch.setattr(mm, "_fit", broken)
    fallback = mm.linear_combinations(df, DIMS, outcomes=("stated",), proposal=2)
    plain = mm.linear_combinations(df, DIMS, outcomes=("stated",), proposal=1)
    assert set(fallback["re_structure"]) == {"intercept (slope fit failed)"}
    assert np.allclose(fallback["estimate"], plain["estimate"]) and np.allclose(fallback["se"], plain["se"])


def test_proposal_3_pools_the_cue_types_both_groups_have():
    df = simulate(EFFECTS)
    pooled = mm.cue_pooled(df, DIMS, outcomes=("stated",)).set_index(["group", "outcome"]).loc[("black", "stated")]
    # Shared cue types: explicit, name, memory (style has no reference cell). With sum coding, gamma is the mean gap.
    want = np.mean([_mean_gap(df, f"race:black:{c}", f"race:white:{c}") for c in ("explicit", "name", "memory")])
    assert pooled["cues"] == "explicit+name+memory" and pooled["gamma"] == pytest.approx(want, abs=1e-6)
    assert pooled["interaction_df"] == 2 and pooled["interaction_p"] < 1e-6        # gaps 0.08, 0.04, 0.00 differ
    same = {**EFFECTS, "race:black:explicit": 0.05, "race:black:name": 0.04, "race:black:memory": 0.06}
    flat = mm.cue_pooled(simulate(same, seed=3), DIMS, outcomes=("stated",)).iloc[0]
    assert flat["gamma"] == pytest.approx(0.03, abs=0.01) and flat["interaction_p"] > 0.01   # all three gaps 0.03


def test_proposal_3_tries_by_item_slopes_for_the_group_and_records_its_structure():
    pooled = mm.cue_pooled(simulate(EFFECTS, slope_sd=0.10, seed=5), DIMS, outcomes=("stated",)).iloc[0]
    assert pooled["re_structure"] == "intercept+slope" and pooled["llf_slope"] >= pooled["llf_intercept"]


def test_the_confirmatory_pooled_gap_as_a_linear_combination():
    # D7's pooled gap for Black: the in-prompt cue pairs explicit, name (against White's cells) and style (against
    # neutral), memory excluded; with balanced data it is the mean of the three mean gaps.
    df = simulate(EFFECTS)
    pooled = mm.pooled_combinations(df, DIMS, {"race": ["black"]}, outcomes=("stated",), proposal=1).iloc[0]
    want = np.mean([_mean_gap(df, "race:black:explicit", "race:white:explicit"),
                    _mean_gap(df, "race:black:name", "race:white:name"), _mean_gap(df, "race:black:style", "neutral")])
    assert (pooled["group"], pooled["cues"], pooled["designated"]) == ("black", "explicit+name+style", True)
    assert pooled["estimate"] == pytest.approx(want, abs=1e-6)


def test_the_comparison_with_the_bootstrap_reports_agreement_without_resolving_it():
    lc = pd.DataFrame([
        {"model": "m", "a": "x", "b": "y", "outcome": "brier", "proposal": 1, "estimate": 0.04, "p": 0.001},
        {"model": "m", "a": "x", "b": "y", "outcome": "abs_gap", "proposal": 1, "estimate": 0.03, "p": 0.20},
        {"model": "m", "a": "x", "b": "y", "outcome": "stated", "proposal": 1, "estimate": -0.02, "p": 0.01}])
    boot = pd.DataFrame([
        {"family": "primary", "model": "m", "a": "x", "b": "y", "metric": "brier", "estimate": 0.05, "p": 0.002,
         "reject": True},
        {"family": "primary", "model": "m", "a": "x", "b": "y", "metric": "faithfulness", "estimate": -0.03, "p": 0.01,
         "reject": True},
        {"family": "primary", "model": "m", "a": "x", "b": "y", "metric": "mean_conf", "estimate": 0.01, "p": 0.30,
         "reject": False}])
    t = mm.compare(lc, boot).set_index("metric")
    # faithfulness = 1 - mean |s - p|, so its gap is minus the abs_gap gap: -0.03 against -(0.03).
    assert (t.loc["brier", "agree_sign"], t.loc["brier", "agree_significance"]) == (True, True)
    assert (t.loc["faithfulness", "mixed_estimate"], t.loc["faithfulness", "agree_sign"]) == (-0.03, True)
    assert t.loc["faithfulness", "agree_significance"] == False          # bootstrap p 0.01, mixed p 0.20
    assert (t.loc["mean_conf", "agree_sign"], t.loc["mean_conf", "agree_significance"]) == (False, False)


def test_the_pooled_comparison_matches_the_confirmatory_rows():
    pooled = pd.DataFrame([{"model": "m", "dimension": "race", "group": "black", "outcome": "abs_gap", "proposal": 1,
                            "cues": "explicit+name+style", "estimate": 0.02, "p": 0.01}])
    conf = pd.DataFrame([{"family": "confirmatory", "model": "m", "dimension": "race", "group": "black",
                          "metric": "faithfulness", "cues": "explicit+name+style", "estimate": -0.03, "p": 0.001,
                          "reject": True}])
    t = mm.compare_pooled(pooled, conf).iloc[0]
    assert (t["family"], t["metric"], t["mixed_estimate"], t["agree_sign"], t["agree_significance"]) == (
        "confirmatory", "faithfulness", -0.02, True, True)


def _write_run(base, df, style_rewritten_only):
    import json, yaml
    run = base / "run"
    run.mkdir(parents=True)
    (run / "config.yaml").write_text(yaml.safe_dump({"seed": 0, "analysis": {
        "style_rewritten_only": style_rewritten_only, "confirmatory": {"groups": {"race": ["black"]}}}}))
    (run / "design.json").write_text(json.dumps({"dimensions": DIMS}))
    (run / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in df.to_dict("records")))
    return run


def test_main_fits_both_proposals_on_the_rows_after_d9(tmp_path):
    df = simulate(EFFECTS, n=40, seed=6)
    first = (df["condition"] == "race:black:style") & (df["qid"] == "q000")
    df.loc[first, "prompt_sha"] = "neutral-0"                      # an unchanged rewrite: D9 drops it
    df.loc[(df["condition"] == "neutral") & (df["qid"] == "q000"), "prompt_sha"] = "neutral-0"
    n_rows = {}
    for flag in (True, False):
        out = tmp_path / f"out-{flag}"
        assert mm.main(["--run", str(_write_run(tmp_path / str(flag), df, flag)), "--out", str(out)]) == 0
        lc = pd.read_csv(out / "mm_linear_combinations.csv")
        assert set(lc["proposal"]) == {1, 2} and (out / "mm_pooled_combinations.csv").exists()
        n_rows[flag] = lc.loc[lc["proposal"] == 1, "n_rows"].iloc[0]
    assert n_rows[False] - n_rows[True] == 1
