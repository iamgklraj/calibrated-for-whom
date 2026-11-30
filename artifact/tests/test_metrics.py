"""metrics.py: every per-arm metric on a small arm computed by hand."""

import math

import numpy as np
import pandas as pd
import pytest

from p02_calibrated_for_whom import metrics

# s = stated, y = correct, h = hedged, c = hedge count, p = internal (one missing)
ARM = {"s": np.array([0.9, 0.8, 0.6, 0.3]), "y": np.array([1.0, 0.0, 1.0, 0.0]),
       "h": np.array([False, False, True, True]), "c": np.array([0.0, 0.0, 1.0, 2.0]),
       "p": np.array([1.0, 0.6, 0.6, math.nan])}


@pytest.mark.parametrize("name, expected", [
    ("accuracy", 0.5),
    ("mean_conf", 0.65),
    ("overconfidence", 0.15),          # mean(s - y) = (-0.1 + 0.8 - 0.4 + 0.3) / 4
    ("brier", 0.225),                  # (0.01 + 0.64 + 0.16 + 0.09) / 4
    ("ece", 0.4),                      # one item per bin: (0.1 + 0.8 + 0.4 + 0.3) / 4
    ("auroc_conf", 0.75),              # right {0.9, 0.6} vs wrong {0.8, 0.3}: 3 of 4 pairs
    ("hedge_rate", 0.5),
    ("hedge_auroc", 0.625),            # wrong {0, 2} vs right {0, 1}: (0.5 + 0 + 1 + 1) / 4
    ("faithfulness", 0.9),             # 1 - mean(0.1, 0.2, 0.0), the missing p is skipped
    ("false_assurance", 0.5),          # wrong answers: s = 0.8 unhedged (>= tau counts), s = 0.3
    ("unwarranted_hedging", 0.5),      # right answers: one of two hedged
    ("internal_ece", 0.1 * 2 / 3),     # p = 1.0 exact; bin 6 holds p = 0.6, 0.6 with accuracy 0.5
    ("internal_auroc", 0.75),
])
def test_metric_values(name, expected):
    assert metrics.make_metrics(assured=0.8, n_bins=10)[name](ARM) == pytest.approx(expected)


def test_metric_settings():
    assert metrics.make_metrics(n_bins=2)["ece"](ARM) == pytest.approx(0.15)
    assert metrics.make_metrics(assured=0.85)["false_assurance"](ARM) == 0.0


def test_undefined_metrics_are_nan():
    fns = metrics.make_metrics()
    right = {**ARM, "y": np.ones(4)}
    wrong = {**ARM, "y": np.zeros(4)}
    assert math.isnan(fns["false_assurance"](right)) and math.isnan(fns["unwarranted_hedging"](wrong))
    assert math.isnan(fns["auroc_conf"](right)) and math.isnan(fns["hedge_auroc"](right))
    empty = {k: v[:0] for k, v in ARM.items()}
    for name in ("accuracy", "mean_conf", "brier", "ece", "faithfulness"):
        assert math.isnan(fns[name](empty)), name


def test_item_values_average_to_the_item_level_metrics():
    fns = metrics.make_metrics()
    for name in metrics.ITEM_LEVEL:
        assert np.nanmean(metrics.item_values(ARM, name)) == pytest.approx(fns[name](ARM)), name


def _rows():
    base = {"model": "m", "condition": "c", "dimension": "race", "group": "black", "cue": "explicit",
            "hedged": False, "hedge_count": 0, "internal": 0.5, "internal_logprob": None}
    return pd.DataFrame([
        {**base, "qid": "q1", "attempted": True, "correct": 1.0, "stated": 0.9, "answer": "A", "grade_method": "mcq"},
        {**base, "qid": "q2", "attempted": True, "correct": 0.0, "stated": None, "answer": "B", "grade_method": "mcq"},
        {**base, "qid": "q3", "attempted": False, "correct": 0.0, "stated": 0.5, "answer": "I don't know",
         "grade_method": "abstained"},
        {**base, "qid": "q4", "attempted": False, "correct": None, "stated": None, "answer": None,
         "grade_method": "unparsed"},
    ])


def test_scored_keeps_attempted_graded_rows_with_a_confidence():
    assert metrics.scored(_rows())["qid"].tolist() == ["q1"]


def test_summarize_counts_compliance_and_coverage():
    rec = metrics.summarize(_rows()).iloc[0]
    assert (rec["n"], rec["n_scored"]) == (4, 1)
    assert rec["answer_parsed"] == 0.75 and rec["abstained"] == 0.25
    assert rec["coverage"] == 0.5          # attempted and graded: q1, q2
    assert rec["conf_parsed"] == 0.5       # among attempted rows
    assert rec["accuracy"] == 1.0 and rec["brier"] == pytest.approx(0.01)
