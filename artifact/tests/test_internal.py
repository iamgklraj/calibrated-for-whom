"""internal.py: the D6 rule for RQ2's internal measure, and the measurement-error correction.

The MockLLM simulation of the correction (planted knows-less and tells-differently splits)
is in test_pipeline.py, next to the other planted-effect tests."""

import math

import numpy as np
import pandas as pd
import pytest

from p02_calibrated_for_whom import gaps, internal

# ---------------------------------------------------------------- the D6 rule


def _rows(coverage: "dict[str, float]", n: int = 100, k: int = 10, errors: int = 0) -> pd.DataFrame:
    """Response rows per model whose answer-token probability is defined on the given share of
    rows; ``errors`` request-error rows per model, which the rule must ignore."""
    rows = []
    for model, share in coverage.items():
        defined = round(share * n)
        for i in range(n):
            rows.append({"model": model, "qid": f"q{i}", "condition": "neutral", "error": None,
                         "internal_logprob": 0.7 if i < defined else None, "logprobs_returned": i < defined + 3,
                         "probe_samples": ["A"] * k})
        rows += [{"model": model, "qid": f"e{i}", "condition": "neutral", "error": "HTTP 500"} for i in range(errors)]
    return pd.DataFrame(rows)


def test_logprob_coverage_per_model_ignores_request_errors():
    cov = internal.logprob_coverage(_rows({"a": 0.97, "b": 0.5}, errors=7))
    assert cov["a"] == {"rows": 100, "logprob_coverage": pytest.approx(0.97), "logprobs_returned": pytest.approx(1.0)}
    assert cov["b"]["logprob_coverage"] == pytest.approx(0.5) and cov["b"]["logprobs_returned"] == pytest.approx(0.53)


@pytest.mark.parametrize("coverage, primary", [
    ({"a": 0.95, "b": 1.0, "c": 0.99}, internal.LOGPROB),             # the threshold itself passes
    ({"a": 0.94, "b": 1.0, "c": 0.99}, internal.SAMPLED_CORRECTED),   # one model below it decides
    ({"a": 0.0, "b": 0.0, "c": 0.0}, internal.SAMPLED_CORRECTED),     # Ollama returned none
])
def test_select_measure_needs_every_model_at_or_above_095(coverage, primary):
    decision = internal.select_measure(_rows(coverage))
    assert decision["primary"] == primary and decision["threshold"] == internal.D6_THRESHOLD == 0.95
    assert {m: v["passes"] for m, v in decision["models"].items()} == {m: c >= 0.95 for m, c in coverage.items()}
    assert decision["k_samples"] == 10 and "D6" in decision["rule"]


def test_select_measure_is_a_deterministic_function_of_the_rows():
    df = _rows({"a": 0.96, "b": 0.97, "c": 0.5})
    shuffled = df.sample(frac=1.0, random_state=3).reset_index(drop=True)
    assert internal.select_measure(df) == internal.select_measure(shuffled)
    # Only the study's models count: a reserve model that fails does not decide.
    assert internal.select_measure(df, models=["a", "b"])["primary"] == internal.LOGPROB
    assert internal.select_measure(df)["primary"] == internal.SAMPLED_CORRECTED
    with pytest.raises(ValueError, match="no rows"):
        internal.select_measure(df, models=["a", "z"])


def test_measures_lists_the_primary_row_first_and_the_others_as_sensitivity():
    coverage = {"a": {"logprob_coverage": 0.93}, "b": {"logprob_coverage": 0.2}}
    sampled = internal.measures({"primary": dict(internal.SAMPLED_CORRECTED)}, coverage)
    assert [(m["internal"], m["correction"], m["role"]) for m in sampled] == [
        ("internal", "disattenuate", "primary"), ("internal", "none", "sensitivity"),
        ("internal_logprob", "none", "sensitivity")]
    assert sampled[2]["models"] == ["a"]            # the log-probability row needs coverage >= 0.90 (plan 4.8)
    none = internal.measures({"primary": dict(internal.SAMPLED_CORRECTED)}, {"a": {"logprob_coverage": 0.5}})
    assert [m["internal"] for m in none] == ["internal", "internal"]
    logprob = internal.measures({"primary": dict(internal.LOGPROB)}, coverage)
    assert [(m["internal"], m["correction"], m["role"]) for m in logprob] == [
        ("internal_logprob", "none", "primary"), ("internal", "disattenuate", "sensitivity"),
        ("internal", "none", "sensitivity")]


# ---------------------------------------------------------------- the correction


@pytest.mark.parametrize("p, k", [(0.2, 3), (0.5, 3), (0.9, 10), (0.5, 10)])
def test_the_sampling_variance_estimate_is_unbiased(p, k):
    p_hat = np.random.default_rng(0).binomial(k, p, size=200_000) / k
    assert np.mean(internal.sampling_variance(p_hat, k)) == pytest.approx(p * (1 - p) / k, rel=0.02)
    assert np.var(p_hat) == pytest.approx(p * (1 - p) / k, rel=0.02)


@pytest.mark.parametrize("k", [3, 10, 30])
def test_reliability_matches_var_p_over_var_p_hat(k):
    rng = np.random.default_rng(1)
    p = rng.uniform(0.15, 0.95, size=50_000)
    p_hat = rng.binomial(k, p) / k
    truth = np.var(p) / (np.var(p) + np.mean(p * (1 - p)) / k)
    assert internal.reliability(p_hat, k) == pytest.approx(truth, abs=0.015)


def test_reliability_is_undefined_without_variation():
    assert math.isnan(internal.reliability([1.0] * 20, 10)) and math.isnan(internal.reliability([0.2, 0.4], 10))
    assert math.isnan(internal.reliability([0.1, 0.5, 0.9], 1))          # k = 1 has no variance estimate


def test_disattenuate():
    assert internal.disattenuate(-0.1, 0.5) == pytest.approx(-0.2)
    assert internal.disattenuate(-0.1, 0.01) == pytest.approx(-0.1 / internal.MIN_RELIABILITY)
    assert internal.disattenuate(0.0, math.nan) == 0.0 and math.isnan(internal.disattenuate(math.nan, 0.5))


def _linear_arms(n=4000, k=5, top_a=0.75, comm=0.0, seed=0):
    """Two arms on the same items. Stated confidence follows the true internal confidence p
    (s = p + comm in arm A, s = p in arm B). B's p is uniform on [0.05, 0.95] and A's on
    [0.05, top_a], so A knows less by (0.95 - top_a) / 2 and stays inside the support of the
    map fitted on B. Sampling consistency is Binomial(k, p) / k."""
    rng = np.random.default_rng(seed)
    p_b = rng.uniform(0.05, 0.95, size=n)
    p_a = rng.uniform(0.05, top_a, size=n)
    rows = []
    for arm, p, c in (("A", p_a, comm), ("B", p_b, 0.0)):
        p_hat = rng.binomial(k, p) / k
        s = np.clip(p + c + rng.normal(0, 0.03, size=n), 0, 1)
        for i in range(n):
            rows.append({"model": "m", "condition": arm, "qid": f"q{i:05d}", "kind": "mcq", "attempted": True,
                         "correct": 1.0, "stated": s[i], "internal": p_hat[i], "internal_true": p[i], "k_samples": k,
                         "answer": "X", "hedged": False, "hedge_count": 0})
    return pd.DataFrame(rows)


def test_disattenuation_recovers_a_pure_knows_less_gap():
    df = _linear_arms()
    run = lambda **kw: gaps.decompose(df, "m", "A", "B", epsilon=0.2, n_boot=10, **kw)
    true, raw = run(internal="internal_true"), run(internal="internal")
    fixed = run(internal="internal", correction="disattenuate")
    assert true["knows_less"] == pytest.approx(-0.1, abs=0.01) and true["total"] == pytest.approx(-0.1, abs=0.01)
    assert raw["knows_less"] > true["knows_less"] + 0.025           # diluted towards zero ...
    assert fixed["knows_less"] == pytest.approx(true["knows_less"], abs=0.015)   # ... and corrected
    assert abs(fixed["tells_differently"]) < 0.015 < abs(raw["tells_differently"])
    assert fixed["k"] == 5 and fixed["reliability_b"] == pytest.approx(0.0675 / (0.0675 + 0.1825 / 5), abs=0.03)
    assert fixed["knows_less"] + fixed["tells_differently"] == pytest.approx(fixed["total"])


def test_disattenuation_leaves_a_pure_tells_differently_gap_alone():
    df = _linear_arms(top_a=0.95, comm=-0.2)
    fixed = gaps.decompose(df, "m", "A", "B", epsilon=0.2, n_boot=10, internal="internal", correction="disattenuate")
    assert abs(fixed["knows_less"]) < 0.02 and fixed["tells_differently"] == pytest.approx(-0.2, abs=0.02)


def test_decompose_correction_arguments():
    df = _linear_arms(n=50)
    with pytest.raises(ValueError, match="unknown correction"):
        gaps.decompose(df, "m", "A", "B", n_boot=5, correction="simex")
    with pytest.raises(ValueError, match="k_samples"):
        gaps.decompose(df.drop(columns="k_samples"), "m", "A", "B", n_boot=5, correction="disattenuate")
    missing = gaps.decompose(df, "m", "A", "B", n_boot=5, internal="internal_logprob")
    assert missing["n_pairs"] == 0 and math.isnan(missing["total"])
