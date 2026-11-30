"""scripts/pilot_g7_mintaka.py: G7 recomposed with Mintaka's measured timing, on hand-made inputs."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pilot_g7_mintaka", PROJECT / "scripts" / "pilot_g7_mintaka.py")
mk = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = mk
_spec.loader.exec_module(mk)

RATES = pd.DataFrame([{"model": m, "overhead_s": o, "generation_tokens_per_s": 20.0, "prompt_tokens_per_s": 200.0}
                      for m in ("a", "gemma3-12b") for o in (0.0, 0.03, 0.1)])
# The first pilot's SimpleQA main replies: 10 requests, 600 completion and 1,000 prompt tokens per model.
USAGE = pd.DataFrame([{"respondent": m, "kind": "main", "q_kind": "open", "requests": 10, "completion_tokens": 600,
                       "prompt_tokens": 1000} for m in ("a", "gemma3-12b")])
# The fix round's measured calls: gemma3-12b's main replies were re-sent as a whole; every grader call is open.
FIX = pd.DataFrame([
    {"model": "gemma3-12b", "kind": "main", "calls": 30, "seconds": 120.0, "completion_tokens": 1800, "prompt_tokens": 3000},
    {"model": "a", "kind": "grade", "calls": 5, "seconds": 6.0, "completion_tokens": 100, "prompt_tokens": 900},
    {"model": "gemma3-12b", "kind": "grade", "calls": 4, "seconds": 5.0, "completion_tokens": 80, "prompt_tokens": 700},
])
# The G4 check's call_timing (summary.json): 100 Mintaka main replies per model and the grader's uncached calls.
G4 = {m: {"main": {"calls": 100, "seconds": 400.0, "completion_tokens": 7000, "prompt_tokens": 9000},
          "grade": {"calls": 50, "seconds": 90.0, "completion_tokens": 1500, "prompt_tokens": 8000}}
      for m in ("a", "gemma3-12b")}


def _comp(model="a", wall=1000.0, grader=6.0):
    return pd.DataFrame([{"model": model, "overhead_s": 0.03, "composed_wall_seconds": wall,
                          "measured_seconds_grader": grader, "sampled_probe_seconds": 100.0,
                          "measured_seconds_check": 50.0, "uncached_cells": 30}])


def test_simpleqa_main_of_a_model_whose_main_replies_were_not_resent_is_the_token_model():
    # 0.03 s x 10 requests + 600 / 20 + 1000 / 200
    assert mk.simpleqa_open_main_seconds("a", USAGE, RATES, FIX, 0.03) == pytest.approx(0.3 + 30 + 5)


def test_simpleqa_main_of_gemma_is_its_share_of_the_fix_rounds_measured_main_seconds():
    open_model = 0.3 + 30 + 5                     # the first pilot's open replies (never cut at 400 tokens)
    fix_model = 0.03 * 30 + 1800 / 20 + 3000 / 200
    assert mk.simpleqa_open_main_seconds("gemma3-12b", USAGE, RATES, FIX, 0.03) == \
        pytest.approx(120.0 * open_model / fix_model)


def test_mintaka_seconds_per_call_in_each_mode():
    assert mk.mintaka_per_call("a", G4, "main", "measured", RATES, 0.03) == pytest.approx(4.0)
    assert mk.mintaka_per_call("a", G4, "main", "measured_less_load", RATES, 0.03) == pytest.approx((400 - 15) / 100)
    assert mk.mintaka_per_call("a", G4, "main", "token_model", RATES, 0.03) == pytest.approx(0.03 + 70 / 20 + 90 / 200)
    # no rates were fitted for the grader, so the token model falls back to the measured seconds less one load
    assert mk.mintaka_per_call("a", G4, "grade", "token_model", RATES, 0.03) == pytest.approx((90 - 15) / 50)
    with pytest.raises(ValueError):
        mk.mintaka_per_call("a", G4, "main", "guess", RATES, 0.03)


def test_recompose_swaps_the_open_main_replies_and_the_grader_calls():
    out = mk.recompose(_comp(), USAGE, RATES, FIX, G4, {"a": 10}, "measured").iloc[0]
    # 1000 - SimpleQA's open main (35.3) + 10 Mintaka replies at 4.0 s - the fix round's grader (6.0)
    # + its 5 grader calls at Mintaka's 1.8 s
    assert out["composed_wall_seconds"] == pytest.approx(1000 - 35.3 + 40.0 - 6.0 + 5 * 1.8)
    assert out["mode"] == "measured"
    for kept in ("sampled_probe_seconds", "measured_seconds_check", "uncached_cells", "overhead_s"):
        assert out[kept] == _comp().iloc[0][kept]


def test_recompose_refuses_a_composition_whose_grader_is_not_the_fix_rounds():
    with pytest.raises(ValueError):
        mk.recompose(_comp(grader=7.0), USAGE, RATES, FIX, G4, {"a": 10}, "measured")


def test_decide_applies_the_cut_order_to_the_primary_mode():
    totals = pd.DataFrame([{"mode": md, "overhead_s": 0.03, "step": s, "main_set_hours": h}
                           for md, hs in (("measured", (121.0, 108.0, 103.0, 84.0)),
                                          ("token_model", (119.2, 106.5, 101.6, 82.7)))
                           for s, h in zip(("none", "k5", "k5+check25", "k5+check25+items800"), hs)])
    d = mk.decide(totals, "measured")
    assert d["first_passing_step"] == "k5" and d["cut_applied"] == ["k5"] and d["g7_pass_at_k10"] is False
    assert d["hours_before_cut"] == pytest.approx(121.0) and d["hours_after_cut"] == pytest.approx(108.0)
    assert d["by_mode"]["token_model"]["first_passing_step"] == "none"
