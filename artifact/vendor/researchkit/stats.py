"""Statistics reviewers expect when you claim one condition beats another.

Everything here is plain NumPy/SciPy so results don't depend on a stats stack.
"""

import math

import numpy as np
from scipy import stats as _st


def bootstrap_ci(values, stat=np.mean, n_boot: int = 10_000, alpha: float = 0.05,
                 seed: int = 0, clusters=None) -> "tuple[float, float, float]":
    """Point estimate and percentile CI. Pass ``clusters`` (one id per value) to
    resample whole clusters -- e.g. all items from one query or one user -- which
    is what you need when observations within a cluster are correlated."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    point = float(stat(v))
    if clusters is None:
        idx = rng.integers(0, len(v), size=(n_boot, len(v)))
        boots = np.array([stat(v[i]) for i in idx])
    else:
        c = np.asarray(clusters)
        groups = [np.flatnonzero(c == g) for g in np.unique(c)]
        boots = np.empty(n_boot)
        for b in range(n_boot):
            pick = rng.integers(0, len(groups), size=len(groups))
            boots[b] = stat(v[np.concatenate([groups[k] for k in pick])])
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return point, float(lo), float(hi)


def paired_permutation_test(a, b, n_perm: int = 10_000, seed: int = 0) -> float:
    """Two-sided p-value for mean(a - b) == 0 by random sign flips of the paired differences."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    observed = abs(d.mean())
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
    null = np.abs((signs * d).mean(axis=1))
    return float((np.sum(null >= observed - 1e-12) + 1) / (n_perm + 1))


def bh_fdr(pvalues, q: float = 0.05) -> "tuple[np.ndarray, np.ndarray]":
    """Benjamini-Hochberg. Returns (reject mask, adjusted p-values) in input order."""
    p = np.asarray(pvalues, dtype=float)
    m = len(p)
    order = np.argsort(p)
    ranked = p[order] * m / np.arange(1, m + 1)
    adj_sorted = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1.0)
    adjusted = np.empty(m)
    adjusted[order] = adj_sorted
    return adjusted <= q, adjusted


def tost_paired(a, b, low: float, high: float) -> float:
    """Two one-sided t-tests for equivalence of paired means within [low, high].
    Returns the TOST p-value (max of the two one-sided p-values); small = equivalent."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    n = len(d)
    se = d.std(ddof=1) / math.sqrt(n)
    if se == 0:
        return 0.0 if low < d.mean() < high else 1.0
    p_low = 1 - _st.t.cdf((d.mean() - low) / se, df=n - 1)
    p_high = _st.t.cdf((d.mean() - high) / se, df=n - 1)
    return float(max(p_low, p_high))


def cohen_kappa(y1, y2) -> float:
    y1, y2 = np.asarray(y1), np.asarray(y2)
    labels = np.unique(np.concatenate([y1, y2]))
    po = float(np.mean(y1 == y2))
    pe = sum(float(np.mean(y1 == k)) * float(np.mean(y2 == k)) for k in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def krippendorff_alpha_nominal(ratings) -> float:
    """``ratings``: items x coders array with ``None``/NaN for missing codes."""
    units = []
    for row in ratings:
        vals = [v for v in row if v is not None and not (isinstance(v, float) and math.isnan(v))]
        if len(vals) >= 2:
            units.append(vals)
    if not units:
        return float("nan")
    cats = sorted({v for u in units for v in u}, key=str)
    index = {c: i for i, c in enumerate(cats)}
    o = np.zeros((len(cats), len(cats)))
    for u in units:
        m = len(u)
        for i, a in enumerate(u):
            for j, b in enumerate(u):
                if i != j:
                    o[index[a], index[b]] += 1.0 / (m - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    d_o = o.sum() - np.trace(o)
    d_e = (n * n - (n_c ** 2).sum()) / (n - 1)
    return 1.0 if d_e == 0 else float(1 - d_o / d_e)


def kendall_tau(x, y) -> float:
    return float(_st.kendalltau(x, y).statistic)


def expected_calibration_error(confidences, correct, n_bins: int = 10) -> float:
    """Equal-width ECE over [0, 1]."""
    conf = np.asarray(confidences, dtype=float)
    acc = np.asarray(correct, dtype=float)
    bins = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    ece = 0.0
    for b in range(n_bins):
        mask = bins == b
        if mask.any():
            ece += mask.mean() * abs(acc[mask].mean() - conf[mask].mean())
    return float(ece)


def brier_score(probabilities, outcomes) -> float:
    p = np.asarray(probabilities, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    return float(np.mean((p - y) ** 2))


def auroc(scores, labels) -> float:
    """Area under ROC via the Mann-Whitney U statistic (ties count half)."""
    s = np.asarray(scores, dtype=float)
    y = np.asarray(labels).astype(bool)
    pos, neg = s[y], s[~y]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    ranks = _st.rankdata(np.concatenate([pos, neg]))
    u = ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2
    return float(u / (len(pos) * len(neg)))
