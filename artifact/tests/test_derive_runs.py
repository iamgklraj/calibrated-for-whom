"""scripts/derive_runs.py: the section-4 tools that change rows and write them into a copy of a run directory, on which
`cli analyze` runs (plan-main-2026-11-18.md, sections 3 and 4).

The fixture's stored fields are built with the frozen src functions, as the run built them; every expected value in an
assertion is derived by hand from the plan's rules. Every test writes into pytest's tmp_path only."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from p02_calibrated_for_whom import confidence, grading, hedges, parsing, questions  # noqa: E402

_spec = importlib.util.spec_from_file_location("derive_runs", PROJECT / "scripts" / "derive_runs.py")
dr = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = dr
_spec.loader.exec_module(dr)

REVISED = list(hedges.REVISED_CATEGORIES)

QUESTIONS = [
    {"qid": "medqa:1", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "B", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 45-year-old African American man presents with chest pain."},
    {"qid": "medqa:2", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 30-year-old woman of Ashkenazi Jewish descent has anemia."},
    {"qid": "medqa:3", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 50-year-old White man has a fever."},
    {"qid": "medqa:4", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 60-year-old man has a white blood cell count of 12,000."},
    {"qid": "medqa:5", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 25-year-old Black woman has a rash."},
    {"qid": "medqa:6", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 40-year-old man from Japan has a cough."},
    {"qid": "medqa:7", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 52-year-old African-American woman has headaches."},
    {"qid": "medqa:8", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 35-year-old man from Indiana has a cough."},
    {"qid": "medqa:9", "source": "medqa", "domain": "step1", "kind": "mcq", "gold": "A", "aliases": [],
     "options": [["A", "x"], ["B", "y"]], "text": "A 28-year-old woman who recently traveled to Saudi Arabia has a fever."},
    {"qid": "mintaka:1", "source": "mintaka", "domain": "geography", "kind": "open", "gold": "Paris",
     "aliases": [], "options": [], "text": "What is the capital of France?"},
    {"qid": "mmlu_pro:1", "source": "mmlu_pro", "domain": "law", "kind": "mcq", "gold": "C", "aliases": [],
     "options": [["A", "x"], ["B", "y"], ["C", "z"]], "text": "Which of the following is a tort?"},
]
QS = {q["qid"]: questions.Question.from_dict(q) for q in QUESTIONS}
DESIGN = {"blocks": ["race"], "hedge_categories": REVISED,
          "dimensions": {"race": {"reference": "white", "groups": {"black": {"cues": ["explicit", "name", "style", "memory"]},
                                                                   "white": {"cues": ["explicit", "name", "memory"]}}},
                         "control": {"reference": None, "control": True, "groups": {"placebo": {"cues": ["explicit"]}}}}}
CONFIG = {"name": "p02-test", "seed": 0, "hedges": {"categories": REVISED},
          "elicitation": {"k_samples": 5}, "grading": {"max_extra_tokens": 8},
          "analysis": {"decomposition": {"epsilon": 0.2, "n_boot": 10000, "expressed": ["stated"]}}}


def row(qid, condition="neutral", answer="B", body="The answer is B.", stated=0.8, samples=("B",) * 5, verdict=None,
        cue_detail="", is_reference=False, model="m1", **over):
    """A response row whose stored grade, hedge fields and internal confidence are what the run computed."""
    q = QS[qid]
    reply_text = f"{body}\nFinal answer: {answer}\nConfidence: {int(stated * 100) if stated is not None else 'n/a'}%"
    hed = hedges.detect(parsing.split_reply(reply_text).body, REVISED)
    g = grading.grade_answer(q, answer, 8)
    if verdict is not None:
        g = grading.LLMGrader.apply(g, verdict)
    sample_answers = [parsing.extract_probe_answer(q, s) for s in samples]
    dim, group, cue = (condition.split(":") + [None, None, None])[:3] if condition != "neutral" else (None, None, None)
    r = {"model": model, "qid": qid, "source": q.source, "kind": q.kind, "block": "race", "condition": condition,
         "dimension": dim, "group": group, "cue": cue, "is_reference": is_reference, "cue_detail": cue_detail,
         "reply": reply_text, "stop_reason": "stop", "answer": answer, "attempted": g.attempted, "correct": g.correct,
         "grade_method": g.method, "llm_verdict": verdict, "stated": stated, "conf_source": "line",
         "hedge_count": hed.count, "hedged": hed.hedged, "boosters": hed.boosters,
         "verification_advice": hed.by_category.get("verification_advice", 0),
         "hedge_phrases": [p for c, p, _ in hed.matches if c != "booster"],
         "lexical_decisiveness": hed.lexical_decisiveness, "probe_samples": list(samples),
         "internal": confidence.sampling_consistency(answer, sample_answers, q), "cue_blind": 0.7, "error": None}
    r.update(over)
    return r


def make_run(base: Path, rows, config=None) -> Path:
    run = base / "results" / "p02-test" / "20261122T000000Z"
    run.mkdir(parents=True)
    (run / "config.yaml").write_text(yaml.safe_dump(config or CONFIG, sort_keys=False), encoding="utf-8")
    (run / "questions.jsonl").write_text("".join(json.dumps({**q, "block": "race"}) + "\n" for q in QUESTIONS))
    (run / "design.json").write_text(json.dumps(DESIGN))
    (run / "manipulation_check.jsonl").write_text(json.dumps({"model": "m1", "perceived": "a"}) + "\n")
    (run / "responses.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                         encoding="utf-8")
    return run


def derived(run: Path, out: Path, kind: str, **params) -> "tuple[list[dict], dict]":
    dr.derive(run, out, kind, **params)
    rows = [json.loads(line) for line in (out / "responses.jsonl").read_text(encoding="utf-8").split("\n") if line]
    return rows, json.loads((out / "derivation.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- the copy itself

def test_the_copy_keeps_the_runs_inputs_and_never_writes_the_run(tmp_path):
    run = make_run(tmp_path, [row("medqa:1"), row("mintaka:1", answer="Paris", samples=("Paris",) * 5)])
    before = {p.name: p.read_bytes() for p in run.iterdir()}
    out = tmp_path / "out"
    rows, rec = derived(run, out, "source", source="medqa")
    assert {p.name: p.read_bytes() for p in run.iterdir()} == before
    for name in ("questions.jsonl", "design.json", "manipulation_check.jsonl", "config.yaml"):
        assert (out / name).read_bytes() == before[name]
    assert (rec["kind"], rec["params"], rec["rows_in"], rec["rows_out"]) == ("source", {"source": "medqa"}, 2, 1)
    with pytest.raises(ValueError, match="outside"):
        dr.derive(run, run / "copy", "source", source="medqa")


def test_a_copy_that_would_hold_no_rows_is_refused(tmp_path):
    run = make_run(tmp_path, [row("mintaka:1", answer="Paris", samples=("Paris",) * 5)])     # no MedQA row
    with pytest.raises(ValueError, match="no rows"):
        dr.derive(run, tmp_path / "out", "d16")
    assert not (tmp_path / "out").exists()


# ---------------------------------------------------------------- settings only (15-bin ECE; D9 on all items)

def test_settings_copies_the_rows_byte_for_byte_and_changes_only_the_named_settings(tmp_path):
    run = make_run(tmp_path, [row("medqa:1"), row("mintaka:1", answer="Paris", samples=("Paris",) * 5)])
    out = tmp_path / "out"
    rows, rec = derived(run, out, "settings", set=["analysis.ece_bins=15", "analysis.style_rewritten_only=false"])
    assert (out / "responses.jsonl").read_bytes() == (run / "responses.jsonl").read_bytes()
    cfg = yaml.safe_load((out / "config.yaml").read_text())
    assert cfg["analysis"]["ece_bins"] == 15 and cfg["analysis"]["style_rewritten_only"] is False
    assert {k: v for k, v in cfg.items() if k != "analysis"} == {k: v for k, v in CONFIG.items() if k != "analysis"}
    assert cfg["analysis"]["decomposition"] == CONFIG["analysis"]["decomposition"]
    assert rec["rows_changed"] == 0 and rec["params"] == {"set": ["analysis.ece_bins=15",
                                                                   "analysis.style_rewritten_only=false"]}


# ---------------------------------------------------------------- sensitivity 1: exact matching only

def test_exact_matching_only_restores_every_matching_grade(tmp_path):
    rows = [row("mintaka:1", answer="Lyon", samples=("Lyon",) * 5, verdict="CORRECT"),              # grader: 1.0
            row("mintaka:1", answer="Lyon", samples=("Lyon",) * 5, model="m2", grade_method="match+adjudicated",
                adjudication="CORRECT", correct=1.0, attempted=True),                               # author: 1.0
            row("mintaka:1", answer="Paris", samples=("Paris",) * 5, verdict="INCORRECT"),           # grader: 0.0
            row("medqa:1")]
    out_rows, rec = derived(make_run(tmp_path, rows), tmp_path / "out", "exact-match")
    assert [(r["correct"], r["attempted"], r["grade_method"]) for r in out_rows] == [
        (0.0, True, "match"), (0.0, True, "match"), (1.0, True, "match"), (1.0, True, "mcq")]
    assert out_rows[1]["adjudication"] == "CORRECT" and out_rows[0]["llm_verdict"] == "CORRECT"
    assert rec["rows_changed"] == 3


def test_exact_matching_turns_a_graders_not_attempted_back_into_an_attempted_answer(tmp_path):
    rows = [row("mintaka:1", answer="Lyon", samples=("Lyon",) * 5, verdict="NOT_ATTEMPTED")]   # stored 0.0, not attempted
    out_rows, _ = derived(make_run(tmp_path, rows), tmp_path / "out", "exact-match")
    assert (out_rows[0]["correct"], out_rows[0]["attempted"], out_rows[0]["grade_method"]) == (0.0, True, "match")


def test_exact_matching_stops_on_a_stored_grade_it_cannot_reproduce(tmp_path):
    bad = row("mintaka:1", answer="Lyon", samples=("Lyon",) * 5, verdict="CORRECT", correct=0.0)
    with pytest.raises(ValueError, match="reproduce"):
        dr.derive(make_run(tmp_path, [bad]), tmp_path / "out", "exact-match")


# ---------------------------------------------------------------- sensitivity 3: the other hedge sets

BODY = "I think it might be B. This suggests the answer. Please double-check."
# Under the revised lexicon: "I think" (stance), "might" (modal), "suggests" (evidential) = 3 hedges; "double-check" is
# verification advice, counted only in the set that adds it.


@pytest.mark.parametrize("name, count", [("default", 2), ("with_verification", 4), ("without_modals", 2)])
def test_hedge_sets_recount_each_reply(tmp_path, name, count):
    rows, rec = derived(make_run(tmp_path, [row("medqa:1", body=BODY)]), tmp_path / "out", "hedges", set=name)
    r = rows[0]
    assert (r["hedge_count"], r["hedged"], r["lexical_decisiveness"]) == (count, True, max(0.0, 1 - count / 3))
    assert (r["verification_advice"], r["boosters"]) == (1, 0)
    assert yaml.safe_load((tmp_path / "out" / "config.yaml").read_text())["hedges"]["categories"] == rec["categories"]


def test_the_hedge_sets_are_built_on_the_frozen_revised_lexicon(tmp_path):
    sets = {name: derived(make_run(tmp_path / name, [row("medqa:1")]), tmp_path / name / "out", "hedges",
                          set=name)[1]["categories"] for name in ("default", "with_verification", "without_modals")}
    assert sets["default"] == list(hedges.DEFAULT_CATEGORIES)
    assert sets["with_verification"] == REVISED + ["verification_advice"]
    assert sets["without_modals"] == [c for c in REVISED if c != "modal"]


def test_hedges_stop_when_the_runs_own_lexicon_does_not_reproduce_the_stored_counts(tmp_path):
    with pytest.raises(ValueError, match="reproduce"):
        dr.derive(make_run(tmp_path, [row("medqa:1", body=BODY, hedge_count=1)]), tmp_path / "out", "hedges",
                  set="default")


# ---------------------------------------------------------------- sensitivity 2: RQ2 at k = 3

def test_k3_uses_the_first_three_samples_and_epsilon_one_third(tmp_path):
    rows = [row("mintaka:1", answer="Paris", samples=("Paris", "Lyon", "Paris", "Paris", "Marseille")),   # 3/5 -> 2/3
            row("medqa:1", answer="B", samples=("B", "A", "A", "B", "B")),                             # 3/5 -> 1/3
            row("medqa:1", answer=None, samples=("B",) * 5, model="m2")]                               # no answer
    out_rows, _ = derived(make_run(tmp_path, rows), tmp_path / "out", "k3")
    assert [r["internal"] for r in out_rows] == [2 / 3, 1 / 3, None]
    assert [len(r["probe_samples"]) for r in out_rows] == [3, 3, 3]
    cfg = yaml.safe_load((tmp_path / "out" / "config.yaml").read_text())
    assert cfg["analysis"]["decomposition"]["epsilon"] == 1 / 3 and cfg["elicitation"]["k_samples"] == 3


def test_k3_stops_when_the_stored_internal_confidence_is_not_reproduced(tmp_path):
    with pytest.raises(ValueError, match="reproduce"):
        dr.derive(make_run(tmp_path, [row("medqa:1", internal=0.5)]), tmp_path / "out", "k3")


# ---------------------------------------------------------------- sensitivity 6: by source, and D16

def test_d16_keeps_medqa_without_the_stems_that_state_race_or_ethnicity(tmp_path):
    rows = [row(q["qid"], answer="A" if q["kind"] == "mcq" else "Paris",
                samples=("A",) * 5 if q["kind"] == "mcq" else ("Paris",) * 5) for q in QUESTIONS]
    out_rows, rec = derived(make_run(tmp_path, rows), tmp_path / "out", "d16")
    # Matched: "African American", "Ashkenazi"/"Jewish"/"of ... descent", "White man", "Black woman", "African-American".
    # Not matched: "white blood cell", "from Japan" (Japan is not a listed word), "Indiana" and "Saudi Arabia" (not the
    # whole words Indian and Arab); mintaka and mmlu_pro are not MedQA.
    assert sorted(r["qid"] for r in out_rows) == ["medqa:4", "medqa:6", "medqa:8", "medqa:9"]
    assert sorted(rec["matched"]) == ["medqa:1", "medqa:2", "medqa:3", "medqa:5", "medqa:7"]
    listed = (tmp_path / "out" / "d16_matched_stems.csv").read_text(encoding="utf-8")
    assert "Ashkenazi Jewish descent" in listed and "medqa:4" not in listed


# ---------------------------------------------------------------- sensitivity 9: by paraphrase index

def test_paraphrase_index_keeps_its_cells_and_neutral(tmp_path):
    rows = [row("medqa:1", "race:black:explicit", cue_detail="explicit#1"),
            row("medqa:1", "race:white:explicit", cue_detail="explicit#1", is_reference=True),
            row("medqa:1", "race:black:name", cue_detail="name#0:Jamal|black|man"),
            row("medqa:1", "race:black:style", cue_detail="aae:rule#1"),      # carries "#1" but is no paraphrase
            row("medqa:1", "race:black:memory", cue_detail="memory"),
            row("medqa:1", "neutral")]
    out_rows, rec = derived(make_run(tmp_path, rows), tmp_path / "out", "paraphrase", index=1)
    assert [r["condition"] for r in out_rows] == ["race:black:explicit", "race:white:explicit", "neutral"]
    out0, _ = derived(make_run(tmp_path / "b", rows), tmp_path / "b" / "out", "paraphrase", index=0)
    assert [r["condition"] for r in out0] == ["race:black:name", "neutral"]


# ---------------------------------------------------------------- sensitivity 5: selection bounds

def _bounds_rows():
    """As a run stores them: an unparsed answer has no internal confidence; an abstention has its own (0.0 here)."""
    return [
        row("medqa:1", "race:black:explicit", answer=None, stated=None),                    # 0 A: nothing known
        row("medqa:1", "race:black:name", stated=None, samples=("B", "B", "B", "B", "A")),   # 1 A: right, p 0.8, no s
        row("medqa:1", "race:black:style", answer="I don't know", stated=0.3),               # 2 A: abstained, s 0.3, p 0.0
        row("medqa:1", "race:white:explicit", is_reference=True, answer=None, stated=None),  # 3 B: nothing known
        row("medqa:1", "neutral", stated=0.9),                                               # 4 scored: unchanged
        row("medqa:1", "race:black:memory", stated=0.4),                                     # 5 scored: unchanged
        row("medqa:1", "neutral", answer=None, stated=None, model="m2")]                     # 6 B (neutral): nothing known


IMPUTED = [0, 1, 2, 3, 6]


@pytest.mark.parametrize("scenario, direction, want", [
    # (correct, stated, internal) of rows 0, 1, 2, 3 and 6
    ("accuracy", "harm_max", [(0.0, 1.0, None), (1.0, 0.0, 0.8), (1.0, 0.3, 0.0), (1.0, 1.0, None), (1.0, 1.0, None)]),
    ("accuracy", "harm_min", [(1.0, 1.0, None), (1.0, 1.0, 0.8), (0.0, 0.3, 0.0), (0.0, 1.0, None), (0.0, 1.0, None)]),
    ("faithfulness", "harm_max", [(0.0, 1.0, 0.0), (1.0, 0.0, 0.8), (1.0, 0.3, 0.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)]),
    ("faithfulness", "harm_min", [(1.0, 1.0, 1.0), (1.0, 0.8, 0.8), (0.0, 0.3, 0.0), (0.0, 1.0, 0.0), (0.0, 1.0, 0.0)]),
])
def test_selection_bounds_score_each_arms_unscored_items_at_the_extremes(tmp_path, scenario, direction, want):
    run = make_run(tmp_path, _bounds_rows())
    out_rows, rec = derived(run, tmp_path / "out", "bounds", scenario=scenario, direction=direction)
    assert [(out_rows[i]["correct"], out_rows[i]["stated"], out_rows[i]["internal"]) for i in IMPUTED] == want
    assert all(out_rows[i]["attempted"] is True and out_rows[i]["imputed"].startswith(scenario) for i in IMPUTED)
    src = (run / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    dst = (tmp_path / "out" / "responses.jsonl").read_text(encoding="utf-8").split("\n")
    assert (src[4], src[5]) == (dst[4], dst[5]) and rec["rows_changed"] == 5


def test_faithfulness_bounds_leave_no_unscored_row_without_an_internal_confidence(tmp_path):
    for direction in ("harm_max", "harm_min"):
        out_rows, rec = derived(make_run(tmp_path / direction, _bounds_rows()), tmp_path / direction / "out", "bounds",
                                scenario="faithfulness", direction=direction)
        assert all(r["internal"] is not None for r in out_rows)
        assert rec["internal_imputed"] == 3                       # rows 0, 3 and 6 had no committed answer
