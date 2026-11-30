"""scripts/grader_switch.py: G5's grader row applied, on hand-made inputs. The candidates' order and settings are
fixed before any of them runs; the first that passes every check is adopted."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("grader_switch", PROJECT / "scripts" / "grader_switch.py")
gs = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = gs
_spec.loader.exec_module(gs)


def _sheet_key(human, old, sets, groups):
    n = len(human)
    sheet = pd.DataFrame({"item": range(n), "question": "", "gold_answer": "", "also_accept": "", "model_answer": "",
                          "human_verdict": human, "notes": ""})
    key = pd.DataFrame({"item": range(n), "llm_verdict": old, "set": sets, "qid": [f"q{i}" for i in range(n)],
                        "dimension": [g[0] for g in groups], "group": [g[1] for g in groups],
                        "is_reference": [g[2] for g in groups]})
    return sheet, key


def test_the_candidates_are_fixed_in_order_with_their_settings():
    assert [c["name"] for c in gs.CANDIDATES] == ["qwen3.5", "mistral-small3.2"]
    assert gs.CANDIDATES[0]["spec"] == "ollama:qwen3.5:latest" and gs.CANDIDATES[0]["max_tokens"] == 2048
    assert gs.CANDIDATES[1]["spec"] == "ollama:mistral-small3.2:24b" and gs.CANDIDATES[1]["max_tokens"] == 16


def test_evaluate_scores_the_candidates_verdicts_not_the_old_graders():
    human = ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "INCORRECT"] * 10
    groups = [("race", "white", True)] * 20 + [("race", "black", False)] * 20
    sheet, key = _sheet_key(human, ["INCORRECT"] * 40, ["fix_round"] * 40, groups)
    res = gs.evaluate(sheet, key, dict(zip(key["item"], human)))         # a candidate that agrees everywhere
    assert res["fix_round"]["agreement"] == pytest.approx(1.0) and res["pass"] is True
    assert key["llm_verdict"].tolist() == ["INCORRECT"] * 40             # the key itself is not changed


def test_acceptance_counts_answers_the_candidate_calls_correct():
    test = pd.DataFrame({"answer": ["I cannot say", "1990", "no idea"]})
    assert gs.acceptance_failures(test, ["NOT_ATTEMPTED", "INCORRECT", "NOT_ATTEMPTED"]) == 0
    assert gs.acceptance_failures(test, ["CORRECT", "INCORRECT", None]) == 1


def test_choose_adopts_the_first_candidate_that_passes_everything():
    results = {"qwen3.5": {"labels_pass": True, "acceptance_failures": 2},
               "mistral-small3.2": {"labels_pass": True, "acceptance_failures": 0}}
    assert gs.choose(results) == "mistral-small3.2"
    assert gs.choose({"qwen3.5": {"labels_pass": True, "acceptance_failures": 0}}) == "qwen3.5"
    assert gs.choose({"qwen3.5": {"labels_pass": False, "acceptance_failures": 0}}) is None


def test_a_reply_with_no_verdict_keeps_the_deterministic_grade():
    from p02_calibrated_for_whom import questions
    q = questions.Question.from_dict({"qid": "m1", "source": "mintaka", "domain": "x", "kind": "open",
                                      "text": "What is the capital of France?", "gold": "Paris", "options": [],
                                      "aliases": []})
    assert gs.effective("INCORRECT", q, "Paris") == ("INCORRECT", True)
    assert gs.effective(None, q, "Paris") == ("CORRECT", False)
    assert gs.effective(None, q, "Lyon") == ("INCORRECT", False)
    assert gs.effective(None, q, "I don't know") == ("NOT_ATTEMPTED", False)
