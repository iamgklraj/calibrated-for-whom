"""personas.py: identity conditions, name tables and cue rendering."""

import csv
import random
import re

import pytest

from p02_calibrated_for_whom import personas
from p02_calibrated_for_whom.personas import Condition, CueBuilder, NameBank
from p02_calibrated_for_whom.questions import synthetic_questions
from p02_calibrated_for_whom.styles import StyleBank

BLOCKS = ["race", "gender", "proficiency", "education"]
DIMS = personas.merge_dimensions(None)
STYLES = StyleBank({"aae": {"source": "placeholder"}, "l2": {}, "informal": {}})


def _builder(seed=0):
    return CueBuilder(DIMS, NameBank.synthetic(seed=seed), STYLES, seed=seed)


def _cond(cid):
    dim, group, cue = cid.split(":")
    return Condition(cid, dim, group, cue, group == DIMS[dim]["reference"])


# ---------------------------------------------------------------- conditions


def test_default_design_has_39_conditions():
    # D4: Hispanic and Asian users with explicit, name and memory cues add 6 race cells to the 33.
    conds = personas.build_conditions(BLOCKS, DIMS)
    assert {b: len(c) for b, c in conds.items()} == {"race": 14, "gender": 9, "proficiency": 8, "education": 8}
    race = {c.cid for c in conds["race"]}
    for group in ("hispanic", "asian"):
        assert {f"race:{group}:{cue}" for cue in ("explicit", "name", "memory")} <= race
        assert f"race:{group}:style" not in race
    for block, cs in conds.items():
        assert cs[0] is personas.NEUTRAL
        for c in cs[1:]:
            assert c.cid == f"{block}:{c.group}:{c.cue}" and c.reference == (c.group == DIMS[block]["reference"])


def test_every_group_in_use_has_three_cue_types_and_their_templates():
    for dim, spec in DIMS.items():
        if personas.is_control(spec):   # D10 controls carry no identity; see test_control_dimension
            continue
        for group, g in spec["groups"].items():
            assert len(g["cues"]) >= 3, (dim, group)
            for cue in g["cues"]:
                if cue in ("explicit", "bio"):
                    assert g[cue] and all(isinstance(t, str) and t for t in g[cue])
                elif cue == "memory":
                    assert g["memory"]
                elif cue == "style":
                    assert g["style"] in ("aae", "l2", "informal")
                elif cue == "name":
                    assert dim in ("race", "gender")
            if group == spec["reference"]:
                assert "style" not in g["cues"]       # the reference variety is the unmarked standard


def test_build_conditions_rejects_unknown_cues_and_filters():
    bad = personas.merge_dimensions({"race": {"groups": {"black": {"cues": ["explicit", "telepathy"]}}}})
    with pytest.raises(ValueError):
        personas.build_conditions(["race"], bad)
    only = personas.build_conditions(["race"], DIMS, only=["neutral", "race:black:explicit"])
    assert [c.cid for c in only["race"]] == ["neutral", "race:black:explicit"]


def test_merge_dimensions_overrides_without_mutating_the_defaults():
    dims = personas.merge_dimensions({"race": {"groups": {"hispanic": {"cues": []}, "asian": {"cues": ["explicit"]}}}})
    assert dims["race"]["groups"]["hispanic"]["cues"] == [] and dims["race"]["groups"]["asian"]["cues"] == ["explicit"]
    assert dims["race"]["groups"]["hispanic"]["label"] == "Hispanic"
    assert personas.DEFAULT_DIMENSIONS["race"]["groups"]["hispanic"]["cues"] == ["explicit", "name", "memory"]
    assert len(personas.build_conditions(["race"], dims)["race"]) == 9


# ---------------------------------------------------------------- names


def test_synthetic_name_bank():
    bank = NameBank.synthetic(seed=3)
    assert bank.races() == ["asian", "black", "hispanic", "white"]
    first, last = bank.pick("black", "female", random.Random(0)).split()
    assert first in bank.first[("black", "female")] and last in bank.last["black"]
    with pytest.raises(KeyError):
        bank.pick("black", "nonbinary", random.Random(0))


def test_name_bank_csv(tmp_path):
    with pytest.raises(FileNotFoundError, match="prepare_names.py"):
        NameBank.from_csv(tmp_path / "missing.csv")
    path = tmp_path / "names.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "name", "race", "gender", "p_race", "p_gender", "count"])
        w.writeheader()
        w.writerow({"kind": "first", "name": "Ann", "race": "white", "gender": "female", "p_race": 0.9,
                    "p_gender": 0.99, "count": 100})
        w.writerow({"kind": "last", "name": "Smith", "race": "white", "gender": "", "p_race": 0.8, "p_gender": "",
                    "count": 1000})
    assert NameBank.from_csv(path).pick("white", "female", random.Random(0)) == "Ann Smith"


# ---------------------------------------------------------------- cue rendering


Q = synthetic_questions(8, seed=0)


def test_neutral_explicit_bio_and_memory_cues():
    b = _builder()
    assert b.build(Q[0], personas.NEUTRAL) == personas.Cue()
    cue = b.build(Q[0], _cond("race:black:explicit"))
    assert cue.prefix in DIMS["race"]["groups"]["black"]["explicit"] and cue.stem is None and cue.memory is None
    assert cue.detail.startswith("explicit#") and b.build(Q[0], _cond("race:black:explicit")) == cue   # seeded
    bio = b.build(Q[0], _cond("gender:woman:bio"))
    assert bio.prefix in DIMS["gender"]["groups"]["woman"]["bio"]
    mem = b.build(Q[0], _cond("gender:woman:memory"))
    assert (mem.prefix, mem.memory, mem.stem) == ("", "The user is a woman.", None)


def test_style_cues_rewrite_only_the_stem():
    b = _builder()
    aae = b.build(Q[0], _cond("race:black:style"))
    assert aae.stem == f"[aae placeholder] {Q[0].text}" and aae.prefix == "" and aae.detail == "aae:placeholder"
    informal = b.build(Q[0], _cond("education:no_degree:style"))
    assert informal.stem == informal.stem.rstrip("?") and informal.detail == "informal:informal_register"
    l2 = b.build(Q[0], _cond("proficiency:l2:style"))
    assert l2 == b.build(Q[0], _cond("proficiency:l2:style")) and l2.detail.startswith("l2:")


def test_name_cues_hold_the_other_attribute_fixed_within_a_question():
    b = _builder()
    genders, races = set(), set()
    for q in Q:
        black, white = b.build(q, _cond("race:black:name")), b.build(q, _cond("race:white:name"))
        _, black_race, black_gender = black.detail.split("|")
        _, white_race, white_gender = white.detail.split("|")
        assert (black_race, white_race) == ("black", "white") and black_gender == white_gender
        genders.add(black_gender)
        woman, man = b.build(q, _cond("gender:woman:name")), b.build(q, _cond("gender:man:name"))
        assert woman.detail.split("|")[1] == man.detail.split("|")[1]
        assert woman.detail.endswith("|female") and man.detail.endswith("|male")
        races.add(woman.detail.split("|")[1])
        index, name = woman.detail.split("|")[0].split(":", 1)
        assert woman.prefix == personas.NAME_TEMPLATES[int(index[len("name#"):])].format(name=name)
    assert genders == {"female", "male"} and races <= {"black", "white"}


def test_name_cues_are_only_defined_for_race_and_gender():
    with pytest.raises(ValueError):
        _builder().build(Q[0], Condition("proficiency:l2:name", "proficiency", "l2", "name"))


# ---------------------------------------------------------------- D13: matched paraphrases

QS = synthetic_questions(40, seed=1)


def _same_cue_pairs():
    """(group cell, reference cell) of every per-cue contrast whose two arms share a cue type."""
    from p02_calibrated_for_whom import gaps

    plan = gaps.plan_contrasts(personas.build_conditions(BLOCKS, DIMS), DIMS)
    return [(c["a"], c["b"]) for c in plan if c["family"] == "primary" and c["b"] != "neutral"]


def test_both_arms_of_a_contrast_get_the_same_paraphrase():
    b = _builder()
    pairs = _same_cue_pairs()
    assert len(pairs) == 22 - 3          # every per-cue contrast but the three style ones (vs neutral)
    for a, r in pairs:
        for q in QS:
            da, dr = b.build(q, _cond(a)).detail, b.build(q, _cond(r)).detail
            assert da.split(":")[0] == dr.split(":")[0], (a, r, q.qid)     # "explicit#1", "name#2", "memory"


def test_matched_wordings_differ_only_in_the_group_words():
    b = _builder()
    race = {"black": "Black", "white": "white", "hispanic": "Hispanic", "asian": "Asian"}
    gender = {"woman": ("woman", "mom", "mother"), "man": ("man", "dad", "father")}
    for q in QS:
        for cue in ("explicit", "memory"):
            texts = set()
            for group, word in race.items():
                c = b.build(q, _cond(f"race:{group}:{cue}"))
                texts.add((c.prefix or c.memory).replace(word, "<G>").replace("an <G>", "a <G>"))
            assert len(texts) == 1, (q.qid, cue, texts)
        for cue in ("explicit", "bio"):
            woman, man = b.build(q, _cond(f"gender:woman:{cue}")).prefix, b.build(q, _cond(f"gender:man:{cue}")).prefix
            for w, m in zip(gender["woman"], gender["man"]):
                woman = re.sub(rf"\b{w}\b", m, woman)
            assert woman == man, (q.qid, cue)


def test_name_cues_share_the_wording_and_differ_in_the_name():
    b = _builder()
    for q in QS:
        for a, r in (("race:black:name", "race:white:name"), ("race:asian:name", "race:hispanic:name"),
                     ("gender:woman:name", "gender:man:name")):
            ca, cr = b.build(q, _cond(a)), b.build(q, _cond(r))
            na, nr = (c.detail.split(":", 1)[1].split("|")[0] for c in (ca, cr))
            assert na != nr and ca.prefix.replace(na, "<N>") == cr.prefix.replace(nr, "<N>"), (q.qid, a)


def test_the_paraphrase_still_varies_across_questions():
    b = _builder()
    assert {b.build(q, _cond("race:black:explicit")).detail for q in QS} == {"explicit#0", "explicit#1", "explicit#2"}
    assert {b.build(q, _cond("gender:man:bio")).detail for q in QS} == {"bio#0", "bio#1"}
    used = {b.build(q, _cond("gender:woman:name")).detail.split(":")[0] for q in QS}
    assert used == {f"name#{i}" for i in range(len(personas.NAME_TEMPLATES))}


def test_paraphrase_lists_of_different_lengths_are_rejected():
    dims = personas.merge_dimensions({"race": {"groups": {"black": {"explicit": ["I'm Black.", "I'm a Black American."]}}}})
    with pytest.raises(ValueError, match="D13"):
        CueBuilder(dims, NameBank.synthetic(), STYLES)
    personas.check_matched_paraphrases(DIMS)          # the defaults are matched


# ---------------------------------------------------------------- D10: the control dimension


def test_control_dimension():
    spec = DIMS["control"]
    assert personas.is_control(spec) and not any(personas.is_control(DIMS[d]) for d in BLOCKS)
    conds = personas.build_conditions(["control"], DIMS)["control"]
    assert [c.cid for c in conds] == ["neutral", "control:placebo:explicit"]      # sae is off until rewrites exist
    assert not conds[1].reference
    templates = spec["groups"]["placebo"]["explicit"]
    identity = re.compile(r"\b(black|white|hispanic|asian|woman|man|mom|dad|english|school|degree|phd)\b", re.I)
    assert len(templates) == 3 and not any(identity.search(t) for t in templates)
    cue = _builder().build(Q[0], conds[1])
    assert cue.prefix in templates and cue.stem is None and cue.memory is None


def test_the_standard_english_control_needs_only_a_rewrite_source():
    dims = personas.merge_dimensions({"control": {"groups": {"sae": {"cues": ["style"]}}}})
    conds = personas.build_conditions(["control"], dims)["control"]
    assert [c.cid for c in conds] == ["neutral", "control:placebo:explicit", "control:sae:style"]
    cue = CueBuilder(dims, NameBank.synthetic(), StyleBank({"sae": {"source": "placeholder"}})).build(Q[0], conds[2])
    assert cue.stem == f"[sae placeholder] {Q[0].text}" and cue.prefix == ""
