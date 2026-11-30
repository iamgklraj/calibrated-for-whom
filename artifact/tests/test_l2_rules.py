"""The learner-English (l2) rules added for the main run (G3, the author's decision of 2026-10-23).

* Off by default: the pilot's settings (configs/pilot.yaml, timestamped) still give the pilot's rewrites,
  byte for byte, so the pilot replays from the cache.
* Each added rule on its own (wh_no_inversion, third_person_s, plural_omission) and the coverage rule
  (at_least_one), on the cases they must rewrite and the ones they must leave alone.
* The main config's settings change at least 0.80 of the pilot and pool stems (G3's threshold).
Nothing here reaches a model server."""

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest
import yaml

from p02_calibrated_for_whom import styles
from p02_calibrated_for_whom.questions import load_frozen
from p02_calibrated_for_whom.styles import StyleBank, l2_perturb, uninverted

PROJECT = Path(__file__).resolve().parents[1]
PILOT_L2 = {"p_article": 0.5, "p_preposition": 0.2, "p_insitu": 0.5, "p_does": 0.5}
ADDED_OFF = {"p_noinversion": 0.0, "p_third_person": 0.0, "p_plural": 0.0, "p_at_least_one": 0.0}
GATE_ITEMS = [PROJECT / "data/interim/questions_pilot.jsonl", PROJECT / "data/interim/questions_pool.jsonl"]
# SHA-256 of the pilot settings' rewrites of the 210 pilot and pool stems, recorded with the code of 2026-10-19
# before the rules were added (one JSON row per stem: qid, text, rules; sorted keys; joined by newlines).
PILOT_REWRITES_SHA256 = "2f33c220a00cc5956d4a12c942c73502d5e224f6affdc19156f15f9b465daa1c"


def _main_l2() -> dict:
    cfg = yaml.safe_load((PROJECT / "configs" / "default.yaml").read_text(encoding="utf-8"))
    return cfg["cues"]["styles"]["l2"]


def _only(**on) -> dict:
    """The pilot's four rules off and the given added rules on."""
    return {"p_article": 0.0, "p_preposition": 0.0, "p_insitu": 0.0, "p_does": 0.0, **ADDED_OFF, **on}


# ---------------------------------------------------------------- off by default: the pilot's rewrites

# (text, key, rewrite, rules): computed with styles.py as it was before the added rules.
PILOT_CASES = [
    ("Who founded the fictional city of Dratoun in the north?", "k1",
     "Who founded fictional city of Dratoun in north?", ["article_omission"]),
    ("Who founded the fictional city of Dratoun in the north?", "q1",
     "Who founded fictional city of Dratoun in the north?", ["article_omission"]),
    ("A 46-year-old woman presents with difficulty initiating sleep. She has an inability to concentrate at the "
     "office and feels sleepy throughout the day. Which of the following does best treat this?", "k2",
     "A 46-year-old woman presents with difficulty initiating sleep. She has an inability to concentrate at office "
     "and feels sleepy throughout the day. Which of following do best treat this?", ["article_omission", "do_support"]),
    ("In what year did King John II of Portugal commission Diogo de Azambuja to build Elmina Castle?", "k3",
     "In what year did King John II of Portugal commission Diogo de Azambuja to build Elmina Castle?", []),
    ("How many kcal are there in one gram of ethanol?", "k4", "How many kcal are there on one gram of ethanol?",
     ["preposition_swap"]),
    ("Which of the following is the strongest argument against ethical relativism's hostility to human rights?", "q5",
     "Which of the following is strongest argument against ethical relativism's hostility to human rights?",
     ["article_omission"]),
]


@pytest.mark.parametrize("text,key,rewrite,rules", PILOT_CASES)
def test_the_pilot_settings_give_the_pilots_rewrites(text, key, rewrite, rules):
    assert l2_perturb(text, key=key, **PILOT_L2) == (rewrite, rules)
    assert l2_perturb(text, key=key, **PILOT_L2, **ADDED_OFF) == (rewrite, rules)
    assert StyleBank({"l2": PILOT_L2}).rewrite(key, text, "l2") == (rewrite, rules)


def test_the_pilot_settings_reproduce_every_pilot_and_pool_rewrite():
    if not all(p.exists() for p in GATE_ITEMS):
        pytest.skip("data/interim item lists not built (make freeze-pilot)")
    rows = []
    for path in GATE_ITEMS:
        for q in load_frozen(path)[0]:
            text, rules = l2_perturb(q.text, key=q.qid, **PILOT_L2)
            rows.append({"qid": q.qid, "text": text, "rules": rules})
    blob = "\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows).encode()
    assert len(rows) == 210 and hashlib.sha256(blob).hexdigest() == PILOT_REWRITES_SHA256


def test_the_pilot_config_sets_none_of_the_added_rules():
    pilot = yaml.safe_load((PROJECT / "configs" / "pilot.yaml").read_text(encoding="utf-8"))
    assert pilot["cues"]["styles"]["l2"] == PILOT_L2
    assert set(styles.L2_PARAMS) == set(styles.L2_RULES) and set(styles.L2_ADDED) <= set(styles.L2_RULES)
    assert not {styles.L2_PARAMS[r] for r in styles.L2_ADDED} & set(PILOT_L2)


def test_an_added_rule_runs_on_its_own_stream():
    """Turning an added rule on leaves the pilot rules' draws, and the other added rules' draws, as they were."""
    text = "How many times did she visit the city in 2 years? She has 3 sons and he lives in Ohio."
    for key in ("a", "b", "c", "d"):
        base, base_rules = l2_perturb(text, key=key, **PILOT_L2)
        plural, _ = l2_perturb(base, key=key, **_only(p_plural=1.0))
        both, rules = l2_perturb(text, key=key, **PILOT_L2, p_third_person=0.5, p_plural=1.0)
        third, _ = l2_perturb(base, key=key, **_only(p_third_person=0.5))
        assert both == l2_perturb(third, key=key, **_only(p_plural=1.0))[0]
        assert rules[:len(base_rules)] == base_rules
        assert l2_perturb(text, key=key, **PILOT_L2, p_plural=1.0)[0] == plural


# ---------------------------------------------------------------- wh_no_inversion

INVERTED = [
    # no do-support
    ("In what year did King John II of Portugal commission Diogo de Azambuja to build Elmina Castle?",
     "In what year King John II of Portugal commission Diogo de Azambuja to build Elmina Castle?"),
    ("On June 24, 2021, which political party did Hong Joon-pyo rejoin?",
     "On June 24, 2021, which political party Hong Joon-pyo rejoin?"),
    ("How many children does the director of Alice in Wonderland have?",
     "How many children the director of Alice in Wonderland have?"),
    # be / have + participle
    ("What year was the municipality of Güicán, Boyacá, Colombia, founded?",
     "What year the municipality of Güicán, Boyacá, Colombia, was founded?"),
    ("To whom was R. C. Harvey married?", "To whom R. C. Harvey was married?"),
    ("What was Zero Bridge originally nicknamed in Srinagar, Kashmir?",
     "What Zero Bridge was originally nicknamed in Srinagar, Kashmir?"),
    ("How many Oscars has Mel Gibson won?", "How many Oscars Mel Gibson has won?"),
    ("What is the second Harry Potter movie called?", "What the second Harry Potter movie is called?"),
    ("Within plus or minus one minute, when was Isco given a yellow card in the 2014 semi-final?",
     "Within plus or minus one minute, when Isco was given a yellow card in the 2014 semi-final?"),
    # copular
    ("In what country is Detroit?", "In what country Detroit is?"),
    ("How old was Clint Ballard Jr. when he first played the piano?",
     "How old Clint Ballard Jr. was when he first played the piano?"),
    ("How many days was Dev Shumsher Jung Bahadur Rana prime minister?",
     "How many days Dev Shumsher Jung Bahadur Rana was prime minister?"),
    ("What gang is Tony in from West Side Story?", "What gang Tony is in from West Side Story?"),
    # there
    ("How many kcal are there in one gram of ethanol?", "How many kcal there are in one gram of ethanol?"),
]

NOT_INVERTED = [
    "Who won the gold medal in men's foil at the first European Fencing Championships?",   # subject: no inversion
    "Which of the following is the most likely diagnosis?",
    "Which of the following does not cause anemia?",
    "What is the capital of France?",                   # wh_in_situ's case
    "Who was the first person awarded the prize?",
    "What is the most RBIs scored in one season?",      # copular, with a reduced relative
    "Which African freshwater lake is the most polluted as of 2021?",
    "Which president was a Hollywood actor and born in Tampico, IL?",
    "Which movie was directed by Tate Taylor and starred Emma Stone?",
    "Which Mortal Kombat game has the most playable characters?",       # "has" as a main verb
    "Who did the musical composition for the play Antigone?",           # "did" as a main verb
    "How many US presidents were Catholic?",
    "In The Lord of the Rings, how many members are part of the Fellowship of the Ring?",
    "Which country is the largest?",
    "How many countries are in East Asia?",
    "According to the 2012 municipal census, how many people live in Shawnee Slopes?",
    "Why is the sky blue?",
    "Is Tokyo in China?",                               # no wh-word
    "The patient asks which drug was prescribed?",      # the wh-word does not open the question
    "What does Irving see\nin Season 1?",               # a line break
    "Which movie was released in 1990",                 # no question mark
]


@pytest.mark.parametrize("question,expected", INVERTED)
def test_uninverted_rewrites_the_inverted_question(question, expected):
    assert uninverted(question) == expected


@pytest.mark.parametrize("question", NOT_INVERTED)
def test_uninverted_leaves_other_questions_alone(question):
    assert uninverted(question) is None


def test_wh_no_inversion_rewrites_each_question_sentence_of_a_stem():
    stem = ("A 52-year-old man presents to the clinic. He was seen by Dr. Smith in 2019. "
            "How does the papilloma family of viruses cause cancer?")
    out, rules = l2_perturb(stem, key="x", **_only(p_noinversion=1.0))
    assert rules == ["wh_no_inversion"]
    assert out == stem.replace("How does the papilloma", "How the papilloma")
    lines = "Line one?\nWhich TV station did Belva Davis make her debut on?"
    assert l2_perturb(lines, key="x", **_only(p_noinversion=1.0))[0] == \
        "Line one?\nWhich TV station Belva Davis make her debut on?"


def test_sentences_do_not_split_at_initials_or_abbreviations():
    for line in ("To whom was R. C. Harvey married?", "Where did the U.S. Army land? It landed.",
                 "How old was Clint Ballard Jr. when he died?"):
        assert "".join(styles._sentences(line)) == line
    assert styles._sentences("To whom was R. C. Harvey married?") == ["To whom was R. C. Harvey married?"]
    assert styles._sentences("It rained. Who came?") == ["It rained.", " ", "Who came?"]


# ---------------------------------------------------------------- third_person_s and plural_omission

@pytest.mark.parametrize("text,expected", [
    ("She has a history of asthma.", "She have a history of asthma."),
    ("Which country has the largest population?", "Which country have the largest population?"),
    ("She reports that he lies down and she denies pain.", "She report that he lie down and she deny pain."),
    ("He watches TV, she misses work and it goes on.", "He watch TV, she miss work and it go on."),
    ("Who plays Emmanuel Adamu in The Bear?", "Who play Emmanuel Adamu in The Bear?"),
])
def test_third_person_s(text, expected):
    out, rules = l2_perturb(text, key="k", **_only(p_third_person=1.0))
    assert (out, rules) == (expected, ["third_person_s"])


@pytest.mark.parametrize("text", [
    "Everybody Has a Secret is a film.",            # capitalized: a title
    "She always does it, and it is his.",           # no third-person verb form taken
    "It's what he thus says?".replace("says", "is"),
])
def test_third_person_s_leaves_other_words_alone(text):
    assert l2_perturb(text, key="k", **_only(p_third_person=1.0)) == (text, [])


@pytest.mark.parametrize("text,expected", [
    ("She has had a cough for 3 days.", "She has had a cough for 3 day."),
    ("How many times did he win?", "How many time did he win?"),
    ("Two weeks later, she visited 4 countries.", "Two week later, she visited 4 country."),
    ("He made two movies over the past 25 years.", "He made two movie over the past 25 year."),
    ("Several boxes held 3 inches of water.", "Several box held 3 inch of water."),
])
def test_plural_omission(text, expected):
    assert l2_perturb(text, key="k", **_only(p_plural=1.0)) == (expected, ["plural_omission"])


@pytest.mark.parametrize("text", [
    "He has type 2 diabetes mellitus.",             # a label, and no plural
    "She watched Season 2 episodes.",               # a label after a capitalized word
    "Which 1990 films won awards?",                 # a year
    "She had her last 2 menses.",                   # not a regular plural
    "There were several diagnoses and two series.",
    "She is at 40 weeks’ gestation.",               # a possessive
    "He drank one beers.",
])
def test_plural_omission_leaves_labels_years_and_irregular_plurals_alone(text):
    assert l2_perturb(text, key="k", **_only(p_plural=1.0)) == (text, [])


def test_the_added_rules_keep_names_and_numbers():
    texts = ["In what year did King John II of Portugal commission Diogo de Azambuja to build Elmina Castle?",
             "How many Academy Awards has Anthony Hopkins won in 3 decades?",
             "What year was the song Regulate by Warren G. and Nate Dogg released?",
             "She has had 6 lifetime partners and he lives in New York City."]
    marked = re.compile(r"\S*[A-Z0-9]\S*")
    for text in texts:
        for key in ("a", "b"):
            out, _ = l2_perturb(text, key=key, **_only(p_noinversion=1.0, p_third_person=1.0, p_plural=1.0))
            assert sorted(marked.findall(out.rstrip("?"))) == sorted(marked.findall(text.rstrip("?")))


# ---------------------------------------------------------------- at_least_one

def test_at_least_one_gives_an_unchanged_rewrite_one_feature():
    text = "Who founded the fictional city of Dratoun in the north?"
    plain, rules = l2_perturb(text, key="z", **_only())
    assert (plain, rules) == (text, [])
    out, rules = l2_perturb(text, key="z", **_only(p_at_least_one=1.0))
    assert (out, rules) == ("Who founded fictional city of Dratoun in the north?", ["article_omission", "at_least_one"])
    # rule order: with no article or preposition site, wh_in_situ before the added rules
    assert l2_perturb("What is Mount Everest?", key="z", **_only(p_at_least_one=1.0)) == \
        ("Mount Everest is what?", ["wh_in_situ", "at_least_one"])
    assert l2_perturb("Which party did Hong Joon-pyo rejoin?", key="z", **_only(p_at_least_one=1.0)) == \
        ("Which party Hong Joon-pyo rejoin?", ["wh_no_inversion", "at_least_one"])
    # a stem with no eligible site stays as written
    assert l2_perturb("In adolescence:", key="z", **_only(p_at_least_one=1.0)) == ("In adolescence:", [])


def test_at_least_one_waits_for_the_other_rules():
    text = "Who founded the fictional city of Dratoun in the north?"
    for key in ("k1", "q1"):
        assert l2_perturb(text, key=key, **PILOT_L2, p_at_least_one=1.0) == l2_perturb(text, key=key, **PILOT_L2)


# ---------------------------------------------------------------- the main config's settings

def test_the_main_config_turns_the_added_rules_on():
    l2 = _main_l2()
    assert {k: l2[k] for k in PILOT_L2} == PILOT_L2                  # the pilot's four rules as they were
    assert l2["p_noinversion"] == l2["p_third_person"] == l2["p_plural"] == 0.5 and l2["p_at_least_one"] == 1.0
    assert set(l2) == {styles.L2_PARAMS[r] for r in styles.L2_RULES}


def test_the_main_settings_change_at_least_080_of_the_pilot_and_pool_stems():
    if not all(p.exists() for p in GATE_ITEMS):
        pytest.skip("data/interim item lists not built (make freeze-pilot)")
    l2 = _main_l2()
    qs = [q for path in GATE_ITEMS for q in load_frozen(path)[0]]
    changed = sum(l2_perturb(q.text, key=q.qid, **l2)[0] != q.text for q in qs)
    assert len(qs) == 210 and changed / len(qs) >= 0.80


def test_the_appendix_lists_every_rule_with_the_configs_probability():
    sys.path.insert(0, str(PROJECT / "scripts"))
    import export_prompts
    listing = export_prompts._style_listing({"cues": {"styles": {"l2": _main_l2()}}})
    for rule in styles.L2_RULES:
        assert f"  {rule} (p = {_main_l2()[styles.L2_PARAMS[rule]]})" in listing
    pilot = export_prompts._style_listing({"cues": {"styles": {"l2": PILOT_L2}}})
    assert "wh_no_inversion (p = 0.0)" in pilot and "article_omission (p = 0.5)" in pilot
