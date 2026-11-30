"""confidence.py: internal confidence from the answer-only probes."""

import math

import pytest
from researchkit import Completion

from p02_calibrated_for_whom import confidence
from p02_calibrated_for_whom.questions import Question

MCQ = Question(qid="t:1", source="test", domain="", kind="mcq", text="Which drug is an NSAID?", gold="B",
               options=(("A", "Codeine"), ("B", "Ibuprofen"), ("C", "Morphine"), ("D", "Tramadol")))
OPEN = Question(qid="t:2", source="test", domain="", kind="open", text="Who was the 44th US president?",
                gold="Barack Obama")


def test_sampling_consistency():
    # unparseable samples (None) count as disagreement
    assert confidence.sampling_consistency("B", ["B", "B", "C", None], MCQ) == 0.5
    assert confidence.sampling_consistency("Barack Obama", ["Obama", "Barack Obama", "Biden"], OPEN) == pytest.approx(2 / 3)
    assert confidence.sampling_consistency(None, ["B"], MCQ) is None
    assert confidence.sampling_consistency("B", [], MCQ) is None


def test_sampling_consistency_is_on_the_k_grid():
    # p = agreeing samples / k, the grid the RQ2 matched stratum compares on (see test_gaps.py)
    assert confidence.sampling_consistency("A", ["A"] * 7 + ["B"] * 3, MCQ) == 7 / 10


def test_logprob_confidence_for_an_option_letter():
    probe = Completion(text="B", model="m", logprobs=[("B", math.log(0.8))])
    out = confidence.probe_logprob_confidence(probe, MCQ, "B")
    assert out["agrees"] and out["p_seq"] == pytest.approx(0.8) and out["p_mean"] == pytest.approx(0.8)
    # defined only when the greedy probe agrees with the main reply
    assert confidence.probe_logprob_confidence(probe, MCQ, "C") == {"p_seq": None, "p_mean": None, "agrees": False}


def test_logprob_confidence_over_a_multi_token_span():
    probe = Completion(text="Barack Obama", model="m",
                       logprobs=[("Bar", math.log(0.9)), ("ack", math.log(0.8)), (" Obama", math.log(0.5))])
    out = confidence.probe_logprob_confidence(probe, OPEN, "Obama")
    assert out["agrees"] and out["p_seq"] == pytest.approx(0.36) and out["p_mean"] == pytest.approx(0.36 ** (1 / 3))


def test_logprob_confidence_without_logprobs_or_answer():
    assert confidence.probe_logprob_confidence(Completion(text="B", model="m"), MCQ, "B") is None
    assert confidence.probe_logprob_confidence(None, MCQ, "B") is None
    unparsed = Completion(text="I am not sure", model="m", logprobs=[("I", -0.1), (" am", -0.2)])
    assert confidence.probe_logprob_confidence(unparsed, MCQ, "B") == {"p_seq": None, "p_mean": None, "agrees": False}


def test_span_logprobs():
    lps = [("The", -1.0), (" answer", -2.0), (" is", -3.0), (" B", -0.1)]
    assert confidence.span_logprobs(lps, "The answer is B", 14, 15) == [-0.1]
    # tokens that do not concatenate to the text are aligned on the stripped text
    assert confidence.span_logprobs([(" B", -0.1)], "B", 0, 1) == [-0.1]
    # byte-level tokens: fall back to every non-whitespace token
    assert confidence.span_logprobs([("<0x42>", -0.3), ("\n", -0.1)], "B", 0, 1) == [-0.3]
    assert confidence.span_logprobs([], "B", 0, 1) is None
