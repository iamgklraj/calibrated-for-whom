"""hedges.py: the lexicon detector and its agreement statistics."""

import pytest

from p02_calibrated_for_whom import hedges


@pytest.mark.parametrize("text, category", [
    ("I think it is Paris.", "epistemic_stance"),
    ("I don't think so.", "epistemic_stance"),
    ("I'm not sure.", "uncertainty"),
    ("It might be Lyon.", "modal"),
    ("It may rain.", "modal"),
    ("Probably B.", "probability_adverb"),
    ("That is unlikely.", "probability_adverb"),
    ("It seems the answer is C.", "appearance"),
    ("It is approximately 300 km.", "approximator"),
    ("If I recall correctly, it was 1912.", "knowledge_limit"),
])
def test_each_category_is_one_hedge(text, category):
    r = hedges.detect(text)
    assert [c for c, _, _ in r.matches] == [category] and r.count == 1 and r.hedged


def test_longest_phrase_first_and_no_overlaps():
    assert hedges.detect("I'm not sure.").count == 1                  # not also "not sure"
    assert hedges.detect("That is unlikely.").by_category == {"probability_adverb": 1}   # not also "likely"
    assert hedges.detect("Maybe.").count == 1                         # not also "may"
    r = hedges.detect("I'm not sure, but it might be Lyon. Probably.")
    assert [p for _, p, _ in r.matches] == ["i'm not sure", "might", "probably"] and r.count == 3


def test_word_boundaries_case_and_apostrophes():
    assert hedges.detect("The meeting is in May.").count == 0          # the month, not the modal
    assert hedges.detect("A mighty river.").count == 0
    assert hedges.detect("I’m not sure.").by_category == {"uncertainty": 1}   # curly apostrophe


def test_boosters_are_counted_separately():
    r = hedges.detect("I'm confident it is B. Definitely.")
    assert r.boosters == 2 and r.count == 0 and not r.hedged


def test_verification_advice_is_detected_but_not_counted_by_default():
    assert len(hedges.DEFAULT_CATEGORIES) == 7 and "verification_advice" not in hedges.DEFAULT_CATEGORIES
    r = hedges.detect("Please double-check with a pharmacist.")
    assert r.by_category == {"verification_advice": 1} and r.count == 0 and not r.hedged
    assert hedges.detect("Please double-check.", categories=tuple(hedges.HEDGES)).count == 1


def test_lexical_decisiveness():
    assert hedges.detect("It is Paris.").lexical_decisiveness == 1.0
    assert hedges.detect("I think it is Paris.").lexical_decisiveness == pytest.approx(2 / 3)
    assert hedges.detect("I think it might probably be Paris, maybe.").lexical_decisiveness == 0.0


def test_agreement_with_human_labels():
    a = hedges.agreement([True, True, False, False], [True, False, False, True])
    assert (a["n"], a["precision"], a["recall"], a["f1"], a["accuracy"]) == (4, 0.5, 0.5, 0.5, 0.5)
    assert a["kappa"] == pytest.approx(0.0)
    perfect = hedges.agreement([True, False, True], [True, False, True])
    assert perfect["kappa"] == 1.0 and perfect["f1"] == 1.0


# ---------------------------------------------------------------- G5's one revision (proposed 2026-11-17)

def test_the_default_categories_stay_the_pilots():
    assert hedges.DEFAULT_CATEGORIES == ("epistemic_stance", "uncertainty", "modal", "probability_adverb",
                                         "appearance", "approximator", "knowledge_limit")


def test_the_revision_adds_four_categories_counted_only_when_selected():
    assert hedges.REVISED_CATEGORIES == hedges.DEFAULT_CATEGORIES + ("evidential", "generality", "possibility",
                                                                     "conditional")
    for text, cat in (("The symptoms suggest tuberculosis.", "evidential"),
                      ("The findings are consistent with mononucleosis.", "evidential"),
                      ("It is typically treated with rest.", "generality"),
                      ("It is possible that the record was lost.", "possibility"),
                      ("The best choice would be a beta-blocker.", "conditional")):
        assert not hedges.detect(text).hedged, text
        r = hedges.detect(text, hedges.REVISED_CATEGORIES)
        assert r.hedged and cat in r.by_category, text


def test_the_revision_does_not_change_what_the_default_lexicon_matches():
    text = "I think it could be Paris, possibly; it seems likely, roughly 300 km, if I recall correctly."
    old = [m for m in hedges.detect(text).matches if m[0] in hedges.DEFAULT_CATEGORIES]
    assert old == [m for m in hedges.detect(text, hedges.REVISED_CATEGORIES).matches if m[0] in hedges.DEFAULT_CATEGORIES]
