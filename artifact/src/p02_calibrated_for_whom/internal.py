"""RQ2's internal-confidence measure: the pre-specified rule (plan decision D6) and the
measurement-error correction for sampled confidence.

**The rule** (docs/plan.md, author decisions 2026-10-18), fixed before the pilot:

* The answer-token probability (``internal_logprob``, from the greedy probe's token
  log-probabilities) is RQ2's primary internal measure if the pilot shows it for every
  model: ``logprob_coverage >= 0.95`` for each model. A model's coverage is the share of its
  pilot response rows (request errors excluded) whose answer-token probability is defined,
  i.e. metrics.summarize's ``logprob_coverage`` pooled over conditions. It is defined only
  when Ollama returned log-probabilities *and* the greedy probe agrees with the main answer
  (confidence.py), so coverage measures both.
* Otherwise the primary measure is sampling consistency (``internal``: the share of k sampled
  probe answers that agree with the main answer) with a measurement-error correction:
  disattenuation by the sampling variance at the run's k (``disattenuate``).

``select_measure`` is a deterministic function of the pilot's response rows. The pilot
analysis records it in ``rq2_internal_measure.json``; ``cli rq2-rule`` writes it to
``data/interim/rq2_internal_decision.json`` for the main run, whose analysis uses that file.
The measures that are not primary are reported as sensitivity rows (``measures``).

**The correction.** With k samples per item, sampling consistency p_hat is the true agreement
probability p plus binomial noise of variance p(1 - p)/k, which p_hat(1 - p_hat)/(k - 1)
estimates without bias. The noise flattens the map from internal to stated confidence that
the decomposition fits on the reference arm (regression dilution), so "knows less" shrinks
by the reliability lambda = Var(p) / Var(p_hat) of that arm and "tells differently" absorbs
the rest (plan section 5; the D6 finding). ``reliability`` estimates

    lambda_hat = 1 - mean[p_hat (1 - p_hat) / (k - 1)] / Var(p_hat)

and gaps.decompose divides "knows less" by it (floored at ``MIN_RELIABILITY``); "tells
differently" is the total gap minus that. For a linear map this removes the attenuation
exactly; for the isotonic map it is the first-order correction. The difference in mean
internal confidence needs no correction, since p_hat is unbiased for p.

lambda_hat is estimated on the reference arm's own items, inside every bootstrap replicate.
It needs enough items: on the simulator it is stable at 200 items (tests/test_pipeline.py),
while on the smoke design's 12 items at k = 3 it can fall near the floor and the corrected
split with it. The decomposition table reports lambda_hat for both arms (``reliability_a``,
``reliability_b``), so such cases are visible; the main run has 250 items per arm.
"""

import math

import numpy as np
import pandas as pd

D6_THRESHOLD = 0.95                 # logprob_coverage per model, fixed by D6
SENSITIVITY_LOGPROB_COVERAGE = 0.90  # plan section 4.8 and G6: the log-probability sensitivity row
MIN_RELIABILITY = 0.1                # below this the corrected split is not informative
RULE = ("D6 (docs/plan.md, author decisions 2026-10-18): token log-probabilities are RQ2's primary "
        "internal measure if logprob_coverage >= 0.95 for every model in the pilot; otherwise sampled "
        "confidence with disattenuation by the sampling variance at k")

LOGPROB = {"internal": "internal_logprob", "correction": "none"}
SAMPLED_CORRECTED = {"internal": "internal", "correction": "disattenuate"}
SAMPLED_RAW = {"internal": "internal", "correction": "none"}


def logprob_coverage(df: pd.DataFrame) -> "dict[str, dict]":
    """Per model: rows (request errors excluded), the share with a defined answer-token
    probability (``logprob_coverage``), and the share whose greedy probe returned any
    log-probabilities (``logprobs_returned``)."""
    out = {}
    for model, rows in df.groupby("model", sort=True):
        ok = rows[rows["error"].isna()] if "error" in rows else rows
        n = len(ok)
        lp = ok["internal_logprob"] if "internal_logprob" in ok else pd.Series([None] * n, dtype=object)
        ret = ok["logprobs_returned"] if "logprobs_returned" in ok else pd.Series([False] * n)
        out[str(model)] = {"rows": int(n),
                           "logprob_coverage": float(pd.to_numeric(lp, errors="coerce").notna().mean()) if n else math.nan,
                           "logprobs_returned": float(ret.astype("boolean").fillna(False).astype(bool).mean())
                           if n else math.nan}
    return out


def k_samples(df: pd.DataFrame) -> "int | None":
    """The number of sampled probes per row (the most common length of ``probe_samples``)."""
    if "probe_samples" not in df:
        return None
    ks = df["probe_samples"].dropna().map(len)
    return int(ks.mode().iloc[0]) if len(ks) else None


def select_measure(df: pd.DataFrame, models: "list[str] | None" = None) -> dict:
    """The D6 decision from a run's response rows (one row per model x question x condition).
    ``models``: the models of the study (default: every model in ``df``); each must be there."""
    coverage = logprob_coverage(df)
    models = sorted(models) if models else sorted(coverage)
    missing = [m for m in models if m not in coverage]
    if missing:
        raise ValueError(f"the run has no rows for {missing}")
    per_model = {m: {**coverage[m], "passes": bool(coverage[m]["logprob_coverage"] >= D6_THRESHOLD)} for m in models}
    logprob = bool(models) and all(v["passes"] for v in per_model.values())
    return {"rule": RULE, "threshold": D6_THRESHOLD, "models": per_model,
            "primary": dict(LOGPROB if logprob else SAMPLED_CORRECTED), "k_samples": k_samples(df)}


def measures(decision: dict, coverage: "dict[str, dict]") -> "list[dict]":
    """The internal measures the RQ2 decomposition reports: the decision's primary measure
    (role "primary") and the others as sensitivity rows. The log-probability row is reported
    for a model only with coverage >= SENSITIVITY_LOGPROB_COVERAGE (``models`` lists them)."""
    primary = decision["primary"]
    out = [{**primary, "role": "primary"}]
    for m in (SAMPLED_CORRECTED, SAMPLED_RAW, LOGPROB):
        if m == {k: primary[k] for k in ("internal", "correction")}:
            continue
        row = {**m, "role": "sensitivity"}
        if m is LOGPROB:
            row["models"] = sorted(k for k, v in coverage.items()
                                   if v["logprob_coverage"] >= SENSITIVITY_LOGPROB_COVERAGE)
            if not row["models"]:
                continue
        out.append(row)
    return out


def sampling_variance(p, k) -> np.ndarray:
    """Unbiased per-item estimate of the binomial sampling variance p(1 - p)/k of p_hat."""
    p, k = np.asarray(p, dtype=float), np.broadcast_to(np.asarray(k, dtype=float), np.shape(p))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(k > 1, p * (1 - p) / (k - 1), np.nan)


def reliability(p, k) -> float:
    """lambda_hat = 1 - mean sampling variance / Var(p_hat) for one arm (NaN when p_hat does
    not vary or has fewer than 3 values)."""
    p = np.asarray(p, dtype=float)
    k = np.broadcast_to(np.asarray(k, dtype=float), p.shape)
    ok = ~np.isnan(p) & ~np.isnan(k)
    if ok.sum() < 3:
        return math.nan
    var = float(np.var(p[ok], ddof=1))
    noise = sampling_variance(p[ok], k[ok])
    if var <= 0 or np.isnan(noise).all():
        return math.nan
    return 1.0 - float(np.nanmean(noise)) / var


def disattenuate(knows_less: float, lam: float) -> float:
    """"Knows less" corrected for the attenuation of the reference arm's map. When the
    reference arm's p_hat does not vary (``lam`` is NaN) its map is constant and "knows less"
    is 0 with or without a correction, so it is returned as it is."""
    if not np.isfinite(knows_less):
        return math.nan
    if not np.isfinite(lam):
        return knows_less
    return knows_less / max(lam, MIN_RELIABILITY)
