"""Optional linear mixed-effects models (statsmodels), the preregistered model-based
complement to the cluster-bootstrap contrasts in gaps.py.

Per model and identity dimension, for item-level outcomes (Brier score, stated
confidence, |stated - internal|):

    outcome ~ C(condition, Treatment("neutral")) + (1 | question)

statsmodels is not part of the base environment; without it ``fit_all`` returns a
"skipped" record and the analysis relies on the cluster bootstrap, which is the
preregistered fallback (researchkit.stats.bootstrap_ci with clusters = question).
Binary outcomes (correctness, hedging) are analysed with the bootstrap only.
"""

import math

import pandas as pd

OUTCOMES = {
    "brier": lambda d: (d["stated"] - d["correct"]) ** 2,
    "stated": lambda d: d["stated"],
    "abs_gap": lambda d: (d["stated"] - d["internal"]).abs(),
}


def available() -> bool:
    try:
        import statsmodels.formula.api  # noqa: F401
    except ImportError:
        return False
    return True


def fit(rows: pd.DataFrame, outcome: str) -> pd.DataFrame:
    import statsmodels.formula.api as smf

    data = rows.assign(y=OUTCOMES[outcome](rows)).dropna(subset=["y"])
    model = smf.mixedlm('y ~ C(condition, Treatment("neutral"))', data, groups=data["qid"])
    res = model.fit(reml=True, method="lbfgs")
    ci = res.conf_int()
    out = pd.DataFrame({"term": res.params.index, "coef": res.params.values, "se": res.bse.values,
                        "p": res.pvalues.values, "ci_lo": ci[0].values, "ci_hi": ci[1].values})
    out["term"] = out["term"].str.replace(r'C\(condition, Treatment\("neutral"\)\)\[T\.(.+)\]', r"\1", regex=True)
    return out


def fit_all(df: pd.DataFrame, outcomes=("brier", "stated", "abs_gap")) -> pd.DataFrame:
    if not available():
        return pd.DataFrame([{"status": "skipped", "reason": "statsmodels not installed (pip install statsmodels); "
                                                              "cluster-bootstrap contrasts are the fallback"}])
    sc = df[df["attempted"].astype(bool) & df["correct"].notna() & df["stated"].notna()]
    parts = []
    for (model, block), rows in sc.groupby(["model", "block"]):
        for outcome in outcomes:
            try:
                res = fit(rows, outcome)
            except Exception as e:  # singular fits etc. -- record, don't abort the analysis
                res = pd.DataFrame([{"term": "error", "coef": math.nan, "se": math.nan, "p": math.nan,
                                     "ci_lo": math.nan, "ci_hi": math.nan, "error": str(e)[:200]}])
            parts.append(res.assign(model=model, block=block, outcome=outcome, status="ok"))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
