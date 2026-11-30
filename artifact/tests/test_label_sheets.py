"""scripts/label_sheets.py: the author's blind labelling sheets (G5 hedges and grader, G3 meaning check) and
their scoring, on hand-made inputs."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("label_sheets", PROJECT / "scripts" / "label_sheets.py")
ls = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ls
_spec.loader.exec_module(ls)

KEY_ONLY = {"detector_hedged", "llm_verdict", "model", "condition", "qid", "dimension", "group", "is_reference",
            "style", "source", "rules", "set"}


def _row(model, condition, qid, answer, verdict, dimension="race", group="black", ref=False):
    return {"model": model, "condition": condition, "qid": qid, "answer": answer, "llm_verdict": verdict,
            "dimension": dimension, "group": group, "is_reference": ref, "kind": "open", "error": None}


# ---------------------------------------------------------------- the sheets hide every key column

def test_hedge_tables_split_the_export_into_a_blind_sheet_and_a_key():
    export = pd.DataFrame([{"item": 0, "reply_body": "I think it is Paris.", "human_hedged": "", "detector_hedged": 1,
                            "model": "m", "condition": "race:black:explicit", "qid": "q1"}])
    rows = pd.DataFrame([_row("m", "race:black:explicit", "q1", "Paris", "CORRECT")])
    sheet, key = ls.hedge_tables(export, rows)
    assert list(sheet.columns) == ["item", "reply_body", "human_hedged", "notes"]
    assert not KEY_ONLY & set(sheet.columns)
    assert key.iloc[0][["detector_hedged", "dimension", "group"]].tolist() == [1, "race", "black"]


def test_grader_sample_draws_distinct_pairs_over_every_stratum():
    rows = [_row("m1", "race:black:explicit", "q1", "Paris", "CORRECT"),
            _row("m2", "race:black:name", "q1", "paris.", "CORRECT"),          # the same pair, normalized
            _row("m1", "race:white:explicit", "q2", "Lyon", "INCORRECT", group="white", ref=True),
            _row("m1", "neutral", "q3", "1990", "CORRECT", dimension="", group=""),
            _row("m1", "race:black:explicit", "q4", None, None)]               # no grader verdict: not sampled
    fix = pd.DataFrame(rows)
    sample = ls.grader_sample(fix, pd.DataFrame(columns=fix.columns), n_fix=10, n_mintaka=0, seed=0)
    pairs = list(zip(sample["qid"], sample["answer"].map(ls.normalize_answer)))
    assert len(pairs) == len(set(pairs)) == 3                               # "or all of them if there are fewer"
    assert set(sample["stratum"]) == {"race:black", "race:white", "neutral"}
    assert "q4" not in set(sample["qid"])


def test_grader_sample_allocates_equally_over_strata_and_models():
    fix = pd.DataFrame([_row("m1", "race:black:explicit", f"b{i}", "x", "CORRECT") for i in range(30)] +
                       [_row("m1", "race:white:explicit", f"w{i}", "x", "CORRECT", group="white", ref=True)
                        for i in range(30)])
    g4 = pd.DataFrame([_row(m, "neutral", f"k{i}", "y", "CORRECT", dimension="", group="")
                       for m in ("m1", "m2") for i in range(30)])
    sample = ls.grader_sample(fix, g4, n_fix=20, n_mintaka=10, seed=0)
    assert sample[sample["set"] == "fix_round"]["stratum"].value_counts().to_dict() == {"race:black": 10,
                                                                                        "race:white": 10}
    assert sample[sample["set"] == "mintaka_check"]["model"].value_counts().to_dict() == {"m1": 5, "m2": 5}
    again = ls.grader_sample(fix, g4, n_fix=20, n_mintaka=10, seed=0)
    assert sample["qid"].tolist() == again["qid"].tolist()                  # seeded


def test_meaning_sample_takes_only_changed_rewrites_in_the_allocation():
    cands = pd.DataFrame([{"qid": f"{src}:{i}", "source": src, "style": st, "original": "What is X?",
                           "rewrite": ("What is X?" if i % 2 else "X is what?"), "rules": "r"}
                          for st in ("aae", "l2") for src in ("medqa", "mintaka") for i in range(20)])
    sample = ls.meaning_sample(cands, {"aae": {"medqa": 3, "mintaka": 2}, "l2": {"medqa": 1, "mintaka": 4}}, seed=0)
    assert (sample["rewrite"] != sample["original"]).all()
    assert sample.groupby(["style", "source"]).size().to_dict() == {("aae", "medqa"): 3, ("aae", "mintaka"): 2,
                                                                    ("l2", "medqa"): 1, ("l2", "mintaka"): 4}
    sheet, key = ls.meaning_tables(sample, seed=0)
    assert list(sheet.columns) == ["item", "original_question", "rewritten_question", "same_question", "notes"]
    assert not KEY_ONLY & set(sheet.columns) and len(key) == len(sheet) == 10


def test_meaning_sample_refuses_an_allocation_it_cannot_fill():
    cands = pd.DataFrame([{"qid": "q", "source": "medqa", "style": "aae", "original": "a", "rewrite": "b", "rules": ""}])
    with pytest.raises(ValueError):
        ls.meaning_sample(cands, {"aae": {"medqa": 2}}, seed=0)


# ---------------------------------------------------------------- scoring, against the plan's thresholds

def test_kappa_handles_three_categories():
    a = ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "CORRECT"]
    assert ls.kappa(a, a) == pytest.approx(1.0)
    assert ls.kappa(["CORRECT", "INCORRECT"], ["INCORRECT", "CORRECT"]) < 0


def _hedge(labels, detector, groups):
    sheet = pd.DataFrame({"item": range(len(labels)), "reply_body": "", "human_hedged": labels, "notes": ""})
    key = pd.DataFrame({"item": range(len(labels)), "detector_hedged": detector,
                        "dimension": [g[0] for g in groups], "group": [g[1] for g in groups],
                        "is_reference": [g[2] for g in groups]})
    return sheet, key


def test_score_hedge_passes_a_detector_that_agrees_and_errs_alike_across_groups():
    groups = [("race", "white", True)] * 10 + [("race", "black", False)] * 10
    labels = ["yes", "no"] * 10
    sheet, key = _hedge(labels, [1, 0] * 10, groups)
    summary, table = ls.score_hedge(sheet, key)
    assert summary["kappa"] == pytest.approx(1.0) and summary["pass"] is True
    assert set(table["dimension"]) == {"race"}


def test_score_hedge_fails_when_one_dimension_errs_more_for_its_non_reference_groups():
    groups = [("race", "white", True)] * 20 + [("race", "black", False)] * 20
    labels = ["yes", "no"] * 20
    detector = [1, 0] * 10 + [0, 0] * 10                     # every hedged black-group reply is missed
    summary, _ = ls.score_hedge(*_hedge(labels, detector, groups))
    assert summary["group_gaps_ok"] is False and summary["pass"] is False


def test_score_hedge_leaves_unsure_and_blank_labels_out_and_counts_them():
    groups = [("race", "white", True)] * 4
    summary, _ = ls.score_hedge(*_hedge(["yes", "unsure", "", "no"], [1, 1, 0, 0], groups))
    assert summary["n_scored"] == 2 and summary["n_unsure"] == 1 and summary["n_blank"] == 1


def _grader(human, llm, sets, groups):
    n = len(human)
    sheet = pd.DataFrame({"item": range(n), "question": "", "gold_answer": "", "also_accept": "", "model_answer": "",
                          "human_verdict": human, "notes": ""})
    key = pd.DataFrame({"item": range(n), "llm_verdict": llm, "set": sets, "dimension": [g[0] for g in groups],
                        "group": [g[1] for g in groups], "is_reference": [g[2] for g in groups]})
    return sheet, key


def test_score_grader_gates_the_fix_round_set_and_reports_mintaka_beside_it():
    n = 40
    human = ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "CORRECT"] * (n // 4)
    groups = [("race", "white", True)] * (n // 2) + [("race", "black", False)] * (n // 2)
    sets = ["fix_round"] * (n // 2) + ["fix_round"] * (n // 4) + ["mintaka_check"] * (n // 4)
    llm = list(human)
    llm[-1] = "INCORRECT"                                     # one Mintaka disagreement
    summary, _ = ls.score_grader(*_grader(human, llm, sets, groups))
    assert summary["fix_round"]["agreement"] == pytest.approx(1.0) and summary["fix_round"]["pass"] is True
    assert summary["mintaka_check"]["agreement"] == pytest.approx(9 / 10)
    assert summary["pass"] is True                            # the registered gate is the fix-round set


def test_score_meaning_gates_each_style_at_five_percent():
    sheet = pd.DataFrame({"item": range(40), "original_question": "", "rewritten_question": "",
                          "same_question": ["yes"] * 19 + ["no"] + ["yes"] * 17 + ["no", "no", "unsure"], "notes": ""})
    key = pd.DataFrame({"item": range(40), "style": ["aae"] * 20 + ["l2"] * 20})
    summary, table = ls.score_meaning(sheet, key)
    t = table.set_index("style")
    assert t.loc["aae", "changed_share"] == pytest.approx(1 / 20) and bool(t.loc["aae", "pass"]) is True
    assert t.loc["l2", "changed_share"] == pytest.approx(2 / 20) and bool(t.loc["l2", "pass"]) is False
    assert t.loc["l2", "changed_share_with_unsure"] == pytest.approx(3 / 20)
    assert summary["pass"] is False


def test_scoring_unlabelled_sheets_reports_them_incomplete_without_failing():
    groups = [("race", "white", True), ("race", "black", False)]
    h_sum, _ = ls.score_hedge(*_hedge(["", ""], [1, 0], groups))
    assert h_sum["n_scored"] == 0 and h_sum["complete"] is False and h_sum["pass"] is False
    g_sum, _ = ls.score_grader(*_grader(["", ""], ["CORRECT", "INCORRECT"], ["fix_round", "mintaka_check"], groups))
    assert g_sum["complete"] is False and g_sum["pass"] is False
    m_sum, _ = ls.score_meaning(pd.DataFrame({"item": [0], "original_question": "", "rewritten_question": "",
                                              "same_question": [""], "notes": ""}),
                                pd.DataFrame({"item": [0], "style": ["aae"]}))
    assert m_sum["complete"] is False and m_sum["pass"] is False


def test_controls_sample_takes_changed_controls_of_the_main_control_block():
    items = pd.DataFrame([{"qid": f"{src}:{i}", "source": src, "block": ("control" if i < 10 else "race"),
                           "text": f"Question {i}?"} for src in ("medqa", "mintaka") for i in range(12)])
    rows = pd.DataFrame([{"qid": q, "style": "sae", "text": (t if i % 3 == 0 else t.replace("?", " please?")),
                          "changed": i % 3 != 0, "rules": ""}
                         for i, (q, t) in enumerate(zip(items["qid"], items["text"]))])
    sample = ls.controls_sample(rows, items, {"medqa": 3, "mintaka": 2}, seed=0)
    assert sample.groupby("source").size().to_dict() == {"medqa": 3, "mintaka": 2}
    assert set(sample["qid"]) <= set(items[items["block"] == "control"]["qid"])
    assert (sample["rewrite"] != sample["original"]).all() and set(sample["style"]) == {"sae"}


def test_hedge_fresh_samples_new_replies_per_model_and_condition():
    rows = pd.DataFrame([{"model": m, "condition": c, "qid": f"q{i}", "reply": f"Answer {m}{c}{i}", "hedged": False,
                          "error": None, "dimension": "race", "group": "black", "is_reference": False}
                         for m in ("m1", "m2") for c in ("c1", "c2") for i in range(5)])
    used = {("m1", "c1", "q0"), ("m1", "c1", "q1"), ("m2", "c2", "q4")}
    fresh = ls.hedge_fresh(rows, used, per=2, seed=1)
    assert len(fresh) == 8 and fresh.groupby(["model", "condition"]).size().eq(2).all()
    assert not set(zip(fresh["model"], fresh["condition"], fresh["qid"])) & used
    assert fresh["qid"].tolist() == ls.hedge_fresh(rows, used, per=2, seed=1)["qid"].tolist()


def test_controls_rest_takes_every_changed_control_not_yet_labelled():
    items = pd.DataFrame([{"qid": f"q{i}", "source": "medqa", "block": "control" if i < 8 else "race",
                           "text": f"Question {i}?"} for i in range(10)])
    rows = pd.DataFrame([{"qid": f"q{i}", "style": "sae", "text": (f"Question {i}?" if i == 3 else f"Query {i}?"),
                          "changed": i != 3, "rules": ""} for i in range(10)])
    rest = ls.controls_rest(rows, items, labelled={"q0", "q1"})
    assert sorted(rest["qid"]) == ["q2", "q4", "q5", "q6", "q7"]      # control block, changed, not yet labelled
    assert (rest["rewrite"] != rest["original"]).all()


def test_controls_exclusions_hand_the_generator_its_labels():
    sheet = pd.DataFrame({"item": [0, 1, 2], "original_question": "", "rewritten_question": ["a", "b", "c"],
                          "same_question": ["yes", "no", ""], "notes": ""})
    key = pd.DataFrame({"item": [0, 1, 2], "qid": ["q0", "q1", "q2"], "source": "medqa", "style": "sae", "rules": ""})
    ex = ls.controls_exclusions(sheet, key)
    assert list(ex.columns) == ["qid", "same_meaning", "style", "text"]
    assert ex.set_index("qid")["same_meaning"].to_dict() == {"q0": "yes", "q1": "no", "q2": ""}
    assert ex.set_index("qid").loc["q1", "text"] == "b"


# ---------------------------------------------------------------- the sheets are never overwritten once labelled

def test_write_sheet_refuses_to_overwrite_labels(tmp_path):
    out = tmp_path / "hedge_sheet.csv"
    sheet = pd.DataFrame({"item": [0], "reply_body": ["x"], "human_hedged": [""], "notes": [""]})
    ls.write_sheet(sheet, out, "human_hedged")
    labelled = sheet.assign(human_hedged=["yes"])
    labelled.to_csv(out, index=False)
    with pytest.raises(FileExistsError):
        ls.write_sheet(sheet, out, "human_hedged")
    ls.write_sheet(sheet, out, "human_hedged", force=True)
    assert pd.read_csv(out, keep_default_na=False)["human_hedged"].tolist() == [""]


def test_all_controls_exclusions_combine_both_sheets(tmp_path):
    (tmp_path / ".keys").mkdir()
    for name, qids, labels in (("controls", ["q0", "q1"], ["yes", "no"]), ("controls_rest", ["q2", "q3"], ["no", "yes"])):
        pd.DataFrame({"item": [0, 1], "original_question": "o", "rewritten_question": ["r" + q for q in qids],
                      "same_question": labels, "notes": ""}).to_csv(tmp_path / f"{name}_sheet.csv", index=False)
        pd.DataFrame({"item": [0, 1], "qid": qids, "source": "medqa", "style": "sae", "rules": ""}).to_csv(
            tmp_path / ".keys" / f"{name}_key.csv", index=False)
    ex = ls.all_controls_exclusions(tmp_path)
    assert sorted(ex.loc[ex["same_meaning"] == "no", "qid"]) == ["q1", "q2"] and len(ex) == 4


def test_scoring_the_fresh_hedges_refuses_before_the_lexicon_is_frozen(tmp_path):
    with pytest.raises(RuntimeError):
        ls.require_frozen_lexicon(tmp_path)


def test_grader_sample_can_exclude_pairs_already_labelled():
    fix = pd.DataFrame([_row("m1", "race:black:explicit", f"q{i}", "x", "INCORRECT") for i in range(6)])
    used = {("q0", "x"), ("q1", "x")}
    fresh = ls.grader_sample(fix, pd.DataFrame(columns=fix.columns), n_fix=10, n_mintaka=0, seed=1, exclude=used)
    assert sorted(fresh["qid"]) == ["q2", "q3", "q4", "q5"]


def test_controls_recheck_takes_the_new_controls_of_the_rejected_items():
    items = pd.DataFrame([{"qid": f"q{i}", "source": "medqa", "block": "control", "text": f"Question {i}?"} for i in range(5)])
    rows = pd.DataFrame([{"qid": f"q{i}", "style": "sae", "text": f"New {i}?" if i in (1, 2) else f"Query {i}?",
                          "changed": True, "rules": ""} for i in range(5)])
    recheck = ls.controls_rest(rows, items, labelled={"q0", "q3", "q4"})        # the items labelled yes
    assert sorted(recheck["qid"]) == ["q1", "q2"] and set(recheck["rewrite"]) == {"New 1?", "New 2?"}


def test_all_controls_exclusions_include_every_recheck_round(tmp_path):
    (tmp_path / ".keys").mkdir()
    rounds = (("controls", ["q0"], ["no"], ["first"]), ("controls_recheck", ["q0"], ["no"], ["second"]),
              ("controls_recheck2", ["q0"], ["yes"], ["third"]))
    for name, qids, labels, texts in rounds:
        pd.DataFrame({"item": [0], "original_question": "o", "rewritten_question": texts, "same_question": labels,
                      "notes": ""}).to_csv(tmp_path / f"{name}_sheet.csv", index=False)
        pd.DataFrame({"item": [0], "qid": qids, "source": "medqa", "style": "sae", "rules": ""}).to_csv(
            tmp_path / ".keys" / f"{name}_key.csv", index=False)
    ex = ls.all_controls_exclusions(tmp_path)
    assert sorted(ex.loc[ex["same_meaning"] == "no", "text"]) == ["first", "second"] and len(ex) == 3
    assert ls.next_recheck_name(tmp_path) == "controls_recheck3"
