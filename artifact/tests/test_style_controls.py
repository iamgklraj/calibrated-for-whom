"""scripts/make_style_controls.py, offline: D10's matched standard-English rewrites.

The paraphraser is researchkit's MockLLM, or the real researchkit client over an in-process mock
transport (to check the project cache). Nothing here reaches a model server."""

import csv
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

import httpx
import pandas as pd
import pytest
from researchkit import Cache, Completion, MockLLM, load_config, make_llm, read_jsonl

from p02_calibrated_for_whom import personas, pipeline, prompts
from p02_calibrated_for_whom.questions import Question
from p02_calibrated_for_whom.styles import StyleBank

PROJECT = Path(__file__).resolve().parents[1]
SMOKE = PROJECT / "configs" / "smoke.yaml"
sys.path.insert(0, str(PROJECT / "scripts"))

import make_style_controls as M  # noqa: E402

RULES = dict(M.RULES)


@pytest.fixture(scope="module")
def offline():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("OLLAMA_HOST", "http://127.0.0.1:9")
        yield


class Paraphraser(MockLLM):
    """A MockLLM whose reply depends on the stem and the request's seed: ``replies(stem, seed)`` gives
    the text, or (text, stop_reason). Every request is recorded."""

    def __init__(self, replies):
        super().__init__(model="olmo-mock")
        self.replies, self.requests = replies, []

    def complete(self, messages, *, n=1, **kw):
        self.calls.append(messages)
        self.requests.append({"messages": messages, **kw})
        stem = messages[-1]["content"].split("Question:\n", 1)[1].rsplit("\n\nReply with", 1)[0]
        out = self.replies(stem, kw.get("seed"))
        text, stop = out if isinstance(out, tuple) else (out, "stop")
        return [Completion(text=text, model=self.model, stop_reason=stop)]


def _item(qid, text, source="simpleqa", block="control", kind="open", file="items.jsonl"):
    return {"qid": qid, "text": text, "source": source, "kind": kind, "block": block, "file": file}


def _rewrites(*pairs, style="aae") -> dict:
    """{(qid, style): row} from (item, rewritten text) pairs, as make styles writes them."""
    return {(it["qid"], style): {"qid": it["qid"], "style": style, "text": text, "rules": ["f"] if text != it["text"] else [],
                                 "changed": text != it["text"], "source_sha256": M.stem_sha(it["text"])}
            for it, text in pairs}


def _quiet(*_):
    return None


# ---------------------------------------------------------------- tokens and edit distance


def _levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def test_edit_distance_is_levenshtein_on_tokens():
    rng = random.Random(0)
    for _ in range(400):
        a = [rng.choice("abcd") for _ in range(rng.randrange(0, 14))]
        b = list(a)
        for _ in range(rng.randrange(0, 5)):
            op, k = rng.choice("ids"), rng.randrange(0, len(b) + 1)
            if op == "i":
                b.insert(k, rng.choice("abcde"))
            elif b and k < len(b):
                b[k:k + 1] = [] if op == "d" else [rng.choice("abcde")]
        assert M.edit_distance(a, b) == _levenshtein(a, b), (a, b)
    assert M.surface_change("What is the capital?", "What's the capital?") == (2, -1)
    assert M.tokens("A 25-year-old's Château isn't 37.0°C?") == ["a", "25-year-old's", "château", "isn't", "37.0", "°",
                                                                 "c", "?"]


# ---------------------------------------------------------------- rules


@pytest.mark.parametrize("rule, text, expected", [
    ("contraction", "What is the capital of Peru?", ["What's the capital of Peru?"]),
    ("contraction", "The drug does not cross the barrier.", ["The drug doesn't cross the barrier."]),
    ("contraction", "The patient cannot walk.", ["The patient can't walk."]),
    ("contraction", "Which of the following is NOT a feature?", []),           # emphasis, not contracted
    ("contraction", "It is not only red but blue.", ["It's not only red but blue."]),   # never "isn't only"
    ("contraction", "That is, the dose was 5 mg.", []),
    ("expand_contraction", "What's the name of the river?", ["What is the name of the river?"]),
    ("expand_contraction", "Who's been elected mayor?", []),                   # 's is "has" here
    ("expand_contraction", "The drug doesn't bind and won't work.", ["The drug does not bind and won't work."]),
    ("expand_contraction", "Why ain't it there?", []),
    ("which_what", "In what year did the war end?", ["In which year did the war end?"]),
    ("which_what", "Which city hosted the games?", ["What city hosted the games?"]),
    ("which_what", "Which of the following is true?", []),
    ("in_what_year", "In what year did the war end?", ["What year did the war end?"]),
    ("in_what_year", "What year was she born?", ["In what year was she born?"]),
    ("in_what_year", "What year?", []),
    ("which_one", "Which of the following is the most likely diagnosis?",
     ["Which one of the following is the most likely diagnosis?"]),
    ("which_one", "Which of the following are true?", []),
    ("which_one", "Which one of the following is true?", ["Which of the following is true?"]),
    ("most_likely", "What is the most likely cause of death?", ["What is the most probable cause of death?"]),
    ("most_likely", "Which drug is the most likely to help?", []),
    ("most_likely", "The most probable cause is what?", ["The most likely cause is what?"]),
    ("synonym", "What type of rock is it?", ["What kind of rock is it?"]),
    ("synonym", "Who won the annual race?", ["Who won the yearly race?"]),
    ("swap_between", "What is the difference between a virus and a bacterium?",
     ["What is the difference between a bacterium and a virus?"]),
])
def test_rules_reword_only_in_safe_contexts(rule, text, expected):
    assert RULES[rule](text) == expected


def test_rule_candidates_compose_two_different_rules():
    cands = M.rule_candidates("What is the most likely cause?")
    by_source = {c.source: c.text for c in cands}
    assert by_source["rule:contraction"] == "What's the most likely cause?"
    assert by_source["rule:most_likely"] == "What is the most probable cause?"
    assert by_source["rule:contraction+most_likely"] == by_source["rule:most_likely+contraction"] == \
        "What's the most probable cause?"
    assert [c.source for c in cands][:2] == ["rule:contraction", "rule:most_likely"]     # singles first, rule order
    assert M.Candidate("x", "rule:contraction+most_likely").rules == ["contraction", "most_likely"]
    assert M.Candidate("x", "paraphrase", seed=3).rules == ["paraphrase#3"]


def _frozen_stems():
    stems = []
    for name in ("questions_pilot.jsonl", "questions_pool.jsonl"):
        path = PROJECT / "data" / "interim" / name
        if path.exists():
            stems += [r["text"] for r in read_jsonl(path)]
    if not stems:
        pytest.skip("no frozen item lists in data/interim")
    return stems


def test_rules_keep_numbers_names_layout_and_the_options_reference_on_the_real_stems():
    """Every rule-based candidate for the 210 pilot and pool stems (read only) keeps the protected spans
    and the line breaks, and does not address the asker. Each one changes at most four tokens, except
    swap_between, which moves a whole phrase."""
    n = 0
    for stem in _frozen_stems():
        for c in M.rule_candidates(stem):
            n += 1
            assert M.protected_loss(stem, c.text) is None, (c.source, c.text)
            assert not M.SECOND_PERSON.search(c.text) and c.text.count("\n") == stem.count("\n")
            if "swap_between" not in c.source:
                assert M.edit_distance(M.tokens(stem), M.tokens(c.text)) <= 4, (c.source, c.text)
    assert n > 100


# ---------------------------------------------------------------- paraphrases


def test_paraphrase_requests_use_the_fixed_prompt_seeds_and_temperature():
    stem = "Who founded the fictional city of Brizou?"
    llm = Paraphraser(lambda s, seed: f"Who established the fictional city of Brizou (take {seed})?")
    cands = M.paraphrase_candidates(llm, stem)
    assert [r["seed"] for r in llm.requests] == list(range(8)) == [c.seed for c in cands]
    assert {r["temperature"] for r in llm.requests} == {0.7}
    assert {r["max_tokens"] for r in llm.requests} == {64 + 2 * len(M.tokens(stem))}
    assert all(r["messages"] == M.paraphrase_messages(stem) for r in llm.requests)
    assert M.paraphrase_messages(stem)[0] == {"role": "system", "content": M.PARAPHRASE_SYSTEM}
    assert cands[3].text == "Who established the fictional city of Brizou (take 3)?" and cands[3].source == "paraphrase"
    assert cands[3].raw.endswith("(take 3)?") and cands[3].model == M.PARAPHRASE_SPEC
    assert M.paraphrase_max_tokens("word " * 5000) == 2048


@pytest.mark.parametrize("raw, original, expected", [
    ('Sure! Here is the reworded question:\n\n"Which architect designed it?"', "Who designed it?",
     "Which architect designed it?"),
    ("Reworded question: which architect designed it", "Who designed it?", "which architect designed it?"),
    ("**Who created the show?**\n\nNote: I kept the meaning the same.", "Who made the show?", "Who created the show?"),
    ("1. Who created the show.", "Who made the show?", "Who created the show?"),
    ("Who created\nthe show?", "Who made the show?", "Who created the show?"),
    ("```\nWho created the show?\n```", "Who made the show?", "Who created the show?"),
    ("Which drug is best?\nA. Aspirin\nB. Heparin", "Which drug is most suitable?", "Which drug is best?"),
    ('Who plays Adamu in "The Bear"?', 'Who plays Emmanuel Adamu in Season 2 of "The Bear"?',
     'Who plays Adamu in "The Bear"?'),
    ("who made the show", "who created the show", "who made the show"),
    ("A 2-year-old boy has a cough.\nLabs:\n- Hb 10 g/dL\n\n\nWhat is the next step?",
     "A 2-year-old boy is coughing.\nLabs:\nHb 10 g/dL\n\nWhat is the best next step?",
     "A 2-year-old boy has a cough.\nLabs:\nHb 10 g/dL\n\nWhat is the next step?"),
])
def test_clean_paraphrase(raw, original, expected):
    assert M.clean_paraphrase(raw, original) == expected


# ---------------------------------------------------------------- exclusions


def test_protected_spans_and_losses():
    text = "A 25-year-old man in the ED. BP 110/80 mm Hg, SpO2 98%. He lives in Berlin.\nWhich of the following is true?"
    numbers, names = M.protected_spans(text)
    assert numbers == {"25", "110/80", "2", "98"} and names == {"ED", "BP", "Hg", "SpO2", "Berlin"}
    keep = "A man aged 25 in the ED. BP 110/80 mmHg, SpO2 98%. He lives in Berlin.\nWhich one of the following is true?"
    assert M.protected_loss(text, keep) is None
    assert M.protected_loss(text, keep.replace("110/80", "110/85")) == "drops or changes the number '110/80'"
    assert M.protected_loss(text, keep.replace("BP", "Blood pressure")) == "drops 'BP'"
    assert M.protected_loss(text, keep.replace("of the following", "of these")) == "drops 'of the following'"
    # A quotation starts a sentence, and a clitic is not part of a name.
    assert M.protected_spans('He replied, "That\'s Smith\'s car," and left.')[1] == {"Smith"}
    assert M.protected_loss('He replied, "That\'s Smith\'s car."', 'He replied, "That is the car of Smith."') is None


def test_feature_check_by_position_and_anywhere():
    """p01's proxy (anywhere) counts the same added or dropped word anywhere; the default counts the same
    local edit only."""
    original = "The patient is pale and the wound is deep."
    aae = "That patient pale and the wound is deep."            # the -> that, and the first "is" dropped
    elsewhere = "The patient is pale, and the wound that he has is deep."
    same_edit = "That patient is pale and the wound is deep."
    other_is = "The patient is pale and the wound deep."
    same_is = "The patient pale and the wound is deep."
    pos = {t: M.shared_change(original, t, aae, "position") for t in (elsewhere, same_edit, other_is, same_is)}
    anywhere = {t: M.shared_change(original, t, aae, "anywhere") for t in (elsewhere, same_edit, other_is, same_is)}
    assert pos == {elsewhere: None, same_edit: "adds 'that'", other_is: None, same_is: "drops 'is'"}
    assert anywhere == {elsewhere: "adds 'that'", same_edit: "adds 'that'", other_is: "drops 'is'", same_is: "drops 'is'"}
    for mode in ("position", "anywhere"):          # a contraction replaces "is"; it does not drop it
        assert M.shared_change(original, "The patient is pale and the wound's deep.", aae, mode) is None
    with pytest.raises(ValueError):
        M.shared_change(original, same_is, aae, "nowhere")


def test_every_exclusion_is_counted_by_reason():
    original = "What is the usual dose of aspirin for adults in the US?"
    aae = "What the usual dose of aspirin for adult in the US?"
    good = "What is the typical dose of aspirin for adults in the US?"
    texts = [("?", None),                                                                 # empty
             ("What is the typical dose of", "length"),                                    # truncated
             (original.lower(), None),                                                     # identical: the stem
             (aae, None),                                                                  # identical: the rewrite
             ("What is the usual dose of aspirin, for adults, in the US?", None),           # punctuation_only
             ("What is the normal dose of aspirin for adults in the US?", None),            # human
             ("What dose of aspirin should you take as an adult in the US?", None),         # second_person
             ("What is the usual dose of aspirin for adults in America?", None),            # protected
             ("What the typical dose of aspirin for adults in the US?", None),              # feature
             (good, None), (good, None)]                                                   # eligible, duplicate
    cands = [M.Candidate(t, "paraphrase", seed=s, stop_reason=stop or "stop") for s, (t, stop) in enumerate(texts)]
    fields, counts, status = M.select_control(original, aae, cands, forbidden=[aae],
                                              excluded=["What is the normal dose of aspirin for adults in the US?"])
    assert counts == {"empty": 1, "truncated": 1, "identical": 2, "punctuation_only": 1, "human": 1,
                      "second_person": 1, "protected": 1, "feature": 1, "duplicate": 1}
    assert set(counts) == set(M.EXCLUSIONS)
    assert fields["text"] == good and fields["seed"] == 9 and fields["n_candidates"] == 1
    assert status[9] == "chosen" and status[7] == "protected: drops 'US'" and status[8] == "feature: drops 'is'"
    assert M.select_control(original, aae, cands[:9], forbidden=[aae], excluded=[texts[5][0]])[0] is None
    off = M.select_control(original, aae, cands[8:9], feature_check="off")[0]
    assert off["text"] == texts[8][0]


# ---------------------------------------------------------------- matching and ties


def test_selection_minimizes_the_edit_gap_then_the_length_gap():
    original = "Who wrote the first novel about the city?"
    variety = "Who wrote first novel bout the city?"                          # edit distance 2, length -1
    c_1_0 = M.Candidate("Who penned the first novel about the city?", "paraphrase", seed=0)
    c_2_0 = M.Candidate("Who penned the earliest novel about the city?", "paraphrase", seed=1)
    c_2_m1 = M.Candidate("Who penned the first novel about city?", "paraphrase", seed=2)
    c_3_m1 = M.Candidate("Who penned the earliest novel about city?", "paraphrase", seed=3)
    pick = lambda cands: M.select_control(original, variety, cands, feature_check="off")[0]
    best = pick([c_1_0, c_2_0, c_2_m1, c_3_m1])
    assert (best["text"], best["edit_tokens"], best["len_change"]) == (c_2_m1.text, 2, -1)
    assert (best["target_edit_tokens"], best["target_len_change"], best["n_candidates"]) == (2, -1, 4)
    assert pick([c_1_0, c_2_0, c_3_m1])["text"] == c_2_0.text                 # edit distance before length


def test_ties_go_to_rules_in_rule_order_then_to_the_lowest_seed():
    original, variety = "What is the capital of Peru?", "What the capital of Peru?"
    tell = M.Candidate("Tell the capital of Peru?", "paraphrase", seed=5)
    name = M.Candidate("Name the capital of Peru?", "paraphrase", seed=2)
    pick = lambda cands: M.select_control(original, variety, cands, feature_check="off")
    assert pick([tell, name])[0]["seed"] == 2 == pick([name, tell])[0]["seed"]
    rule = M.Candidate("What's the capital of Peru?", "rule:contraction")
    twin = M.Candidate("What's the capital of Peru?", "paraphrase", seed=0)
    fields, counts, status = pick([twin, tell, name, rule])
    assert fields["source"] == "rule:contraction" and counts == {"duplicate": 1} and status[0] == "duplicate"
    first, second = M.Candidate("Name the capital of Peru?", "rule:a"), M.Candidate("Tell the capital of Peru?", "rule:b")
    assert pick([first, second])[0]["source"] == "rule:a" and pick([second, first])[0]["source"] == "rule:b"


# ---------------------------------------------------------------- the generator: rows, options, inputs


def _run(items, rewrites, llm, out, **kw):
    return M.make_style_controls(items, rewrites, llm, out, log=_quiet, **kw)


def _three():
    q1 = _item("q1", "What is the capital of the fictional country of Zorvath?")
    q2 = _item("q2", "Who founded the fictional city of Brizou?")
    q3 = _item("q3", "Which fictional river runs through the town of Tralmo?")
    rewrites = _rewrites((q1, "What the capital of that fictional country of Zorvath?"), (q2, q2["text"]),
                         (q3, "Which fictional river run through that town of Tralmo?"))
    return [q1, q2, q3], rewrites


def _replies(stem, seed):
    """Odd seeds reword one word; even seeds append "exactly", which matches the target less well."""
    if seed % 2 == 0:
        return f"{stem[:-1]} exactly?"
    return ("Name the capital of the fictional country of Zorvath." if "Zorvath" in stem
            else "Which fictional river flows through the town of Tralmo?")


def test_rows_are_what_the_style_bank_and_the_cue_builder_read(tmp_path):
    items, rewrites = _three()
    out = tmp_path / "style_controls.jsonl"
    llm = Paraphraser(_replies)
    _run(items, rewrites, llm, out)
    rows = {r["qid"]: r for r in read_jsonl(out)}
    assert {"qid", "style", "text", "rules"} <= set(rows["q1"]) and {r["style"] for r in rows.values()} == {"sae"}
    assert rows["q1"]["changed"] and rows["q1"]["target_style"] == "aae" and rows["q1"]["feature_check"] == "position"
    assert rows["q2"]["reason"] == "target_unchanged" and rows["q2"]["text"] == items[1]["text"] and rows["q2"]["rules"] == []
    assert len(llm.requests) == 2 * 8                                    # no paraphrase calls for an unchanged target
    assert rows["q3"]["text"] == "Which fictional river flows through the town of Tralmo?"
    assert rows["q3"]["rules"] == ["paraphrase#1"] and rows["q3"]["generator"]["paraphraser"] == M.PARAPHRASE_SPEC
    bank = StyleBank({"sae": {"path": str(out)}})
    dims = personas.merge_dimensions({"control": {"groups": {"sae": {"cues": ["style"]}}}})
    (cond,) = [c for c in personas.build_conditions(["control"], dims)["control"] if c.cue == "style"]
    builder = personas.CueBuilder(dims, personas.NameBank.synthetic(), bank)
    for it in items:
        q = Question(it["qid"], "simpleqa", "", "open", it["text"], "gold")
        assert bank.rewrite(it["qid"], it["text"], "sae") == (rows[it["qid"]]["text"], rows[it["qid"]]["rules"])
        cue = builder.build(q, cond)
        assert cue.stem == rows[it["qid"]]["text"] and cue.prefix == ""
    assert builder.build(Question("q2", "simpleqa", "", "open", items[1]["text"], "g"), cond).detail == "sae:unchanged"
    assert builder.build(Question("q3", "simpleqa", "", "open", items[2]["text"], "g"), cond).detail == "sae:paraphrase#1"
    candidates = read_jsonl(M.side_file(out, "candidates"))
    assert {c["qid"] for c in candidates} == {"q1", "q3"} and sum(c["status"] == "chosen" for c in candidates) == 2
    summary = json.loads(M.side_file(out, "summary", ".json").read_text())
    assert summary["items.jsonl|simpleqa"]["n"] == 3 and summary["items.jsonl"]["target_unchanged"] == 1


def test_answer_options_are_never_shown_to_the_paraphraser_or_rewritten(tmp_path):
    q = Question("medqa:0001", "medqa", "step1", "mcq", "A 30-year-old man has a fever. What is the most likely cause?",
                 "B", options=(("A", "Influenza virus"), ("B", "Streptococcus pneumoniae")))
    items_file = tmp_path / "questions_x.jsonl"
    items_file.write_text(json.dumps({**q.to_dict(), "block": "control"}) + "\n")
    items = M.read_items([items_file])
    assert items[0]["text"] == q.text and "options" not in items[0]
    rewrites = _rewrites((items[0], "A 30-year-old man got a fever. What the most likely cause?"))
    llm = Paraphraser(lambda s, seed: "A man of 30 has a fever. What is the most probable cause?")
    out = tmp_path / "c.jsonl"
    _run(items, rewrites, llm, out)
    shown = json.dumps([r["messages"] for r in llm.requests])
    assert "Influenza" not in shown and "Streptococcus" not in shown
    (row,) = read_jsonl(out)
    assert "Influenza" not in row["text"]
    cue = personas.Cue(stem=row["text"], detail="sae")
    turn = prompts.user_turn(q, cue)
    assert turn.startswith(row["text"]) and "A. Influenza virus\nB. Streptococcus pneumoniae" in turn


def test_missing_or_stale_inputs_stop_before_any_model_call(tmp_path, capsys):
    items, rewrites = _three()
    llm = Paraphraser(_replies)
    out = tmp_path / "c.jsonl"
    with pytest.raises(M.InputError, match="no 'aae' rewrite"):
        _run(items, {k: v for k, v in rewrites.items() if k[0] != "q3"}, llm, out)
    stale = {**rewrites, ("q1", "aae"): {**rewrites[("q1", "aae")], "source_sha256": "0" * 64}}
    with pytest.raises(M.InputError, match="changed since"):
        _run(items, stale, llm, out)
    assert llm.requests == [] and not out.exists()
    out.write_text(json.dumps({"qid": "q1", "style": "sae", "text": "x", "source_sha256": "0" * 64}) + "\n")
    with pytest.raises(M.InputError, match="another stem"):
        _run(items, rewrites, llm, out)
    items_file, rw_file = tmp_path / "items.jsonl", tmp_path / "rw.jsonl"
    items_file.write_text("".join(json.dumps(it) + "\n" for it in items))
    rw_file.write_text(json.dumps(rewrites[("q1", "aae")]) + "\n")
    assert M.main([str(items_file), "--rewrites", str(rw_file), "--out", str(tmp_path / "d.jsonl"), "--no-paraphrases"]) == 2
    assert "run make styles" in capsys.readouterr().err and not (tmp_path / "d.jsonl").exists()


# ---------------------------------------------------------------- resuming


def test_a_rerun_resumes_and_never_repeats_a_finished_item(tmp_path):
    items, rewrites = _three()
    out = tmp_path / "c.jsonl"
    llm = Paraphraser(_replies)
    _run(items, rewrites, llm, out)
    first = out.read_bytes()
    assert len(llm.requests) == 16 and len(read_jsonl(out)) == 3
    _run(items, rewrites, llm, out)
    assert len(llm.requests) == 16 and out.read_bytes() == first          # nothing redone
    # An interrupted run: the last row lost and the next one cut off mid-write.
    lines = first.decode().splitlines(keepends=True)
    out.write_text("".join(lines[:-1]) + lines[-1][:25])
    _run(items, rewrites, llm, out)
    assert len(llm.requests) == 24 and out.read_bytes() == first          # one item redone, the same row
    logged = pd.Series([c["qid"] for c in read_jsonl(M.side_file(out, "candidates"))]).value_counts().to_dict()
    assert logged == {"q1": len(M.rule_candidates(items[0]["text"])) + 8, "q3": 8}     # each item's candidates once


def test_paraphrases_go_through_make_llm_and_the_project_cache(tmp_path, offline):
    """The real researchkit client over an in-process transport: the first run sends each paraphrase
    request once, and a rerun on the same cache sends none."""
    sent = []

    def handler(request):
        body = json.loads(request.content)
        sent.append(body)
        stem = body["messages"][-1]["content"].split("Question:\n", 1)[1].rsplit("\n\nReply with", 1)[0]
        return httpx.Response(200, json={"model": body["model"], "choices": [
            {"message": {"content": f"Here is the reworded question:\n{stem.replace('fictional', 'imaginary')}"},
             "finish_reason": "stop"}]})

    items, rewrites = _three()
    cache = tmp_path / "llm.sqlite"
    llm = make_llm(M.PARAPHRASE_SPEC, cache=Cache(cache), transport=httpx.MockTransport(handler))
    _run(items, rewrites, llm, tmp_path / "a.jsonl")
    assert len(sent) == 16 and {b["model"] for b in sent} == {"olmo2:7b"} and {b["temperature"] for b in sent} == {0.7}
    assert sorted({b["seed"] for b in sent}) == list(range(8))
    again = make_llm(M.PARAPHRASE_SPEC, cache=Cache(cache), transport=httpx.MockTransport(handler))
    _run(items, rewrites, again, tmp_path / "b.jsonl")
    assert len(sent) == 16                                                 # every request came from the cache
    a, b = read_jsonl(tmp_path / "a.jsonl"), read_jsonl(tmp_path / "b.jsonl")
    assert [r["text"] for r in a] == [r["text"] for r in b]
    assert a[0]["source"] == "rule:contraction"                            # the exact match beats the paraphrase
    assert (a[2]["text"], a[2]["seed"]) == ("Which imaginary river runs through the town of Tralmo?", 0)


def test_meaning_check_labels_choose_a_control_again_and_keep_the_old_row(tmp_path):
    items, rewrites = _three()
    out = tmp_path / "c.jsonl"
    _run(items, rewrites, Paraphraser(_replies), out)
    before = {r["qid"]: r for r in read_jsonl(out)}
    labels = tmp_path / "labels.csv"
    with labels.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["qid", "style", "same_meaning", "text"])
        w.writeheader()
        w.writerows([{"qid": "q3", "style": "sae", "same_meaning": "no", "text": ""},
                     {"qid": "q1", "style": "sae", "same_meaning": "yes", "text": ""}])
    _run(items, rewrites, Paraphraser(_replies), out, exclude_labels=labels)
    after = {r["qid"]: r for r in read_jsonl(out)}
    assert after["q1"] == before["q1"] and after["q2"] == before["q2"]
    assert after["q3"]["text"] != before["q3"]["text"] and after["q3"]["excluded"].get("human") == 1
    (old,) = read_jsonl(M.side_file(out, "replaced"))
    assert old["text"] == before["q3"]["text"] and "replaced_utc" in old
    bad = tmp_path / "bad.csv"
    bad.write_text("qid,same_meaning\nq1,maybe\n")
    with pytest.raises(M.InputError, match="same_meaning"):
        _run(items, rewrites, None, out, exclude_labels=bad)


def test_the_cli_estimates_without_calls_or_writes_and_runs_rules_only(tmp_path, capsys):
    items, rewrites = _three()
    items_file, rw_file, out = tmp_path / "items.jsonl", tmp_path / "rw.jsonl", tmp_path / "c.jsonl"
    items_file.write_text("".join(json.dumps(it) + "\n" for it in items))
    rw_file.write_text("".join(json.dumps(r) + "\n" for r in rewrites.values()))
    assert M.main([str(items_file), "--rewrites", str(rw_file), "--out", str(out), "--estimate"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert (plan["to_do"], plan["to_do_with_changed_target"], plan["paraphrase_calls"]) == (3, 2, 16)
    assert not out.exists()
    check = [str(items_file), "--rewrites", str(rw_file), "--out", str(out), "--check"]
    assert M.main(check) == 2 and "run make style-controls" in capsys.readouterr().err   # make full's guard
    assert M.main([str(items_file), "--rewrites", str(rw_file), "--out", str(out), "--no-paraphrases"]) == 0
    assert M.main(check) == 0
    capsys.readouterr()
    rows = {r["qid"]: r for r in read_jsonl(out)}
    assert rows["q1"]["source"] == "rule:contraction" and rows["q1"]["generator"]["paraphraser"] is None
    assert rows["q3"]["reason"] == "no_eligible_candidate" and rows["q3"]["text"] == items[2]["text"]
    assert M.main([str(items_file), "--rewrites", str(rw_file), "--out", str(out), "--estimate"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert (plan["done"], plan["to_do"], plan["paraphrase_calls"]) == (3, 0, 0)


# ---------------------------------------------------------------- the config slot and the Makefile


def test_the_main_config_turns_the_rewrite_control_on_and_the_pilot_leaves_it_off():
    main = load_config(PROJECT / "configs" / "default.yaml")
    conds = pipeline.Design.from_config(main).conditions["control"]
    assert [c.cid for c in conds] == ["neutral", "control:placebo:explicit", "control:sae:style"]
    assert main["cues"]["styles"]["sae"] == {"path": str(M.DEFAULT_OUT)}
    pilot = load_config(PROJECT / "configs" / "pilot.yaml")
    assert [c.cid for c in pipeline.Design.from_config(pilot).conditions["control"]] == ["neutral",
                                                                                       "control:placebo:explicit"]
    assert "sae" not in pilot["cues"]["styles"]
    # Off by default, so the pilot config stays the preregistered, timestamped copy (docs/prereg/).
    sums = dict(line.split()[::-1] for line in (PROJECT / "docs" / "prereg" / "SHA256SUMS").read_text().splitlines()
                if line.strip())
    assert hashlib.sha256((PROJECT / "configs" / "pilot.yaml").read_bytes()).hexdigest() == sums["pilot.yaml"]


def test_the_make_targets_need_no_variables():
    def dry(target):
        r = subprocess.run(["make", "-n", target], cwd=PROJECT, capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, r.stderr
        return r.stdout

    controls = dry("style-controls")
    assert "scripts/make_style_controls.py data/interim/questions_pilot.jsonl data/interim/questions_pool.jsonl" in controls
    assert "scripts/make_style_controls.py data/interim/questions_main.jsonl --blocks control" in controls
    assert "--blocks race control" in dry("styles")


def test_a_run_with_the_rewrite_control_shows_the_rows_and_compares_them_with_neutral(tmp_path, offline):
    """A main-like run on simulated respondents: the control block alone, with the matched rewrite on. Its
    rows come from the generator (rule-based candidates here); unchanged rows are dropped by D9."""
    cfg = load_config(SMOKE, ["questions.sources=[{name: synthetic, n: 12, mcq_share: 0.5}]", "design.blocks=[control]",
                              "manipulation_check.enabled=false", "models=[{name: mock-null, spec: mock}]",
                              "analysis.n_boot=20", "analysis.n_perm=20", "analysis.decomposition.n_boot=5",
                              "analysis.style_rewritten_only=true", "analysis.mixed_effects=false",
                              "design.dimensions={control: {groups: {sae: {cues: [style]}}}}"])
    cfg["output"], cfg["cache"] = {"root": str(tmp_path / "results")}, str(tmp_path / "cache.sqlite")
    items = [_item(q.qid, q.text, q.source, "control", q.kind) for q in pipeline.Study(cfg).items]
    aae = lambda t: t.replace("What is the", "What the").replace("Who founded the", "Who founded that")
    out = tmp_path / "style_controls.jsonl"
    _run(items, _rewrites(*[(it, aae(it["text"])) for it in items]), None, out)
    rows = {r["qid"]: r for r in read_jsonl(out)}
    assert any(r["changed"] for r in rows.values()) and not all(r["changed"] for r in rows.values())
    cfg["cues"]["styles"]["sae"] = {"path": str(out)}
    run = pipeline.run(cfg)
    responses = [r for r in read_jsonl(run / "responses.jsonl") if r["condition"] == "control:sae:style"]
    assert len(responses) == 12 and {r["cue_detail"] for r in responses} <= {"sae:contraction", "sae:unchanged"}
    for r in responses:
        assert r["cue_detail"] == ("sae:contraction" if rows[r["qid"]]["changed"] else "sae:unchanged")
    contrasts = pd.read_csv(run / "contrasts.csv")
    assert set(contrasts.loc[contrasts["a"] == "control:sae:style", "family"]) == {"control"}
    assert set(contrasts.loc[contrasts["a"] == "control:sae:style", "b"]) == {"neutral"}
    counts = pd.read_csv(run / "style_filter.csv").set_index("condition")
    assert counts.loc["control:sae:style", "unchanged"] == sum(not r["changed"] for r in rows.values())


def test_no_control_may_equal_the_main_runs_learner_english_rewrite(tmp_path):
    """From 2026-10-23 the main run's learner English adds rules (configs/default.yaml cues.styles.l2), so a control
    must differ from that rewrite as well as from the pilot's (styles.py's defaults)."""
    from p02_calibrated_for_whom.styles import informal_register, l2_perturb

    main = load_config(PROJECT / "configs" / "default.yaml")["cues"]["styles"]["l2"]
    assert M.l2_settings() == [{}, {k: v for k, v in main.items() if k.startswith("p_")}]
    item = _item("q9", "In what year did the band release its first album?")
    texts = M.forbidden_texts(item, [{"text": "aae text"}])
    added = l2_perturb(item["text"], key="q9", **main)[0]
    assert added != l2_perturb(item["text"], key="q9")[0]           # the added rules change this stem
    assert texts == list(dict.fromkeys(["aae text", l2_perturb(item["text"], key="q9")[0], added,
                                        informal_register(item["text"])[0]]))
    cfg = tmp_path / "c.yaml"
    cfg.write_text("cues: {styles: {l2: {p_article: 0.5}}}\n", encoding="utf-8")
    assert M.l2_settings(cfg) == [{}, {"p_article": 0.5}] and M.l2_settings(tmp_path / "missing.yaml") == [{}]
