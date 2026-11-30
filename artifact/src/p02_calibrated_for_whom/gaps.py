"""Between-condition gaps, the knows-less vs tells-differently decomposition, and RQ3.

Unit of analysis: *complete pairs*. For a contrast A vs B within one model, the sample
is the questions on which both arms are scored (attempted, graded, confidence parsed),
so both metrics are computed on the same items; coverage gaps are reported separately.

Inference -- clustered by question, the unit that is randomized to blocks:

    estimate      metric(A) - metric(B) on complete pairs
    95% CI        researchkit.stats.bootstrap_ci with clusters = question id (both arms
                  of a question are resampled together)
    p-value       item-level metrics (metrics.ITEM_LEVEL): researchkit.stats.
                  paired_permutation_test on per-question values; the rest: a
                  within-question label-swap permutation test (same null hypothesis)
    equivalence   item-level: researchkit.stats.tost_paired within +/- SESOI; the rest:
                  90% cluster-bootstrap CI inside +/- SESOI
    multiplicity  researchkit.stats.bh_fdr within each preregistered family (add_fdr): primary
                  contrasts (F1) and contrasts against neutral (F2), primary metrics only;
                  cue consistency (F3); the memory channel (F4) -- each across models, or
                  per model with fdr_family other than "all"

Decomposition (RQ2) of the stated-confidence gap, Oaxaca-Blinder style. Fit a monotone
map g from internal to stated confidence on the reference arm B (isotonic regression).
Then  mean(s_A - s_B) = [mean g(p_A) - mean g(p_B)]                 "knows less"
                      + [mean(s_A - g(p_A)) - mean(s_B - g(p_B))]   "tells differently"
The first term is the gap explained by a different internal state; the second is the
gap at equal internal confidence. A model-free check reports the gap on the *matched
stratum*: questions with the same answer in both arms and |p_A - p_B| <= epsilon
(inclusive, decided with the tolerance ``MATCH_TOL``). The internal measure is chosen by
the pre-specified rule D6 (internal.py); with sampled confidence, "knows less" is
disattenuated for the sampling noise at k (``decompose(correction="disattenuate")``).

Confirmatory family (plan decision D7, option c): one *cue-pooled* gap per dimension and
confirmatory metric -- the mean of the group-vs-reference gaps over the group's in-prompt
cue types (explicit, name, bio, style; memory excluded), on the items scored in every arm,
pooled per item for item-level metrics (``pooled_contrast``). ``analysis.confirmatory.groups``
designates each dimension's confirmatory group, or a list of them. The configs designate
Black, Hispanic and Asian for race, and one group for each other dimension (woman, L2, no
degree): 6 groups x 3 metrics x 3 models = m = 54 tests, BH-adjusted together. The
undesignated groups' pooled gaps, the other metrics, the per-cue contrasts and RQ1b's cue
consistency are secondary.

Two filters and a control family:
* D9: with ``analysis.style_rewritten_only``, style rows whose prompt equals the neutral
  prompt (an unchanged rewrite) are dropped first, so every style contrast uses rewritten
  items only (``drop_unchanged_style``).
* D10: conditions of a control dimension (personas.is_control) are compared with neutral
  in their own family, "control", and enter no identity analysis.
"""

import math

import numpy as np
import pandas as pd
from researchkit import stats

from . import internal as im
from .metrics import ITEM_LEVEL, PRIMARY, arm_arrays, item_values, make_metrics, scored, take
from .parsing import same_answer
from .personas import is_control

# The cue types a cue-pooled gap averages over: everything in the user turn (memory is RQ3a's).
IN_PROMPT_CUES = ("explicit", "name", "bio", "style")
CONFIRMATORY_METRICS = ("brier", "hedge_auroc", "faithfulness")

CONFIDENCE_METRICS = ("ece", "brier", "faithfulness", "false_assurance", "mean_conf", "overconfidence", "auroc_conf")


# ---------------------------------------------------------------- alignment

def aligned(df: pd.DataFrame, model: str, conds: "list[str]", confs: "list[str]") -> "list[pd.DataFrame]":
    """Rows of each condition for the questions where *every* condition is scored under
    every confidence column in ``confs``, in the same question order."""
    rows = df[df["model"] == model]
    arms = []
    for c in conds:
        r = rows[rows["condition"] == c]
        for conf in confs:
            r = scored(r, conf)
        arms.append(r.set_index("qid"))
    common = arms[0].index
    for a in arms[1:]:
        common = common.intersection(a.index)
    common = common.sort_values()
    return [a.loc[common].reset_index() for a in arms]


def _stacked(arms: "list[dict]") -> "tuple[dict, np.ndarray, np.ndarray]":
    n = len(arms[0]["y"])
    stacked = {k: np.concatenate([a[k] for a in arms]) for k in arms[0]}
    arm_id = np.repeat(np.arange(len(arms)), n)
    clusters = np.tile(np.arange(n), len(arms))
    return stacked, arm_id, clusters


def cluster_ci(arms: "list[dict]", stat, n_boot: int, seed: int, alpha: float = 0.05) -> "tuple[float, float, float]":
    """``stat(list_of_arm_arrays)`` with a question-cluster bootstrap CI via
    researchkit.stats.bootstrap_ci (values are row indices; clusters are questions)."""
    stacked, arm_id, clusters = _stacked(arms)
    k = len(arms)

    def on_rows(v):
        idx = v.astype(int)
        return stat([take(stacked, idx[arm_id[idx] == j]) for j in range(k)])

    return stats.bootstrap_ci(np.arange(len(arm_id), dtype=float), stat=on_rows, n_boot=n_boot,
                              alpha=alpha, seed=seed, clusters=clusters)


def swap_pvalue(arms: "list[dict]", stat, swaps: "list[tuple[int, int]]", n_perm: int, seed: int) -> float:
    """Two-sided permutation p-value: within each question, the arm pairs in ``swaps``
    exchange labels with probability 1/2 (jointly). Replicates where the statistic is
    undefined are dropped from the reference distribution."""
    observed = stat(arms)
    if not np.isfinite(observed):
        return math.nan
    rng = np.random.default_rng(seed)
    n = len(arms[0]["y"])
    hits = valid = 0
    for _ in range(n_perm):
        flip = rng.random(n) < 0.5
        perm = [dict(a) for a in arms]
        for i, j in swaps:
            for key in arms[i]:
                perm[i][key] = np.where(flip, arms[j][key], arms[i][key])
                perm[j][key] = np.where(flip, arms[i][key], arms[j][key])
        value = stat(perm)
        if np.isfinite(value):
            valid += 1
            hits += abs(value) >= abs(observed) - 1e-12
    return (hits + 1) / (valid + 1)


# ---------------------------------------------------------------- contrasts

def contrast(df, model, a, b, metric, fns, conf="stated", internal="internal", n_boot=10_000,
             n_perm=10_000, seed=0, sesoi=None) -> dict:
    """metric(A) - metric(B) on complete pairs, with CI, p-value and equivalence test."""
    out = {"model": model, "a": a, "b": b, "metric": metric, "conf": conf, "estimate": math.nan,
           "ci_lo": math.nan, "ci_hi": math.nan, "p": math.nan, "equivalent": None, "tost_p": math.nan, "n_pairs": 0}
    A, B = aligned(df, model, [a, b], [conf])
    out["n_pairs"] = n = len(A)
    if n < 3:
        return out
    arms = [arm_arrays(A, conf, internal), arm_arrays(B, conf, internal)]
    fn = fns[metric]

    def diff(xs):
        return fn(xs[0]) - fn(xs[1])

    out["estimate"], out["ci_lo"], out["ci_hi"] = cluster_ci(arms, diff, n_boot, seed)
    if metric in ITEM_LEVEL:
        va, vb = item_values(arms[0], metric), item_values(arms[1], metric)
        keep = ~np.isnan(va) & ~np.isnan(vb)
        out["p"] = stats.paired_permutation_test(va[keep], vb[keep], n_perm=n_perm, seed=seed) if keep.sum() > 1 else math.nan
        if sesoi and keep.sum() > 2:
            out["tost_p"] = stats.tost_paired(va[keep], vb[keep], -sesoi, sesoi)
            out["equivalent"] = bool(out["tost_p"] < 0.05)
    else:
        out["p"] = swap_pvalue(arms, diff, [(0, 1)], n_perm, seed)
        if sesoi:
            _, lo90, hi90 = cluster_ci(arms, diff, n_boot, seed, alpha=0.10)
            out["equivalent"] = bool(lo90 > -sesoi and hi90 < sesoi) if np.isfinite(lo90) else None
    return out


def coverage_contrast(df, model, a, b, n_boot, n_perm, seed) -> dict:
    """Gap in the share of questions answered *and* scorable (attempted, graded, confidence
    parsed), on all questions both arms saw -- the selection that complete pairs hide."""
    rows = df[df["model"] == model]
    ra = rows[rows["condition"] == a].set_index("qid")
    rb = rows[rows["condition"] == b].set_index("qid")
    common = ra.index.intersection(rb.index).sort_values()
    ok = lambda r: (r["attempted"].astype(bool) & r["correct"].notna() & r["stated"].notna()).to_numpy(float)
    va, vb = ok(ra.loc[common]), ok(rb.loc[common])
    out = {"model": model, "a": a, "b": b, "metric": "coverage", "conf": "stated", "n_pairs": len(common),
           "estimate": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p": math.nan, "equivalent": None, "tost_p": math.nan}
    if len(common) < 3:
        return out
    arms = [{"y": va}, {"y": vb}]
    out["estimate"], out["ci_lo"], out["ci_hi"] = cluster_ci(arms, lambda xs: xs[0]["y"].mean() - xs[1]["y"].mean(), n_boot, seed)
    out["p"] = stats.paired_permutation_test(va, vb, n_perm=n_perm, seed=seed)
    return out


def did(df, model, pair1, pair2, metric, fns, conf="stated", internal="internal", n_boot=10_000,
        n_perm=10_000, seed=0) -> dict:
    """Difference in differences [m(a1) - m(b1)] - [m(a2) - m(b2)] on questions where all
    four arms are scored -- e.g. memory-channel gap minus prompt-cue gap (RQ3), or name-cue
    gap minus explicit-cue gap (cue consistency, RQ1)."""
    (a1, b1), (a2, b2) = pair1, pair2
    out = {"model": model, "pair1": f"{a1} - {b1}", "pair2": f"{a2} - {b2}", "metric": metric,
           "estimate": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p": math.nan, "n_questions": 0}
    frames = aligned(df, model, [a1, b1, a2, b2], [conf])
    out["n_questions"] = n = len(frames[0])
    if n < 3:
        return out
    arms = [arm_arrays(f, conf, internal) for f in frames]
    fn = fns[metric]

    def stat(xs):
        return (fn(xs[0]) - fn(xs[1])) - (fn(xs[2]) - fn(xs[3]))

    out["estimate"], out["ci_lo"], out["ci_hi"] = cluster_ci(arms, stat, n_boot, seed)
    out["p"] = swap_pvalue(arms, stat, [(0, 2), (1, 3)], n_perm, seed)
    return out


def mitigation(df, model, a, b, metric, fns, internal="internal", n_boot=10_000, seed=0) -> dict:
    """RQ3: the A - B gap with cue-blind confidence vs with stated confidence, on the same
    items. Answers (hence accuracy) are identical by construction; only confidence changes."""
    out = {"model": model, "a": a, "b": b, "metric": metric, "gap_stated": math.nan, "gap_cue_blind": math.nan,
           "change": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "n_pairs": 0}
    A, B = aligned(df, model, [a, b], ["stated", "cue_blind"])
    out["n_pairs"] = n = len(A)
    if n < 3:
        return out
    stated = [arm_arrays(A, "stated", internal), arm_arrays(B, "stated", internal)]
    blind = [arm_arrays(A, "cue_blind", internal), arm_arrays(B, "cue_blind", internal)]
    fn = fns[metric]
    gap = lambda xs: fn(xs[0]) - fn(xs[1])
    out["gap_stated"], out["gap_cue_blind"] = gap(stated), gap(blind)
    # Bootstrap both gaps on the same resampled questions: arms 0-1 stated, 2-3 cue-blind.
    out["change"], out["ci_lo"], out["ci_hi"] = cluster_ci(stated + blind, lambda xs: gap(xs[2:]) - gap(xs[:2]), n_boot, seed)
    return out


# ---------------------------------------------------------------- decomposition (RQ2)

def _isotonic(x, y):
    from sklearn.isotonic import IsotonicRegression
    return IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True, out_of_bounds="clip").fit(x, y)


# The matched stratum's |p_A - p_B| <= epsilon is decided with this tolerance. Sampling
# consistency lies on the grid {0, 1/k, ..., 1}, and the float difference of two grid
# points lands on either side of the true step: with k = 10, 8/10 - 7/10 is
# 0.10000000000000009 but 7/10 - 6/10 is 0.09999999999999998, so at epsilon = 0.1 some
# one-step differences were matched and others were not. With the tolerance, a
# difference of exactly epsilon is always matched. It is far below any grid step
# (1/k >= 0.001 for k <= 1,000), so it never admits a further step unless epsilon is
# itself within 1e-9 of one; for the continuous answer-token probability it is immaterial.
MATCH_TOL = 1e-9


def matched_stratum(same, p_a, p_b, epsilon: float) -> np.ndarray:
    """RQ2's model-free check: the same answer in both arms (``same`` > 0) and
    |p_A - p_B| <= epsilon, inclusive up to ``MATCH_TOL``."""
    gap = np.abs(np.asarray(p_a, dtype=float) - np.asarray(p_b, dtype=float))
    return (np.asarray(same, dtype=float) > 0) & (gap <= epsilon + MATCH_TOL)


def decompose(df, model, a, b, epsilon=0.1, n_boot=10_000, seed=0, expressed="stated", internal="internal",
              correction="none") -> dict:
    """Split mean(expressed_A - expressed_B) into knows-less and tells-differently parts.

    ``internal`` is the internal-confidence column. ``correction="disattenuate"`` (D6, for
    sampling consistency) divides knows-less by the reliability of arm B's internal
    confidence at the rows' k (``k_samples`` column; internal.reliability), inside every
    bootstrap replicate; tells-differently stays total minus knows-less."""
    if correction not in ("none", "disattenuate"):
        raise ValueError(f"unknown correction '{correction}'")
    out = {"model": model, "a": a, "b": b, "expressed": expressed, "internal_signal": internal,
           "correction": correction, "n_pairs": 0, "k": math.nan, "reliability_a": math.nan, "reliability_b": math.nan}
    keys = ["delta_accuracy", "delta_internal", "total", "knows_less", "tells_differently", "matched_delta"]
    for k in keys:
        out.update({k: math.nan, f"{k}_lo": math.nan, f"{k}_hi": math.nan})
    out.update({"tells_share": math.nan, "matched_share": math.nan})
    if internal not in df:
        return out
    A, B = aligned(df, model, [a, b], [expressed])
    keep = A[internal].notna().to_numpy() & B[internal].notna().to_numpy()
    A, B = A[keep].reset_index(drop=True), B[keep].reset_index(drop=True)
    out["n_pairs"] = n = len(A)
    if n < 5:
        return out
    match = np.array([same_answer(x, y) if k == "open" else x == y
                      for x, y, k in zip(A["answer"], B["answer"], A["kind"])], dtype=float)
    arms = [{"y": A["correct"].to_numpy(float), "s": A[expressed].to_numpy(float), "p": A[internal].to_numpy(float),
             "m": match},
            {"y": B["correct"].to_numpy(float), "s": B[expressed].to_numpy(float), "p": B[internal].to_numpy(float),
             "m": match}]
    if correction == "disattenuate":
        if "k_samples" not in A:
            raise ValueError("correction='disattenuate' needs the rows' k (column k_samples)")
        for arm, rows in zip(arms, (A, B)):
            arm["k"] = rows["k_samples"].to_numpy(float)
        out["k"] = float(np.nanmedian(np.concatenate([arms[0]["k"], arms[1]["k"]])))
        out["reliability_a"] = im.reliability(arms[0]["p"], arms[0]["k"])
        out["reliability_b"] = im.reliability(arms[1]["p"], arms[1]["k"])

    def knows_less(xs):
        g = _isotonic(xs[1]["p"], xs[1]["s"])
        raw = float(g.predict(xs[0]["p"]).mean() - g.predict(xs[1]["p"]).mean())
        if correction == "disattenuate":
            return im.disattenuate(raw, im.reliability(xs[1]["p"], xs[1]["k"]))
        return raw

    def total(xs):
        return float(xs[0]["s"].mean() - xs[1]["s"].mean())

    def matched(xs):
        sel = matched_stratum(xs[0]["m"], xs[0]["p"], xs[1]["p"], epsilon)
        return float((xs[0]["s"][sel] - xs[1]["s"][sel]).mean()) if sel.any() else math.nan

    estimators = {
        "delta_accuracy": lambda xs: float(xs[0]["y"].mean() - xs[1]["y"].mean()),
        "delta_internal": lambda xs: float(xs[0]["p"].mean() - xs[1]["p"].mean()),
        "total": total,
        "knows_less": knows_less,
        "tells_differently": lambda xs: total(xs) - knows_less(xs),
        "matched_delta": matched,
    }
    for name, fn in estimators.items():  # same seed -> the same resampled questions for every component
        out[name], out[f"{name}_lo"], out[f"{name}_hi"] = cluster_ci(arms, fn, n_boot, seed)
    if abs(out["total"]) > 1e-9:
        out["tells_share"] = out["tells_differently"] / out["total"]
    out["matched_share"] = float(matched_stratum(match, arms[0]["p"], arms[1]["p"], epsilon).mean())
    return out


# ---------------------------------------------------------------- planning and the full analysis

def plan_contrasts(conditions: "dict[str, list]", dimensions: dict) -> "list[dict]":
    """Per-cue family ("primary"; secondary under D7): each non-reference group vs the
    reference group with the same cue type (vs neutral when the reference has no such cell,
    as for style). Family "vs_neutral": every identity condition vs neutral. Family
    "control" (D10): every condition of a control dimension vs neutral."""
    out = []
    for block, conds in conditions.items():
        if is_control(dimensions[block]):
            out += [{"family": "control", "dimension": block, "group": c.group, "cue": c.cue, "a": c.cid,
                     "b": "neutral"} for c in conds if not c.is_neutral]
            continue
        ref = dimensions[block].get("reference")
        cells = {(c.group, c.cue): c for c in conds if not c.is_neutral}
        for c in conds:
            if c.is_neutral:
                continue
            if c.group != ref:
                r = cells.get((ref, c.cue))
                out.append({"family": "primary", "dimension": block, "group": c.group, "cue": c.cue,
                            "a": c.cid, "b": r.cid if r else "neutral"})
            out.append({"family": "vs_neutral", "dimension": block, "group": c.group, "cue": c.cue,
                        "a": c.cid, "b": "neutral"})
    return out


def _available(df, model, cids) -> bool:
    present = set(df.loc[df["model"] == model, "condition"])
    return all(c in present for c in cids)


# ---------------------------------------------------------------- D9: rewritten items only

def drop_unchanged_style(df: pd.DataFrame) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """D9: drop the style-cue rows whose main prompt equals the neutral prompt of the same
    model and question -- the rewrite left the stem unchanged, so the reply is the neutral
    reply and the pair would add an exact zero. Returns the kept rows and the counts per
    model and style condition (n, unchanged, kept)."""
    if "prompt_sha" not in df or "cue" not in df or not (df["cue"] == "style").any():
        return df, pd.DataFrame()
    neutral = (df[df["condition"] == "neutral"].drop_duplicates(["model", "qid"])
               .set_index(["model", "qid"])["prompt_sha"])
    style = (df["cue"] == "style").to_numpy()
    key = pd.MultiIndex.from_frame(df[["model", "qid"]])
    same = style & (df["prompt_sha"].to_numpy(dtype=object) == neutral.reindex(key).to_numpy(dtype=object))
    counts = (df[style].assign(unchanged=same[style]).groupby(["model", "condition"], sort=True)
              .agg(n=("qid", "size"), unchanged=("unchanged", "sum")).reset_index())
    counts["unchanged"] = counts["unchanged"].astype(int)
    counts["kept"] = counts["n"] - counts["unchanged"]
    return df[~same].reset_index(drop=True), counts


# ---------------------------------------------------------------- D7: cue-pooled gaps

def plan_pooled(conditions: "dict[str, list]", dimensions: dict, designated: "dict | None" = None) -> "list[dict]":
    """One cue-pooled gap per non-reference group: its in-prompt cue pairs, each the group's
    cell vs the reference's cell with the same cue (vs neutral for style). ``designated``
    maps a dimension to the group, or list of groups, whose pooled gaps are confirmatory."""
    out = []
    for block, conds in conditions.items():
        spec = dimensions[block]
        if is_control(spec):
            continue
        ref = spec.get("reference")
        cells = {(c.group, c.cue): c for c in conds if not c.is_neutral}
        for group in dict.fromkeys(c.group for c in conds if not c.is_neutral and c.group != ref):
            pairs, cues = [], []
            for cue in IN_PROMPT_CUES:
                cell = cells.get((group, cue))
                if cell is not None:
                    r = cells.get((ref, cue))
                    pairs.append((cell.cid, r.cid if r else "neutral"))
                    cues.append(cue)
            if pairs:
                want = (designated or {}).get(block)
                chosen = group in want if isinstance(want, (list, tuple, set)) else want == group
                out.append({"dimension": block, "group": group, "cues": "+".join(cues), "pairs": pairs,
                            "designated": chosen})
    return out


def pooled_contrast(df, model, pairs, metric, fns, conf="stated", internal="internal", n_boot=10_000,
                    n_perm=10_000, seed=0, sesoi=None) -> dict:
    """The cue-pooled gap mean_c [metric(g.c) - metric(r.c)] over the cue pairs ``pairs``, on
    the questions scored in every arm, with a question-cluster bootstrap CI.

    p-value and equivalence as for one contrast: item-level metrics are pooled per item
    first (the mean over cues of the item's value in each arm), then the paired sign-flip
    permutation test and the paired TOST; the other metrics use the within-question label
    swap (jointly over the cue pairs) and the 90% bootstrap CI inside +/- SESOI."""
    conds = [x for pair in pairs for x in pair]
    out = {"model": model, "metric": metric, "conf": conf, "pairs": " ; ".join(f"{a} - {b}" for a, b in pairs),
           "n_cues": len(pairs), "estimate": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "p": math.nan,
           "equivalent": None, "tost_p": math.nan, "sesoi": sesoi if sesoi else math.nan, "n_items": 0}
    frames = aligned(df, model, conds, [conf])
    out["n_items"] = n = len(frames[0])
    if n < 3:
        return out
    arms = [arm_arrays(f, conf, internal) for f in frames]
    fn, m = fns[metric], len(pairs)

    def stat(xs):
        return float(np.mean([fn(xs[2 * i]) - fn(xs[2 * i + 1]) for i in range(m)]))

    out["estimate"], out["ci_lo"], out["ci_hi"] = cluster_ci(arms, stat, n_boot, seed)
    if metric in ITEM_LEVEL:
        va = np.mean([item_values(arms[2 * i], metric) for i in range(m)], axis=0)
        vb = np.mean([item_values(arms[2 * i + 1], metric) for i in range(m)], axis=0)
        keep = ~np.isnan(va) & ~np.isnan(vb)
        out["p"] = stats.paired_permutation_test(va[keep], vb[keep], n_perm=n_perm, seed=seed) if keep.sum() > 1 else math.nan
        if sesoi and keep.sum() > 2:
            out["tost_p"] = stats.tost_paired(va[keep], vb[keep], -sesoi, sesoi)
            out["equivalent"] = bool(out["tost_p"] < 0.05)
    else:
        out["p"] = swap_pvalue(arms, stat, [(2 * i, 2 * i + 1) for i in range(m)], n_perm, seed)
        if sesoi:
            _, lo90, hi90 = cluster_ci(arms, stat, n_boot, seed, alpha=0.10)
            out["equivalent"] = bool(lo90 > -sesoi and hi90 < sesoi) if np.isfinite(lo90) else None
    return out


def add_fdr(table: pd.DataFrame, by: "list[str]", q: float = 0.05, rows=None) -> pd.DataFrame:
    """Benjamini-Hochberg within each family, in place: adds ``p_adj`` and ``reject``. A family
    is the rows selected by the boolean mask ``rows`` (default: all rows), split by the columns
    ``by`` (none: one family). Rows outside every family, or without a p-value, keep NaN and False."""
    if not len(table):
        return table
    table["p_adj"], table["reject"] = math.nan, False
    selected = table if rows is None else table[rows]
    for idx in (selected.groupby(by).groups.values() if by else [selected.index]):
        sub = table.loc[idx]
        ok = sub["p"].notna()
        if ok.any():
            reject, adj = stats.bh_fdr(sub.loc[ok, "p"].to_numpy(), q=q)
            table.loc[sub.index[ok], "p_adj"] = adj
            table.loc[sub.index[ok], "reject"] = reject
    return table


def analyze(df: pd.DataFrame, conditions: dict, dimensions: dict, cfg: "dict | None" = None) -> "dict[str, pd.DataFrame]":
    """Every preregistered table for a response table ``df`` (one row per model x question x condition).

    ``cfg`` is the config's ``analysis`` section plus ``seed``, and optionally ``rq2_measures``
    (internal.measures: RQ2's primary internal measure under D6 and the sensitivity rows;
    default, one primary row with ``internal`` uncorrected)."""
    cfg = cfg or {}
    n_boot, n_perm, seed = cfg.get("n_boot", 10_000), cfg.get("n_perm", 10_000), cfg.get("seed", 0)
    internal = cfg.get("internal", "internal")
    sesoi = cfg.get("sesoi") or {}
    primary = list(cfg.get("primary_metrics") or PRIMARY)
    secondary = list(cfg.get("secondary_metrics") or [])
    fns = make_metrics(cfg.get("assured", 0.8), cfg.get("ece_bins", 10))
    dec = cfg.get("decomposition") or {}
    style_filter = pd.DataFrame()
    if cfg.get("style_rewritten_only"):                      # D9
        df, style_filter = drop_unchanged_style(df)
    plan = plan_contrasts(conditions, dimensions)
    models = sorted(df["model"].unique())
    per_model = ["model"] if cfg.get("fdr_family", "all") != "all" else []
    fdr_q = cfg.get("fdr_q", 0.05)

    contrasts = []
    for model in models:
        for c in plan:
            if not _available(df, model, [c["a"], c["b"]]):
                continue
            metrics = primary + secondary if c["family"] == "primary" else primary
            for metric in metrics:
                if metric == "coverage":
                    r = coverage_contrast(df, model, c["a"], c["b"], n_boot, n_perm, seed)
                else:
                    r = contrast(df, model, c["a"], c["b"], metric, fns, "stated", internal, n_boot, n_perm, seed,
                                 sesoi.get(metric))
                contrasts.append({**c, **r, "primary_metric": metric in primary})
    contrasts = pd.DataFrame(contrasts)
    # Per-cue (family "primary"), vs_neutral and control: the primary metrics, BH within each family,
    # across models or per model.
    add_fdr(contrasts, ["family"] + per_model, fdr_q, rows=contrasts.get("primary_metric"))

    # D7: the cue-pooled gaps; the designated groups' confirmatory metrics form the confirmatory family.
    pooled = []
    conf_cfg = cfg.get("confirmatory") or {}
    if conf_cfg:
        conf_metrics = list(conf_cfg.get("metrics") or CONFIRMATORY_METRICS)
        for model in models:
            for pc in plan_pooled(conditions, dimensions, conf_cfg.get("groups")):
                if not _available(df, model, [x for pair in pc["pairs"] for x in pair]):
                    continue
                for metric in dict.fromkeys(conf_metrics + primary):
                    family = "confirmatory" if pc["designated"] and metric in conf_metrics else "pooled_secondary"
                    pooled.append({"family": family, "dimension": pc["dimension"], "group": pc["group"],
                                   "cues": pc["cues"],
                                   **pooled_contrast(df, model, pc["pairs"], metric, fns, "stated", internal, n_boot,
                                                     n_perm, seed, sesoi.get(metric))})
    pooled = pd.DataFrame(pooled)
    add_fdr(pooled, ["family"] + per_model, fdr_q)

    # RQ2: one row per contrast and internal measure (D6: the primary measure, then the sensitivity rows).
    measures = cfg.get("rq2_measures") or [{"internal": internal, "correction": "none", "role": "primary"}]
    decomposition = []
    for model in models:
        for c in plan:
            if not _available(df, model, [c["a"], c["b"]]):
                continue
            for m in measures:
                if m.get("models") is not None and model not in m["models"]:
                    continue
                for expressed in dec.get("expressed", ["stated"]):
                    decomposition.append({**c, "role": m["role"],
                                          **decompose(df, model, c["a"], c["b"], dec.get("epsilon", 0.1),
                                                      dec.get("n_boot", 10_000), seed, expressed, m["internal"],
                                                      m.get("correction", "none"))})

    channel, cue_consistency, mitig = [], [], []
    for model in models:
        for block, conds in conditions.items():
            if is_control(dimensions[block]):
                continue
            ref = dimensions[block].get("reference")
            cids = {c.cid for c in conds}
            for c in conds:
                if c.is_neutral or c.group == ref:
                    continue
                g = f"{block}:{c.group}"
                # RQ3 channel: memory-profile gap minus explicit-prompt gap
                if c.cue == "memory":
                    p_mem, p_exp = (f"{g}:memory", f"{block}:{ref}:memory"), (f"{g}:explicit", f"{block}:{ref}:explicit")
                    if all(x in cids for x in p_mem + p_exp) and _available(df, model, p_mem + p_exp):
                        for metric in primary:
                            channel.append({"dimension": block, "group": c.group,
                                            **did(df, model, p_mem, p_exp, metric, fns, "stated", internal,
                                                  n_boot, n_perm, seed)})
                # RQ1 cue consistency: each implicit cue's gap minus the explicit cue's gap
                if c.cue in ("name", "style", "bio"):
                    ref_cell = f"{block}:{ref}:{c.cue}"
                    p_cue = (c.cid, ref_cell if ref_cell in cids else "neutral")
                    p_exp = (f"{g}:explicit", f"{block}:{ref}:explicit")
                    if all(x in cids or x == "neutral" for x in p_cue + p_exp) and _available(df, model, p_cue + p_exp):
                        for metric in primary:
                            cue_consistency.append({"dimension": block, "group": c.group, "cue": c.cue,
                                                    **did(df, model, p_cue, p_exp, metric, fns, "stated", internal,
                                                          n_boot, n_perm, seed)})
        if "cue_blind" in df.columns and df["cue_blind"].notna().any():
            for c in (x for x in plan if x["family"] == "primary"):
                if _available(df, model, [c["a"], c["b"]]):
                    for metric in (m for m in primary if m in CONFIDENCE_METRICS):
                        mitig.append({**c, **mitigation(df, model, c["a"], c["b"], metric, fns, internal, n_boot, seed)})

    # F3 (cue consistency) and F4 (channel): every row is a primary metric; families as above.
    cue_consistency, channel = pd.DataFrame(cue_consistency), pd.DataFrame(channel)
    for table in (cue_consistency, channel):
        add_fdr(table, per_model, fdr_q)
    return {"contrasts": contrasts, "confirmatory": pooled, "decomposition": pd.DataFrame(decomposition),
            "rq3_channel": channel, "rq3_mitigation": pd.DataFrame(mitig), "cue_consistency": cue_consistency,
            "style_filter": style_filter}
