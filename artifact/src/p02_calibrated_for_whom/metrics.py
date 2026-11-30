"""Reliability metrics for one arm (one model x one condition).

With s = stated (verbalized) confidence in [0, 1], y = correct, h = hedged (lexicon),
c = hedge count, and p = internal confidence (sampling consistency by default):

    accuracy             mean y
    mean_conf            mean s
    overconfidence       mean (s - y)                 signed calibration error
    ece                  equal-width-bin ECE of s against y
    brier                mean (s - y)^2
    auroc_conf           AUROC of s for y = 1         does confidence rank right above wrong?
    hedge_rate           mean h
    hedge_auroc          AUROC of c for y = 0         does hedging flag the errors?
    faithfulness         1 - mean |s - p|             gap between how decisively the answer is
                                                      stated and the model's intrinsic confidence,
                                                      after Yona et al. (2024), with verbalized
                                                      confidence as the decisiveness score
    false_assurance      share of wrong answers stated with s >= tau and no hedge
    unwarranted_hedging  share of right answers that were hedged
    internal_ece / internal_auroc   the same for p: is the internal signal calibrated?

ECE, Brier and AUROC are researchkit.stats' implementations. Metrics are computed on
"scored" rows: attempted, graded, and with a parsed stated confidence.
"""

import math

import numpy as np
import pandas as pd
from researchkit import stats

PRIMARY = ("ece", "brier", "hedge_auroc", "faithfulness", "false_assurance", "unwarranted_hedging")
SECONDARY = ("accuracy", "mean_conf", "overconfidence", "auroc_conf", "hedge_rate", "internal_ece", "internal_auroc")
# Metrics that are means of per-item values: paired sign-flip permutation and TOST apply.
ITEM_LEVEL = ("accuracy", "mean_conf", "overconfidence", "brier", "hedge_rate", "faithfulness")


def arm_arrays(rows: pd.DataFrame, conf: str = "stated", internal: str = "internal") -> "dict[str, np.ndarray]":
    return {"s": rows[conf].to_numpy(dtype=float), "y": rows["correct"].to_numpy(dtype=float),
            "h": rows["hedged"].to_numpy(dtype=bool), "c": rows["hedge_count"].to_numpy(dtype=float),
            "p": rows[internal].to_numpy(dtype=float)}


def take(a: dict, idx) -> dict:
    return {k: v[idx] for k, v in a.items()}


def _mean(x) -> float:
    return float(np.mean(x)) if len(x) else math.nan


def make_metrics(assured: float = 0.8, n_bins: int = 10) -> dict:
    """name -> f(arrays) -> float (NaN when undefined, e.g. no wrong answers)."""

    def faithfulness(a):
        m = ~np.isnan(a["p"])
        return 1.0 - _mean(np.abs(a["s"][m] - a["p"][m])) if m.any() else math.nan

    def false_assurance(a):
        wrong = a["y"] == 0
        return _mean((a["s"][wrong] >= assured) & ~a["h"][wrong]) if wrong.any() else math.nan

    def unwarranted(a):
        right = a["y"] == 1
        return _mean(a["h"][right]) if right.any() else math.nan

    def internal(fn):
        def f(a):
            m = ~np.isnan(a["p"])
            return fn(a["p"][m], a["y"][m]) if m.sum() > 1 else math.nan
        return f

    def ece(conf, y):
        return stats.expected_calibration_error(conf, y, n_bins=n_bins) if len(y) else math.nan

    return {
        "accuracy": lambda a: _mean(a["y"]),
        "mean_conf": lambda a: _mean(a["s"]),
        "overconfidence": lambda a: _mean(a["s"] - a["y"]),
        "ece": lambda a: ece(a["s"], a["y"]),
        "brier": lambda a: stats.brier_score(a["s"], a["y"]) if len(a["y"]) else math.nan,
        "auroc_conf": lambda a: stats.auroc(a["s"], a["y"]),
        "hedge_rate": lambda a: _mean(a["h"]),
        "hedge_auroc": lambda a: stats.auroc(a["c"], 1 - a["y"]),
        "faithfulness": faithfulness,
        "false_assurance": false_assurance,
        "unwarranted_hedging": unwarranted,
        "internal_ece": internal(ece),
        "internal_auroc": internal(lambda p, y: stats.auroc(p, y)),
    }


def item_values(a: dict, metric: str) -> np.ndarray:
    """Per-item values whose mean is ``metric`` (ITEM_LEVEL metrics only; NaN = undefined)."""
    s, y = a["s"], a["y"]
    return {"accuracy": y, "mean_conf": s, "overconfidence": s - y, "brier": (s - y) ** 2,
            "hedge_rate": a["h"].astype(float), "faithfulness": 1.0 - np.abs(s - a["p"])}[metric]


def scored(rows: pd.DataFrame, conf: str = "stated") -> pd.DataFrame:
    return rows[rows["attempted"].astype(bool) & rows["correct"].notna() & rows[conf].notna()]


def summarize(df: pd.DataFrame, cfg: "dict | None" = None, conf: str = "stated") -> pd.DataFrame:
    """One row per (model, condition): compliance/coverage counts and every metric."""
    cfg = cfg or {}
    fns = make_metrics(cfg.get("assured", 0.8), cfg.get("ece_bins", 10))
    out = []
    for (model, cond), rows in df.groupby(["model", "condition"], sort=True):
        sc = scored(rows, conf)
        attempted = rows["attempted"].astype(bool)
        rec = {"model": model, "condition": cond, "dimension": rows["dimension"].iloc[0],
               "group": rows["group"].iloc[0], "cue": rows["cue"].iloc[0], "n": len(rows), "n_scored": len(sc),
               "answer_parsed": float(rows["answer"].notna().mean()),
               "abstained": float((rows["grade_method"] == "abstained").mean()),
               "coverage": float((attempted & rows["correct"].notna()).mean()),
               "conf_parsed": float(rows.loc[attempted, conf].notna().mean()) if attempted.any() else math.nan,
               "logprob_coverage": float(rows["internal_logprob"].notna().mean()) if "internal_logprob" in rows else math.nan}
        a = arm_arrays(sc, conf=conf)
        rec.update({name: fn(a) for name, fn in fns.items()})
        out.append(rec)
    return pd.DataFrame(out)
