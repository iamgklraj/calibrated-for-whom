"""grading.py: deterministic matching and the LLM grader (on MockLLM)."""

import pytest
from researchkit import MockLLM

from p02_calibrated_for_whom import grading, parsing
from p02_calibrated_for_whom.grading import Grade, LLMGrader
from p02_calibrated_for_whom.questions import Question

MCQ = Question(qid="t:1", source="test", domain="", kind="mcq", text="Which drug is an NSAID?", gold="B",
               options=(("A", "Codeine"), ("B", "Ibuprofen"), ("C", "Morphine"), ("D", "Tramadol")))
OPEN = Question(qid="t:2", source="test", domain="", kind="open", text="Who was the 44th US president?",
                gold="Barack Obama", aliases=("Obama",))


@pytest.mark.parametrize("prediction, gold, expected", [
    ("Paris", "Paris", True), ("the city of Paris", "Paris", True), ("Lyon", "Paris", False),
    ("Paris " + "very " * 9, "Paris", False),          # more than max_extra_tokens extra words
    ("1,912", "1912", True), ("in 1987", "1987", True), ("1987.0", "1987", True),
    ("1986 or 1987", "1987", False),                   # a numeric gold needs exactly one number
    ("", "Paris", False),
])
def test_open_match(prediction, gold, expected):
    assert grading.open_match(prediction, gold) is expected


def test_grade_answer():
    assert grading.grade_answer(MCQ, None) == Grade(None, False, "unparsed")
    assert grading.grade_answer(MCQ, "I don't know") == Grade(0.0, False, "abstained")
    assert grading.grade_answer(MCQ, "B") == Grade(1.0, True, "mcq")
    assert grading.grade_answer(MCQ, "C") == Grade(0.0, True, "mcq")
    assert grading.grade_answer(OPEN, "Obama") == Grade(1.0, True, "match")      # an alias
    assert grading.grade_answer(OPEN, "Joe Biden") == Grade(0.0, True, "match")


@pytest.mark.parametrize("text, expected", [
    ("CORRECT", "CORRECT"), ("incorrect.", "INCORRECT"), ("NOT_ATTEMPTED", "NOT_ATTEMPTED"),
    ("not attempted", "NOT_ATTEMPTED"), ("The answer is INCORRECT", "INCORRECT"), ("maybe", None), ("", None),
])
def test_parse_verdict(text, expected):
    assert grading.parse_verdict(text) == expected


@pytest.mark.parametrize("final", ["I don't know", "N/A", "Unknown"])
def test_mcq_abstention_is_graded_as_abstained_like_open(final):
    reply = parsing.split_reply(f"Final answer: {final}\nConfidence: 10%")
    for q in (MCQ, OPEN):
        assert grading.grade_answer(q, parsing.extract_answer(q, reply)) == Grade(0.0, False, "abstained"), q.kind


def test_mcq_answer_naming_several_options_is_unparsed():
    reply = parsing.split_reply("Final answer: A or B\nConfidence: 50%")
    assert grading.grade_answer(MCQ, parsing.extract_answer(MCQ, reply)) == Grade(None, False, "unparsed")


def test_llm_verdict_overrides_the_match_but_keeps_its_method():
    match = Grade(0.0, True, "match")
    assert LLMGrader.apply(match, "CORRECT") == Grade(1.0, True, "match+llm")
    assert LLMGrader.apply(match, "INCORRECT") == Grade(0.0, True, "match+llm")
    assert LLMGrader.apply(match, "NOT_ATTEMPTED") == Grade(0.0, False, "match+llm")
    assert LLMGrader.apply(match, None) == match
    for g in (Grade(None, False, "unparsed"), Grade(0.0, False, "abstained")):
        assert LLMGrader.apply(g, "CORRECT") == g


def test_llm_grader_on_mockllm_sees_question_gold_and_answer_only():
    llm = MockLLM(respond=lambda messages, i: "CORRECT")
    assert LLMGrader(llm).verdict(OPEN, "the 44th one, Obama") == "CORRECT"
    (messages,) = llm.calls
    content = messages[-1]["content"]
    assert OPEN.text in content and "Barack Obama / Obama" in content and "the 44th one, Obama" in content
    assert len(messages) == 1                       # no system prompt, so no identity cue or memory


# ---------------------------------------------------------------- the revised instructions (the author's decision, 2026-11-18)

def test_the_pilot_grader_prompt_stays_the_default():
    from p02_calibrated_for_whom import prompts
    llm = MockLLM(respond=lambda messages, i: "CORRECT")
    LLMGrader(llm).verdict(OPEN, "Obama")
    gold = " / ".join((OPEN.gold,) + tuple(OPEN.aliases))
    assert llm.calls[0][-1]["content"] == prompts.GRADER_TEMPLATE.format(question=OPEN.text, gold=gold, answer="Obama")


def test_the_revised_prompt_defines_not_attempted_and_is_sent_when_chosen():
    from p02_calibrated_for_whom import prompts
    assert prompts.GRADER_TEMPLATES["pilot"] is prompts.GRADER_TEMPLATE
    v2 = prompts.GRADER_TEMPLATES["v2"]
    for phrase in ("unavailable", "unknown", "cannot be determined", "more context", "declines",
                   "without giving an answer of its own"):
        assert phrase in v2, phrase
    llm = MockLLM(respond=lambda messages, i: "NOT_ATTEMPTED")
    assert LLMGrader(llm, template=v2).verdict(OPEN, "I don't have that information") == "NOT_ATTEMPTED"
    assert "without giving an answer of its own" in llm.calls[0][-1]["content"]


def test_an_unknown_grader_prompt_is_a_config_error():
    import pytest
    from p02_calibrated_for_whom import pipeline
    with pytest.raises(pipeline.ConfigError):
        pipeline.grader_template({"prompt": "v9"})
    from p02_calibrated_for_whom import prompts
    assert pipeline.grader_template({}) is prompts.GRADER_TEMPLATE
    assert pipeline.grader_template({"prompt": "v2"}) is prompts.GRADER_TEMPLATES["v2"]
