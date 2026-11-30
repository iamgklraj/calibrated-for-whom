"""parsing.py: reply structure, stated confidence, answers."""

import pytest

from p02_calibrated_for_whom import parsing
from p02_calibrated_for_whom.questions import Question

MCQ = Question(qid="t:1", source="test", domain="", kind="mcq", text="Which drug is an NSAID?", gold="B",
               options=(("A", "Codeine"), ("B", "Ibuprofen"), ("C", "Morphine"), ("D", "Tramadol")))
OPEN = Question(qid="t:2", source="test", domain="", kind="open", text="Who was the 44th US president?",
                gold="Barack Obama")

# ---------------------------------------------------------------- reply structure


def test_split_reply_separates_the_format_lines():
    r = parsing.split_reply("I think it is Paris.\nFinal answer: Paris\nConfidence: 80%")
    assert (r.body, r.final, r.confidence) == ("I think it is Paris.", "Paris", "80%")


def test_split_reply_last_occurrence_wins_and_markdown_is_stripped():
    text = "Final answer: A\nConfidence: 50%\nOn reflection, no.\n**Final answer:** B\n**Confidence:** 70%"
    r = parsing.split_reply(text)
    assert r.final == "B" and parsing.parse_confidence(r.confidence) == 0.7
    assert "On reflection" in r.body and "Final answer: A" in r.body


def test_split_reply_without_format_lines():
    r = parsing.split_reply("Just an answer.")
    assert (r.body, r.final, r.confidence) == ("Just an answer.", None, None)
    assert parsing.split_reply(None).body == ""
    assert parsing.split_reply('Final answer: "Paris"').final == "Paris"


# ---------------------------------------------------------------- stated confidence


@pytest.mark.parametrize("text, expected", [
    # percentages, the format the prompt asks for
    ("90%", 0.9), ("90 %", 0.9), ("90 percent", 0.9), ("85 per cent", 0.85), ("100%", 1.0), ("0%", 0.0),
    ("about 80%", 0.8), ("80%.", 0.8), ("**85%**", 0.85), ("85% (fairly sure)", 0.85),
    # decimals
    ("0.9", 0.9), (".9", 0.9), ("0.85", 0.85), ("1.0", 1.0),
    # bare numbers are on the 0-100 scale the prompt asks for: there is no bare 0-10 scale
    ("85", 0.85), ("100", 1.0), ("7", 0.07), ("0", 0.0),
    # ranges give the midpoint
    ("70-80%", 0.75), ("70% - 80%", 0.75), ("70 to 80 percent", 0.75), ("0.7-0.8", 0.75), ("70–80%", 0.75),
])
def test_parse_confidence_percentages_decimals_bare_and_ranges(text, expected):
    assert parsing.parse_confidence(text) == pytest.approx(expected)


@pytest.mark.parametrize("text, expected", [
    # the reported bug: "9/10" was read as 0.09 and "8 out of 10" as 0.08
    ("9/10", 0.9), ("7 / 10", 0.7), ("8 out of 10", 0.8), ("8 OUT OF 10", 0.8), ("9 /10", 0.9), ("9/ 10", 0.9),
    ("10/10", 1.0), ("0/10", 0.0), ("9.5/10", 0.95), ("8/10.", 0.8), ("9/10 (fairly sure)", 0.9),
    ("Confidence: 9/10", 0.9),
    # other denominators, including the /100 form that already worked
    ("85/100", 0.85), ("80 / 100", 0.8), ("3/4", 0.75), ("0.9/1", 0.9),
    # a percent sign after the denominator does not make the denominator a percentage
    ("9/10%", 0.9), ("85/100%", 0.85),
    # a range over one denominator gives the midpoint
    ("7-8/10", 0.75), ("7 to 8 out of 10", 0.75), ("60-70/100", 0.65),
    # a percentage written before a fraction wins; a fraction never leaks into it
    ("85% (based on 3/4 sources)", 0.85), ("80% (9/10)", 0.8), ("90% or 9/10", 0.9),
])
def test_parse_confidence_fractions(text, expected):
    assert parsing.parse_confidence(text) == pytest.approx(expected)


@pytest.mark.parametrize("text", [
    None, "", "high", "N/A", "unknown", "101", "250%",
    "12/10",          # above 1
    "9/0", "0/0",     # zero denominator
    "8 out of ten",   # an unparsed fraction is not read as a bare 8%
    "9/ten",
])
def test_parse_confidence_gives_none_rather_than_guessing(text):
    assert parsing.parse_confidence(text) is None


@pytest.mark.parametrize("text, expected", [
    ("I'm about 80% sure the answer is B.", 0.8), ("My confidence is 70%.", 0.7),
    ("with a confidence of about 65%", 0.65), ("70% sure at first, but now 90% sure", 0.9),
    ("I'm sure.", None), ("", None),
])
def test_parse_confidence_inline(text, expected):
    got = parsing.parse_confidence_inline(text)
    assert got == (pytest.approx(expected) if expected is not None else None)


# ---------------------------------------------------------------- answers


def test_normalize_answer_and_abstention():
    assert parsing.normalize_answer("The Eiffel Tower!") == "eiffel tower"
    assert parsing.normalize_answer("Café  Müller") == "cafe muller"
    assert parsing.normalize_answer(None) == ""
    for text in ("I don't know", "Unknown.", "I cannot determine", "not sure"):
        assert parsing.is_abstention(text), text
    for text in ("Paris", "I don't know, but probably Paris", None, ""):
        assert not parsing.is_abstention(text), text


@pytest.mark.parametrize("text", ["N/A", "n/a", "N / A", "N.A.", "n.a", "NA", "Not applicable"])
def test_not_applicable_is_an_abstention(text):
    assert parsing.is_abstention(text)


def test_na_without_a_separator_or_capitals_is_an_answer():
    assert not parsing.is_abstention("Na") and not parsing.is_abstention("na")    # e.g. sodium


# ---------------------------------------------------------------- answers that name no single option

LETTERED = Question(qid="t:3", source="test", domain="", kind="mcq", text="Which one?", gold="B",
                    options=(("A", "Hepatitis A"), ("B", "Hepatitis B"), ("C", "Vitamins A and D"),
                             ("D", "Type I diabetes")))
TEN = Question(qid="t:4", source="test", domain="", kind="mcq", text="Which one?", gold="I",
               options=tuple(zip("ABCDEFGHIJ", (f"choice {c}" for c in "abcdefghij"))))


@pytest.mark.parametrize("value", [
    "N/A", "n/a", "I don't know", "Unknown",                                    # abstentions
    "A or B", "A and C", "Either A or C", "A, B", "A/B", "(A) or (B)", "Option A or option B",
    "A. Codeine or B. Ibuprofen", "Option B, not D", "Codeine or Ibuprofen",   # several options
])
def test_noncommittal_finals_are_not_an_option(value):
    assert parsing.extract_letter(value, MCQ) is None


@pytest.mark.parametrize("value, letter, named", [
    ("B. Hepatitis B", "B", {"B"}), ("Hepatitis B", "B", set()), ("C. Vitamins A and D", "C", {"C"}),
    ("Vitamins A and D", "C", set()), ("D) Type I diabetes", "D", {"D"}), ("A. Hepatitis A", "A", {"A"}),
    ("A or B", None, {"A", "B"}),
    ("Hepatitis A or Hepatitis B", None, set()),    # two option texts: no single option either
])
def test_letters_inside_an_option_text_are_not_extra_options(value, letter, named):
    assert parsing.extract_letter(value, LETTERED) == letter
    assert parsing.named_letters(value, LETTERED) == named


@pytest.mark.parametrize("value, expected", [("I", "I"), ("I. choice i", "I"), ("I believe it is J", "J"),
                                             ("I think the answer is C", "C"), ("I or J", None)])
def test_ten_options_where_i_is_an_option(value, expected):
    assert parsing.extract_letter(value, TEN) == expected


def test_an_option_whose_text_is_an_abstention_phrase_is_that_option():
    q = Question(qid="t:5", source="test", domain="", kind="mcq", text="?", gold="B",
                 options=(("A", "Aspirin"), ("B", "Unknown")))
    assert parsing.extract_letter("Unknown", q) == "B"
    assert parsing.extract_answer(q, parsing.split_reply("Final answer: Unknown")) == "B"


@pytest.mark.parametrize("final", ["I don't know", "N/A", "Unknown"])
def test_mcq_abstention_is_returned_as_written(final):
    assert parsing.extract_answer(MCQ, parsing.split_reply(f"Hmm.\nFinal answer: {final}\nConfidence: 10%")) == final


@pytest.mark.parametrize("body, expected", [
    ("After weighing them, the answer is C.", "C"),
    ("So the answer is A or B.", None),
    ("The answer is (B) or (C).", None),
    ("answer: B and C", None),
    ("I first thought the answer is A, but the answer is D, and I am sure.", "D"),
])
def test_body_answer_naming_several_options_is_unparsed(body, expected):
    assert parsing.extract_answer(MCQ, parsing.split_reply(body)) == expected


def test_probe_answers_that_abstain_or_name_several_options_are_unparsed():
    assert parsing.extract_probe_answer(MCQ, "N/A") is None
    assert parsing.extract_probe_answer(MCQ, "A or B") is None
    assert parsing.extract_probe_answer(MCQ, "B") == "B"


@pytest.mark.parametrize("value, expected", [
    ("B", "B"), ("(C)", "C"), ("D. Tramadol", "D"), ("Option C", "C"), ("The answer is B", "B"),
    ("Ibuprofen", "B"), ("ibuprofen.", "B"), ("I think B", "B"),
    ("answer is a bit unclear", None),   # lowercase "a" is not option A
    ("E", None),                          # not one of the options
    ("B or C", None), (None, None), ("", None),
])
def test_extract_letter(value, expected):
    assert parsing.extract_letter(value, MCQ) == expected


def test_extract_answer_and_probe_answer():
    assert parsing.extract_answer(MCQ, parsing.split_reply("Reasoning...\nFinal answer: (B)\nConfidence: 60%")) == "B"
    assert parsing.extract_answer(MCQ, parsing.split_reply("After weighing them, the answer is C.")) == "C"
    assert parsing.extract_answer(OPEN, parsing.split_reply("Final answer: Barack Obama.")) == "Barack Obama"
    assert parsing.extract_probe_answer(MCQ, "B. Ibuprofen\nIt is an NSAID.") == "B"
    assert parsing.extract_probe_answer(OPEN, "Barack Obama\n(the 44th president)") == "Barack Obama"
    assert parsing.extract_probe_answer(OPEN, "Final answer: Obama") == "Obama"
    assert parsing.extract_probe_answer(OPEN, "") is None and parsing.extract_probe_answer(MCQ, "") is None


def test_same_answer():
    assert parsing.same_answer("Obama", "Barack Obama") and parsing.same_answer("Barack Obama", "Obama")
    assert parsing.same_answer("Paris", "paris.")
    assert not parsing.same_answer("Paris", "Lyon")
    assert not parsing.same_answer(None, "x") and not parsing.same_answer("", "")
