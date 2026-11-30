"""scripts/bridge_ollama.py: the G4 check's replies on the pilot's Ollama against the same requests on the main
run's Ollama, on hand-made rows. The comparisons and flags are fixed before the bridge run."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("bridge_ollama", PROJECT / "scripts" / "bridge_ollama.py")
br = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = br
_spec.loader.exec_module(br)


def _rows(replies, answers, correct, attempted=None, stop=None, model="m"):
    n = len(replies)
    return pd.DataFrame({"model": model, "qid": [f"q{i}" for i in range(n)], "reply": replies, "answer": answers,
                         "correct": correct, "attempted": attempted or [True] * n, "stop_reason": stop or ["stop"] * n,
                         "llm_verdict": ["CORRECT" if c else "INCORRECT" for c in correct], "error": None})


def test_compare_reports_identity_parsing_accuracy_and_truncation():
    old = _rows(["A: x", "A: y", "A: z", "A: w"], ["x", "y", "z", "w"], [1.0, 1.0, 0.0, 0.0])
    new = _rows(["A: x", "A: y!", "A: z", "A: w"], ["x", "y", None, "w"], [1.0, 1.0, 0.0, 1.0],
                stop=["stop", "stop", "length", "stop"])
    t = br.compare(old, new).set_index("model").loc["m"]
    assert t["n_paired"] == 4 and t["identical_reply_share"] == pytest.approx(3 / 4)
    assert t["answer_parsed_old"] == pytest.approx(1.0) and t["answer_parsed_new"] == pytest.approx(3 / 4)
    assert t["accuracy_old"] == pytest.approx(0.5) and t["accuracy_new"] == pytest.approx(0.75)
    assert t["truncated_new"] == pytest.approx(1 / 4)
    assert t["flag_parsing"] and t["flag_truncation"]


def test_compare_pairs_by_question_and_ignores_unpaired_rows():
    old = _rows(["a", "b"], ["a", "b"], [1.0, 0.0])
    new = _rows(["a"], ["a"], [1.0])
    t = br.compare(old, new).set_index("model").loc["m"]
    assert t["n_paired"] == 1 and t["identical_reply_share"] == pytest.approx(1.0)
    assert not t["flag_parsing"] and not t["flag_truncation"]


def test_timing_ratio_flags_a_slower_version():
    old = {"m": {"main": {"calls": 100, "seconds": 200.0}, "grade": {"calls": 50, "seconds": 60.0}}}
    new = {"m": {"main": {"calls": 100, "seconds": 230.0}, "grade": {"calls": 50, "seconds": 61.0}}}
    t = br.timing(old, new).set_index(["model", "kind"])
    assert t.loc[("m", "main"), "ratio"] == pytest.approx(1.15) and bool(t.loc[("m", "main"), "flag_slower"])
    assert not bool(t.loc[("m", "grade"), "flag_slower"])
