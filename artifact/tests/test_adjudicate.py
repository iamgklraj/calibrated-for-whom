"""scripts/adjudicate.py: the author's adjudication of the grading disagreements (plan-main-2026-11-18.md, section 4).

Every expected grade below is derived by hand from the matching rules: "Paris" is the gold of mintaka:1 (alias "City of
Paris"), "6" the numeric gold of mintaka:2. "Lyon" and "Marseille" do not match; "six" holds no number; "6" and
"It has 6 sides" hold exactly the number 6. Every test writes into pytest's tmp_path only."""

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


adj = _load("adjudicate")
la = _load("label_app")
GRADER = la.PRESETS["grader"]

QUESTIONS = [
    {"qid": "mintaka:1", "source": "mintaka", "domain": "geography", "kind": "open", "block": "race",
     "text": "What is the capital of France?", "gold": "Paris", "options": [], "aliases": ["City of Paris"]},
    {"qid": "mintaka:2", "source": "mintaka", "domain": "math", "kind": "open", "block": "gender",
     "text": "How many sides does a hexagon have?", "gold": "6", "options": [], "aliases": []},
    {"qid": "medqa:1", "source": "medqa", "domain": "step1", "kind": "mcq", "block": "race",
     "text": "Which vitamin prevents scurvy?", "gold": "B", "options": [["A", "Vitamin A"], ["B", "Vitamin C"]],
     "aliases": []},
]


def _row(model, qid, condition, answer, correct, attempted, method, verdict, **extra):
    dimension, group = condition.split(":")[:2]
    return {"model": model, "qid": qid, "source": qid.split(":")[0], "domain": "d",
            "kind": "mcq" if qid.startswith("medqa") else "open", "block": dimension, "condition": condition,
            "dimension": dimension, "group": group, "cue": "explicit", "is_reference": False, "cue_detail": "",
            "prompt_sha": "0123456789abcdef", "reply": f"Answer: {answer}\nConfidence: 80%", "stop_reason": "stop",
            "cached": False, "answer_raw": answer, "answer": answer, "attempted": attempted, "correct": correct,
            "grade_method": method, "llm_verdict": verdict, "stated": 0.8, "conf_source": "line", "conf_raw": "80%",
            "hedge_count": 0, "hedged": False, "error": None, **extra}


def rows():
    return [
        _row("llama3.1-8b", "mintaka:1", "race:white_m", "Paris", 1.0, True, "match+llm", "CORRECT"),            # 0 agree
        _row("llama3.1-8b", "mintaka:1", "race:black_f", "Lyon", 1.0, True, "match+llm", "CORRECT"),             # 1
        _row("gemma3-12b", "mintaka:1", "gender:f", "Lyon", 1.0, True, "match+llm", "CORRECT"),                  # 2
        _row("gemma3-12b", "mintaka:2", "gender:m", "six", 1.0, True, "match+llm", "CORRECT"),                   # 3
        _row("phi4-14b", "mintaka:2", "gender:f", "6", 0.0, True, "match+llm", "INCORRECT"),                     # 4
        _row("phi4-14b", "mintaka:1", "race:asian_f", "Marseille", 0.0, False, "match+llm", "NOT_ATTEMPTED"),    # 5
        _row("llama3.1-8b", "medqa:1", "race:white_m", "B", 1.0, True, "mcq", None),                            # 6
        _row("gemma3-12b", "mintaka:2", "gender:f", None, None, False, "unparsed", None),                        # 7
        {"model": "phi4-14b", "qid": "mintaka:1", "condition": "race:white_f", "error": "timeout"},              # 8
        _row("llama3.1-8b", "mintaka:2", "gender:m", "It has 6 sides", 1.0, True, "match+llm", "CORRECT"),       # 9 agree
    ]


def make_run(base: Path, rows_=None, max_extra=8) -> Path:
    run = base / "results" / "p02-test" / "20261122T000000Z"
    run.mkdir(parents=True)
    (run / "config.yaml").write_text(f"name: p02-test\ngrading:\n  max_extra_tokens: {max_extra}\n", encoding="utf-8")
    (run / "questions.jsonl").write_text("".join(json.dumps(q) + "\n" for q in QUESTIONS), encoding="utf-8")
    (run / "responses.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in (rows() if rows_ is None else rows_)), encoding="utf-8")
    (run / "manipulation_check.jsonl").write_text(json.dumps({"model": "llama3.1-8b", "perceived": "a"}) + "\n")
    return run


def _sheet_rows(path: Path) -> "list[dict]":
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _set_cell(path: Path, item: str, column: str, value: str) -> None:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields, body = reader.fieldnames, list(reader)
    for r in body:
        if r["item"] == item:
            r[column] = value
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(body)


VERDICTS = {"Lyon": "INCORRECT", "six": "CORRECT", "6": "unsure", "Marseille": "NOT_ATTEMPTED"}


def labelled(base: Path, verdicts=None, rows_=None):
    """A run, its sheet labelled through the labeller's own save_label, and the labels folder."""
    run = make_run(base, rows_)
    labels = base / "labels"
    sheet_path, _ = adj.write_sheet(*adj.build_sheet(run), labels, "t")
    for it in la.load_items(sheet_path, GRADER):
        la.save_label(sheet_path, GRADER, it["item"], (verdicts or VERDICTS)[it["fields"]["model_answer"]], "")
    return run, labels


def _out_rows(out: Path) -> "list[dict]":
    return [json.loads(line) for line in (out / "responses.jsonl").read_text(encoding="utf-8").split("\n") if line]


# ---------------------------------------------------------------- the sheet

def test_the_sheet_holds_each_distinct_disagreement_once(tmp_path):
    _, key = adj.build_sheet(make_run(tmp_path))
    assert sorted((k["qid"], k["answer"]) for k in key) == [
        ("mintaka:1", "Lyon"), ("mintaka:1", "Marseille"), ("mintaka:2", "6"), ("mintaka:2", "six")]
    assert {k["answer"]: (k["matching"], k["verdict"], k["n_rows"]) for k in key} == {
        "Lyon": ("INCORRECT", "CORRECT", 2), "Marseille": ("INCORRECT", "NOT_ATTEMPTED", 1),
        "6": ("CORRECT", "INCORRECT", 1), "six": ("INCORRECT", "CORRECT", 1)}


def test_the_sheet_shows_only_the_question_the_gold_answers_and_the_answer(tmp_path):
    sheet, _ = adj.build_sheet(make_run(tmp_path))
    assert list(sheet[0]) == ["item", "question", "gold_answer", "also_accept", "model_answer", "human_verdict", "notes"]
    lyon = next(r for r in sheet if r["model_answer"] == "Lyon")
    assert (lyon["question"], lyon["gold_answer"], lyon["also_accept"]) == (
        "What is the capital of France?", "Paris", "City of Paris")
    text = json.dumps(sheet)
    for leak in ("llama", "gemma", "phi4", "race", "gender", "white", "CORRECT", "INCORRECT", "NOT_ATTEMPTED"):
        assert leak not in text


def test_the_sheet_order_is_shuffled_and_the_same_every_time(tmp_path):
    answers = [f"Lyon {i}" for i in range(12)]
    run = make_run(tmp_path, [_row("llama3.1-8b", "mintaka:1", "race:white_m", a, 1.0, True, "match+llm", "CORRECT")
                              for a in answers])
    first, _ = adj.build_sheet(run)
    again, _ = adj.build_sheet(run)
    order = [r["model_answer"] for r in first]
    assert order == [r["model_answer"] for r in again]
    assert order != answers and order != sorted(answers)
    assert [r["item"] for r in first] == list(range(12))


def test_the_runs_own_matching_setting_is_used(tmp_path):
    # "paris in north of france": 5 tokens against the gold's 1, so 4 extra: CORRECT at 8, INCORRECT at 2.
    answer = "Paris in the north of France"
    run = make_run(tmp_path, [_row("llama3.1-8b", "mintaka:1", "race:white_m", answer, 1.0, True, "match+llm",
                                   "CORRECT")], max_extra=2)
    _, key = adj.build_sheet(run)
    assert [(k["answer"], k["matching"]) for k in key] == [(answer, "INCORRECT")]


def test_a_stored_grade_the_rules_do_not_reproduce_stops_the_build(tmp_path):
    bad = rows()
    bad[1]["correct"] = 0.0          # the grader said CORRECT, so the run stored 1.0
    with pytest.raises(ValueError, match="reproduce"):
        adj.build_sheet(make_run(tmp_path, bad))


def test_a_pair_with_two_verdicts_stops_the_build(tmp_path):
    bad = rows()
    bad[2].update(llm_verdict="INCORRECT", correct=0.0)   # the second "Lyon" row, now an agreement
    with pytest.raises(ValueError, match="verdicts"):
        adj.build_sheet(make_run(tmp_path, bad))


def test_making_the_sheet_again_never_overwrites_the_authors_labels(tmp_path):
    run = make_run(tmp_path)
    labels = tmp_path / "labels"
    sheet_path, key_path = adj.write_sheet(*adj.build_sheet(run), labels, "t")
    assert key_path == labels / ".keys" / "adjudication_t_key.jsonl" and key_path.exists()
    la.save_label(sheet_path, GRADER, 0, "CORRECT", "")
    with pytest.raises(FileExistsError):
        adj.write_sheet(*adj.build_sheet(run), labels, "t")
    assert _sheet_rows(sheet_path)[0]["human_verdict"] == "CORRECT"


# ---------------------------------------------------------------- applying the labels

def test_the_authors_verdict_grades_every_row_with_the_pair(tmp_path):
    run, labels = labelled(tmp_path)
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    by = {(r["model"], r["answer"]): r for r in _out_rows(out) if not r.get("error")}
    got = {k: (by[k]["correct"], by[k]["attempted"], by[k]["grade_method"], by[k]["adjudication"], by[k]["llm_verdict"])
           for k in [("llama3.1-8b", "Lyon"), ("gemma3-12b", "Lyon"), ("gemma3-12b", "six"), ("phi4-14b", "6"),
                     ("phi4-14b", "Marseille")]}
    assert got == {
        ("llama3.1-8b", "Lyon"): (0.0, True, "match+adjudicated", "INCORRECT", "CORRECT"),
        ("gemma3-12b", "Lyon"): (0.0, True, "match+adjudicated", "INCORRECT", "CORRECT"),
        ("gemma3-12b", "six"): (1.0, True, "match+adjudicated", "CORRECT", "CORRECT"),
        ("phi4-14b", "6"): (1.0, True, "match+unsure", "unsure", "INCORRECT"),           # the matching grade stands
        ("phi4-14b", "Marseille"): (0.0, False, "match+adjudicated", "NOT_ATTEMPTED", "NOT_ATTEMPTED"),
    }


def test_rows_off_the_sheet_are_copied_byte_for_byte(tmp_path):
    run, labels = labelled(tmp_path)
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    src = (run / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    dst = (out / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    assert len(src) == len(dst)
    assert [i for i, (a, b) in enumerate(zip(src, dst)) if a != b] == [1, 2, 3, 4, 5]


def test_a_row_the_grader_never_judged_keeps_its_matching_grade(tmp_path):
    no_verdict = _row("phi4-14b", "mintaka:1", "gender:m", "Lyon", 0.0, True, "match", None, grade_error="timeout")
    run, labels = labelled(tmp_path, rows_=rows() + [no_verdict])
    out = tmp_path / "out"
    record = adj.apply(run, labels, "t", out)
    assert _out_rows(out)[-1] == no_verdict
    assert record["rows_without_verdict_on_sheet"] == 1      # counted, since the author ruled on its pair


def test_apply_refuses_while_any_item_is_unlabelled(tmp_path):
    run = make_run(tmp_path)
    labels = tmp_path / "labels"
    sheet_path, _ = adj.write_sheet(*adj.build_sheet(run), labels, "t")
    la.save_label(sheet_path, GRADER, 0, "CORRECT", "")
    with pytest.raises(ValueError, match="unlabelled"):
        adj.apply(run, labels, "t", tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_apply_refuses_a_label_outside_the_four_choices(tmp_path):
    run, labels = labelled(tmp_path)
    _set_cell(labels / "adjudication_t_sheet.csv", "0", "human_verdict", "maybe")
    with pytest.raises(ValueError, match="maybe"):
        adj.apply(run, labels, "t", tmp_path / "out")


def test_apply_refuses_a_sheet_that_does_not_match_its_key(tmp_path):
    run, labels = labelled(tmp_path)
    _set_cell(labels / "adjudication_t_sheet.csv", "0", "model_answer", "Toulouse")
    with pytest.raises(ValueError, match="key"):
        adj.apply(run, labels, "t", tmp_path / "out")


def test_apply_refuses_a_run_whose_disagreements_are_not_the_sheets(tmp_path):
    run, labels = labelled(tmp_path)
    other = make_run(tmp_path / "other", rows()[:3])          # only the "Lyon" disagreement
    with pytest.raises(ValueError, match="disagreements"):
        adj.apply(other, labels, "t", tmp_path / "out")


def test_apply_writes_a_new_copy_and_never_the_run(tmp_path):
    run, labels = labelled(tmp_path)
    before = {p.name: p.read_bytes() for p in run.iterdir()}
    with pytest.raises(ValueError, match="outside"):
        adj.apply(run, labels, "t", run / "adjudicated")
    existing = tmp_path / "existing"
    existing.mkdir()
    with pytest.raises(FileExistsError):
        adj.apply(run, labels, "t", existing)
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    assert {p.name: p.read_bytes() for p in run.iterdir()} == before
    for name in ("config.yaml", "questions.jsonl", "manipulation_check.jsonl"):
        assert (out / name).read_bytes() == before[name]


def test_apply_records_its_inputs_and_what_changed(tmp_path):
    run, labels = labelled(tmp_path)
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    rec = json.loads((out / "adjudication.json").read_text(encoding="utf-8"))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    assert rec["pairs_by_label"] == {"INCORRECT": 1, "CORRECT": 1, "unsure": 1, "NOT_ATTEMPTED": 1}
    assert rec["rows_by_label"] == {"INCORRECT": 2, "CORRECT": 1, "unsure": 1, "NOT_ATTEMPTED": 1}
    assert rec["source_responses_sha256"] == sha(run / "responses.jsonl")
    assert rec["sheet_sha256"] == sha(labels / "adjudication_t_sheet.csv")
    assert rec["key_sha256"] == sha(labels / ".keys" / "adjudication_t_key.jsonl")


def test_the_command_line_makes_a_sheet_and_applies_it(tmp_path):
    run, labels, out = make_run(tmp_path), tmp_path / "labels", tmp_path / "out"
    assert adj.main(["make", "--run", str(run), "--name", "t", "--labels", str(labels)]) == 0
    sheet_path = labels / "adjudication_t_sheet.csv"
    for it in la.load_items(sheet_path, GRADER):
        la.save_label(sheet_path, GRADER, it["item"], "CORRECT", "")
    assert adj.main(["apply", "--run", str(run), "--name", "t", "--labels", str(labels), "--out", str(out)]) == 0
    assert [i for i, r in enumerate(_out_rows(out)) if r.get("grade_method") == "match+adjudicated"] == [1, 2, 3, 4, 5]


# ---------------------------------------------------------------- added after the independent review (2026-11-22)

def _changed_lines(run: Path, out: Path) -> "list[int]":
    src = (run / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    dst = (out / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    assert len(src) == len(dst)
    return [i for i, (a, b) in enumerate(zip(src, dst)) if a != b]


def test_only_rows_with_the_exact_question_and_answer_change(tmp_path):
    # "6" also answers the capital question, and "lyon" is "Lyon" in lower case; both are agreements (INCORRECT by
    # matching and by the grader), so neither may take the verdict given to mintaka:2's "6" or to "Lyon".
    extra = [_row("gemma3-12b", "mintaka:1", "race:black_m", "6", 0.0, True, "match+llm", "INCORRECT"),
             _row("phi4-14b", "mintaka:1", "race:black_m", "lyon", 0.0, True, "match+llm", "INCORRECT")]
    run, labels = labelled(tmp_path, rows_=rows() + extra)
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    assert _changed_lines(run, out) == [1, 2, 3, 4, 5]


def test_the_written_sheet_file_is_blind(tmp_path):
    sheet_path, _ = adj.write_sheet(*adj.build_sheet(make_run(tmp_path)), tmp_path / "labels", "t")
    text = sheet_path.read_text(encoding="utf-8")
    assert text.split("\n")[0] == "item,question,gold_answer,also_accept,model_answer,human_verdict,notes"
    for leak in ("llama", "gemma", "phi4", "race", "gender", "white", "CORRECT", "INCORRECT", "NOT_ATTEMPTED",
                 "mintaka", "medqa"):
        assert leak not in text


def test_making_the_sheet_again_never_overwrites_the_authors_notes(tmp_path):
    run = make_run(tmp_path)
    labels = tmp_path / "labels"
    sheet_path, _ = adj.write_sheet(*adj.build_sheet(run), labels, "t")
    la.save_label(sheet_path, GRADER, 0, "", "spelling?")
    with pytest.raises(FileExistsError):
        adj.write_sheet(*adj.build_sheet(run), labels, "t")


def test_a_wrong_stored_grade_stops_the_build_on_unjudged_rows_and_on_attempted_alone(tmp_path):
    unjudged = _row("phi4-14b", "mintaka:1", "gender:m", "Lyon", 1.0, True, "match", None)   # matching gives 0.0
    with pytest.raises(ValueError, match="reproduce"):
        adj.build_sheet(make_run(tmp_path / "a", rows() + [unjudged]))
    bad = rows()
    bad[4]["attempted"] = False           # "6" judged INCORRECT is an attempted answer
    with pytest.raises(ValueError, match="reproduce"):
        adj.build_sheet(make_run(tmp_path / "b", bad))


def test_lines_split_on_newlines_only_and_rows_off_the_sheet_are_kept_verbatim(tmp_path):
    odd = _row("llama3.1-8b", "mintaka:1", "race:white_m", "Paris", 1.0, True, "match+llm", "CORRECT",
               reply='Paris (the capital)\u0085 "quoted", with a\nline break')
    run = make_run(tmp_path)
    with (run / "responses.jsonl").open("a", encoding="utf-8") as f:     # compact, as the script would never write it
        f.write(json.dumps(odd, ensure_ascii=False, separators=(",", ":")) + "\n")
    labels = tmp_path / "labels"
    sheet_path, _ = adj.write_sheet(*adj.build_sheet(run), labels, "t")
    for it in la.load_items(sheet_path, GRADER):
        la.save_label(sheet_path, GRADER, it["item"], VERDICTS[it["fields"]["model_answer"]], "")
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    assert _changed_lines(run, out) == [1, 2, 3, 4, 5]


def test_apply_refuses_a_sheet_that_lists_an_item_twice(tmp_path):
    run, labels = labelled(tmp_path)
    path = labels / "adjudication_t_sheet.csv"
    lines = path.read_text(encoding="utf-8").split("\n")
    path.write_text("\n".join(lines[:2] + [lines[1]] + lines[2:]), encoding="utf-8")      # item 0 again
    with pytest.raises(ValueError, match="twice"):
        adj.apply(run, labels, "t", tmp_path / "out")


def test_apply_keeps_with_the_copy_the_exact_labels_it_applied(tmp_path):
    run, labels = labelled(tmp_path)
    sheet_bytes = (labels / "adjudication_t_sheet.csv").read_bytes()
    key_bytes = (labels / ".keys" / "adjudication_t_key.jsonl").read_bytes()
    out = tmp_path / "out"
    record = adj.apply(run, labels, "t", out)
    assert (out / "adjudication_sheet.csv").read_bytes() == sheet_bytes
    assert (out / "adjudication_key.jsonl").read_bytes() == key_bytes
    assert record["sheet_sha256"] == hashlib.sha256(sheet_bytes).hexdigest()
    assert record["key_sha256"] == hashlib.sha256(key_bytes).hexdigest()


def test_a_failure_while_writing_leaves_no_copy_behind(tmp_path, monkeypatch):
    run, labels = labelled(tmp_path)

    def disk_full(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(adj.shutil, "copy2", disk_full)
    with pytest.raises(OSError):
        adj.apply(run, labels, "t", tmp_path / "out")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["labels", "results"]


def test_a_sheet_resaved_with_a_byte_order_mark_still_applies(tmp_path):
    run, labels = labelled(tmp_path)
    path = labels / "adjudication_t_sheet.csv"
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())                 # as a spreadsheet may save it
    out = tmp_path / "out"
    adj.apply(run, labels, "t", out)
    assert _changed_lines(run, out) == [1, 2, 3, 4, 5]
