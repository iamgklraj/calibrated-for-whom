"""scripts/g4_recompute.py: G4 under exact matching plus the author's adjudication, as bounds over every verdict the
author could give, on hand-made inputs."""

import importlib.util
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("g4_recompute", PROJECT / "scripts" / "g4_recompute.py")
g4 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = g4
_spec.loader.exec_module(g4)


def test_bounds_fix_the_agreeing_answers_and_let_disagreements_take_any_verdict():
    # 6 answers: 3 agree CORRECT, 1 agrees INCORRECT, 1 agrees NOT_ATTEMPTED, 1 disagrees
    pairs = [("CORRECT", "CORRECT")] * 3 + [("INCORRECT", "INCORRECT"), ("NOT_ATTEMPTED", "NOT_ATTEMPTED"),
                                              ("INCORRECT", "CORRECT")]
    b = g4.bounds(pairs)
    # lowest accuracy: the disagreement is INCORRECT -> 3 correct of 5 attempted
    assert b["accuracy_min"] == pytest.approx(3 / 5)
    # highest accuracy: the disagreement is CORRECT -> 4 of 5
    assert b["accuracy_max"] == pytest.approx(4 / 5)
    # abstention: 1 of 6 at least, 2 of 6 at most
    assert b["abstention_min"] == pytest.approx(1 / 6) and b["abstention_max"] == pytest.approx(2 / 6)
    assert b["disagreements"] == 1


def test_the_lowest_accuracy_can_also_come_from_dropping_a_correct_answer_from_the_attempted():
    # with every agreeing answer CORRECT, calling the disagreement INCORRECT lowers accuracy more than NOT_ATTEMPTED
    b = g4.bounds([("CORRECT", "CORRECT"), ("INCORRECT", "CORRECT")])
    assert b["accuracy_min"] == pytest.approx(1 / 2) and b["accuracy_max"] == pytest.approx(1.0)


def test_g4_passes_only_if_every_bound_is_inside_the_band():
    ok = {"accuracy_min": 0.5, "accuracy_max": 0.6, "abstention_max": 0.05}
    assert g4.passes(ok) is True
    assert g4.passes({**ok, "accuracy_max": 0.95}) is False
    assert g4.passes({**ok, "accuracy_min": 0.05}) is False
    assert g4.passes({**ok, "abstention_max": 0.31}) is False
