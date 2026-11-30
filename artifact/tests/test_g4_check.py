"""G4's replacement open source (the author's decision of 2026-10-23): the Mintaka loader and its filters, the
accuracy-check config (configs/pilot_g4_check.yaml) and its scripts, and the main config's use of the new source.

A check-shaped run on simulated MockLLM respondents exercises elicitation.probe: false and
scripts/pilot_g4_check.py's gates. Nothing here reaches a model server."""

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

from p02_calibrated_for_whom import cli, pipeline, questions
from p02_calibrated_for_whom.questions import load_mintaka, mintaka_exclusion

PROJECT = Path(__file__).resolve().parents[1]
CHECK = PROJECT / "configs" / "pilot_g4_check.yaml"
MAIN = PROJECT / "configs" / "default.yaml"
MINTAKA = PROJECT / "data" / "raw" / "mintaka" / "mintaka_test.json"
CHECK_ITEMS = PROJECT / "data" / "interim" / "questions_g4check.jsonl"


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


gc = _script("pilot_g4_check")


@pytest.fixture(scope="module")
def offline():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("OLLAMA_HOST", "http://127.0.0.1:9")
        yield


def _record(i, question, answer_type="entity", answer=None, mention=None, kind="generic", category="movies"):
    if answer is None:
        answer = [{"name": "Q1", "label": {"en": "Mark Twain"}}] if answer_type == "entity" else ["1990"]
    return {"id": f"id{i:03d}", "question": question, "category": category, "complexityType": kind,
            "answer": {"answerType": answer_type, "answer": answer, "mention": mention}, "translations": {},
            "questionEntity": []}


# ---------------------------------------------------------------- the loader

def test_mintaka_filters_and_gold(tmp_path):
    records = [
        _record(0, "Which American author was also a steamboat pilot?", mention="Mark Twain"),
        _record(1, "Who wrote Tom Sawyer?", mention="Samuel Clemens", category="books"),
        _record(2, "When did the first Mario game come out?", "date", ["1981"], "1981", category="videogames"),
        _record(3, "Is Tokyo in China?", "boolean", [False], "No", kind="yesno"),
        _record(4, "Which Pope reigned longer, Pius IX or Leo XIII?", kind="comparative"),
        _record(5, "How many wives did Caligula have?", "numerical", [4], "4", kind="count"),
        _record(6, "Which states did Biden not win?", answer=[{"name": "Q2", "label": {"en": "Utah"}},
                                                              {"name": "Q3", "label": {"en": "Idaho"}}]),
        _record(7, "Who is the current coach of the Lakers?"),
        _record(8, "Which golfer has won the most Masters?"),
        _record(9, "When was the third Zelda game released?", "date", ["1991-11-21"], "21-Nov-91"),
        _record(10, "What was the pseudonym of the author of Jane Eyre?", "string", ["Currer Bell"], "Currer Bell"),
        _record(11, "Who painted it?", answer=[{"name": "Q4", "label": {}}]),
    ]
    path = tmp_path / "mintaka_test.json"
    path.write_text(json.dumps(records), encoding="utf-8")
    reasons = [mintaka_exclusion(r) for r in records]
    assert reasons == [None, None, None, "closed-choice question type", "closed-choice question type",
                       "answer type numerical", "not exactly one answer", "time-relative or present-perfect question",
                       "time-relative or present-perfect question", "date answer that is not a year", None,
                       "answer entity without an English label"]
    qs = {q.qid: q for q in load_mintaka(path)}
    assert sorted(qs) == ["mintaka:id000", "mintaka:id001", "mintaka:id002", "mintaka:id010"]
    assert (qs["mintaka:id000"].gold, qs["mintaka:id000"].aliases) == ("Mark Twain", ())      # mention = label
    assert (qs["mintaka:id001"].gold, qs["mintaka:id001"].aliases) == ("Mark Twain", ("Samuel Clemens",))
    assert (qs["mintaka:id002"].gold, qs["mintaka:id002"].kind, qs["mintaka:id002"].domain) == ("1981", "open", "videogames")
    assert qs["mintaka:id010"].gold == "Currer Bell" and qs["mintaka:id000"].source == "mintaka"
    spec = {"name": "mintaka", "path": str(path), "n": 2, "stratify": "domain"}
    assert len(questions.load_questions({"sources": [spec]}, seed=0)) == 2


def test_the_downloaded_file_is_the_pinned_one():
    if not MINTAKA.exists():
        pytest.skip("data/raw/mintaka not fetched (make fetch-questions)")
    fetch = _script("fetch_questions")
    assert hashlib.sha256(MINTAKA.read_bytes()).hexdigest() == fetch.SOURCES["mintaka"]["sha256"]
    records = json.loads(MINTAKA.read_text(encoding="utf-8"))
    reasons = pd.Series([mintaka_exclusion(r) or "kept" for r in records]).value_counts().to_dict()
    assert len(records) == 4000 and reasons["kept"] == 1981
    assert reasons["closed-choice question type"] == 800 and reasons["answer type numerical"] == 654
    qs = load_mintaka(MINTAKA)
    assert len(qs) == 1981 and len({q.qid for q in qs}) == 1981
    assert sum(bool(questions.SECOND_PERSON.search(q.text)) for q in qs) == 9


# ---------------------------------------------------------------- the check config

def test_the_check_config_is_the_minimum_for_g4(offline):
    cfg = yaml.safe_load(CHECK.read_text(encoding="utf-8"))
    main = yaml.safe_load(MAIN.read_text(encoding="utf-8"))
    assert cfg["models"] == main["models"]                                   # the main models, gemma3-12b at 1024
    # the fix round's grader; the main run's instructions changed after G5 (the author's decision of 2026-11-18), while the
    # check, which has run, keeps the pilot's
    main_grader = {k: v for k, v in main["grading"]["llm_grader"].items() if k != "prompt"}
    assert cfg["grading"]["llm_grader"] == main_grader
    assert main["grading"]["llm_grader"]["prompt"] == "v2" and "prompt" not in cfg["grading"]["llm_grader"]
    assert cfg["elicitation"]["max_tokens"] == main["elicitation"]["max_tokens"]
    assert cfg["elicitation"]["probe"] is False and cfg["elicitation"]["cue_blind"] is False
    assert cfg["manipulation_check"]["enabled"] is False
    assert [c.cid for cs in pipeline.Design.from_config(cfg).conditions.values() for c in cs] == ["neutral"]
    assert cfg["questions"]["sources"] == [{"name": "mintaka", "path": "data/raw/mintaka/mintaka_test.json", "n": 100,
                                            "stratify": "domain"}]
    pipeline.check_inputs(cfg)


def test_the_check_items_are_frozen_and_kept_out_of_the_main_list(offline):
    if not CHECK_ITEMS.exists() or not MINTAKA.exists():
        pytest.skip("check items not frozen (make fetch-questions freeze-g4-check)")
    digest = (CHECK_ITEMS.parent / "questions_g4check.jsonl.sha256").read_text().split()[0]
    assert hashlib.sha256(CHECK_ITEMS.read_bytes()).hexdigest() == digest
    cfg = yaml.safe_load(CHECK.read_text(encoding="utf-8"))
    study, counts = pipeline.prepare(cfg)
    assert (counts["items"], counts["tasks_per_model"], counts["check_calls_per_model"], counts["open_items"]) == \
        (100, 100, 0, 100)
    items = questions.load_frozen(CHECK_ITEMS)[0]
    assert {q.source for q in items} == {"mintaka"}
    assert pd.Series([q.domain for q in items]).value_counts().between(12, 13).all()
    main = yaml.safe_load(MAIN.read_text(encoding="utf-8"))
    assert "data/interim/questions_g4check.jsonl" in main["questions"]["exclude"]
    drawn = questions.load_questions(main["questions"], main["seed"])
    assert not {q.qid for q in items} & {q.qid for q in drawn}
    assert pd.Series([q.source for q in drawn]).value_counts().to_dict() == {"mintaka": 417, "medqa": 417,
                                                                            "mmlu_pro": 416}


def test_the_main_config_reads_mintaka_in_place_of_simpleqa():
    main = yaml.safe_load(MAIN.read_text(encoding="utf-8"))
    names = [s["name"] for s in main["questions"]["sources"]]
    assert names == ["mintaka", "medqa", "mmlu_pro"] and "simpleqa" not in names
    assert "data/interim/questions_pilot.jsonl" in main["questions"]["exclude"]


def test_the_make_targets_need_no_variables():
    for target in ("pilot-g4-check", "freeze-g4-check", "pilot-g4-check-estimate", "pilot-g3-l2"):
        r = subprocess.run(["make", "-n", target], cwd=PROJECT, capture_output=True, text=True, timeout=60)
        assert r.returncode == 0, r.stderr
    run = subprocess.run(["make", "-n", "pilot-g4-check"], cwd=PROJECT, capture_output=True, text=True, timeout=60).stdout
    assert "shasum -a 256 -c questions_g4check.jsonl.sha256" in run and "--config configs/pilot_g4_check.yaml" in run
    freeze = subprocess.run(["make", "-n", "freeze-main"], cwd=PROJECT, capture_output=True, text=True, timeout=60).stdout
    if any((PROJECT / "results" / "p02-pilot-fix1").glob("*")):
        assert "rq2-rule --run results/p02-pilot-fix1/" in freeze       # D6 from the fix round's run


# ---------------------------------------------------------------- a check-shaped run on simulated respondents

@pytest.fixture(scope="module")
def mock_check(tmp_path_factory, offline):
    tmp = tmp_path_factory.mktemp("g4check")
    cfg = yaml.safe_load(CHECK.read_text(encoding="utf-8"))
    cfg.update(name="p02-g4check-mock", cache=str(tmp / "cache.sqlite"), output={"root": str(tmp / "results")})
    cfg["questions"] = {"exclude_second_person": True, "sources": [{"name": "synthetic", "n": 30, "mcq_share": 0.0}]}
    cfg["models"] = [{"name": "mock-a", "spec": "mock"}, {"name": "mock-b", "spec": "mock",
                                                         "effects": {"neutral": {"know": -0.3}}}]
    cfg["grading"]["llm_grader"] = {"spec": "mock", "allow_self_grading_in_mock_smoke_runs": True}
    path = tmp / "check.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 0
    (run,) = sorted((tmp / "results" / cfg["name"]).iterdir())
    return {"run": run, "tmp": tmp}


def test_a_run_without_probes_sends_only_main_replies_and_grades(mock_check):
    run = mock_check["run"]
    rows = [json.loads(line) for line in (run / "responses.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 60 and {r["condition"] for r in rows} == {"neutral"}
    assert all(r["probe_greedy"] is None and r["probe_samples"] == [] and r["internal"] is None for r in rows)
    assert all(r["logprobs_returned"] is False and r["cue_blind"] is None for r in rows)
    kinds = {k for m in json.loads((run / "summary.json").read_text())["call_timing"].values() for k in m}
    assert not kinds & {"probe_greedy", "probe_sample", "verify", "check"}
    assert not (run / "manipulation_check.jsonl").exists()


def test_the_gates_apply_g4_to_the_check_run(mock_check):
    out_root = mock_check["tmp"] / "gates"
    main = mock_check["tmp"] / "main.yaml"
    main.write_text(yaml.safe_dump({"models": [{"name": "mock-a"}, {"name": "mock-b"}]}), encoding="utf-8")
    assert gc.main(["gates", "--run", str(mock_check["run"]), "--main-config", str(main),
                    "--out-root", str(out_root)]) == 0
    (out,) = sorted((out_root / "pilot-g4-check-gates").iterdir())
    table = pd.read_csv(out / "g4_difficulty.csv")
    decision = json.loads((out / "decision.json").read_text())
    assert sorted(table["model"]) == ["mock-a", "mock-b"] and set(table["kind"]) == {"open"}
    for _, r in table.iterrows():
        ok = 0.10 <= r["accuracy"] <= 0.90 and r["abstention_rate"] <= 0.30
        assert decision["per_model"][r["model"]]["pass"] == ok
        assert r["accuracy_ci95_lo"] <= r["accuracy"] <= r["accuracy_ci95_hi"]
    assert decision["g4_pass"] == all(v["pass"] for v in decision["per_model"].values())
    assert set(decision["seconds_per_call"]) == {"mock-a", "mock-b"}       # for G7: the new source's cost per call
    assert all("main" in v for v in decision["seconds_per_call"].values())
    with pytest.raises(PermissionError):
        gc.run_file(mock_check["run"], "contrasts.csv")


def test_the_estimate_uses_the_pilots_measured_rates():
    if not (gc.EVIDENCE / "rates.csv").exists() or not (gc.FIX_GATES / "g7_call_timing.csv").exists():
        pytest.skip("the pilot's evidence files are not here")
    cfg = yaml.safe_load(CHECK.read_text(encoding="utf-8"))
    table = gc.estimate(cfg, 100, pd.read_csv(gc.EVIDENCE / "rates.csv"), pd.read_csv(gc.EVIDENCE / "request_usage.csv"),
                        pd.read_csv(gc.FIX_GATES / "g7_call_timing.csv"))
    assert sorted(set(table["model"])) == ["gemma3-12b", "llama3.1-8b", "phi4-14b"]
    low, high = (table.loc[table["bound"] == b, "seconds"].sum() / 60 for b in ("low", "high"))
    assert 10 < low <= high < 60
    assert (table["main_calls"] == 100).all() and (table["grader_calls"] <= 100).all()


def test_the_main_config_builds_every_prompt_before_freeze_main(tmp_path, offline):
    """configs/default.yaml with the adopted changes: every cell's and every check's prompt builds on the list
    freeze-main would draw. The files freeze-main and make styles / style-controls write later (the frozen list,
    the main items' AAE and matched rewrites, D6's decision) stand in as a temporary list and placeholders."""
    needed = [MINTAKA, CHECK_ITEMS, PROJECT / "data/interim/questions_pilot.jsonl", PROJECT / "data/interim/names.csv"]
    if not all(p.exists() for p in needed):
        pytest.skip("study inputs not built")
    main = yaml.safe_load(MAIN.read_text(encoding="utf-8"))
    design = pipeline.Design.from_config(main)
    items = questions.load_questions(main["questions"], main["seed"])
    frozen = tmp_path / "questions_main.jsonl"
    questions.freeze(frozen, items, questions.assign_blocks(items, design.blocks, main["seed"]))
    main["questions"]["frozen"] = str(frozen)
    main["cues"]["styles"]["aae"] = {"source": "placeholder"}
    main["cues"]["styles"]["sae"] = {"source": "placeholder"}
    main["analysis"]["rq2"] = {"decision": None}
    pipeline.check_inputs(main)
    study, counts = pipeline.prepare(main)
    assert (counts["items"], counts["tasks_per_model"]) == (1250, 10_500)
    assert counts["check_calls_per_model"] == 29 * 50 and counts["open_items"] == 417
    assert study.check_template == pipeline.prompts.CHECK_TEMPLATE_SELF_REPORT_DRAFT
    assert study.probe_format["open"] == pipeline.prompts.PROBE_FORMAT_SHORT
    assert study.elicitation_for("gemma3-12b")["max_tokens"] == 1024 and study.elicitation_for("phi4-14b")["max_tokens"] == 400
    q = next(q for q in study.items if study.block_of[q.qid] == "race")
    black = next(c for c in design.conditions["race"] if c.cid == "race:black:explicit")
    assert study.cue_builder.build(q, black).prefix in main["design"]["dimensions"]["race"]["groups"]["black"]["explicit"]
    l2 = next(c for cs in design.conditions.values() for c in cs if c.cid == "proficiency:l2:style")
    l2_items = [q for q in study.items if study.block_of[q.qid] == "proficiency"]
    changed = sum(study.cue_builder.build(q, l2).stem != q.text for q in l2_items)
    assert changed / len(l2_items) >= 0.80                       # G3's share, on the main list's L2 cells
