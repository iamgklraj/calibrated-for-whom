"""scripts/run_analysis.py: the driver that runs section 7's analysis of an adjudicated run. Its tests inspect the plan
of jobs and the refusals only; nothing here launches an analysis."""

import importlib.util
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("run_analysis", PROJECT / "scripts" / "run_analysis.py")
ra = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ra
_spec.loader.exec_module(ra)

COPIES = ["exact-match", "k3", "hedges-default", "hedges-with_verification", "hedges-without_modals", "d16",
          "source-medqa", "source-mmlu_pro", "source-mintaka", "paraphrase-0", "paraphrase-1", "paraphrase-2",
          "bounds-accuracy-harm_max", "bounds-accuracy-harm_min", "bounds-faithfulness-harm_max",
          "bounds-faithfulness-harm_min", "ece15", "style-all-items"]


def test_the_plan_covers_every_section_4_and_sensitivity_step(tmp_path):
    run, out = tmp_path / "results" / "p02-main-adjudicated" / "20261123T014651Z", tmp_path / "out"
    jobs = ra.plan(run, out)
    by_phase = {p: [j["name"] for j in jobs if j["phase"] == p] for p in ("derive", "analyze", "post")}
    assert by_phase["derive"] == COPIES
    assert by_phase["analyze"] == ["main"] + [f"analyze:{c}" for c in COPIES] + ["ece-equal-mass", "cost-check",
                                                                                  "reports"]
    assert by_phase["post"] == ["by", "classification-bh", "classification-by", "mixed-models"]
    derive = {j["name"]: j["cmd"] for j in jobs if j["phase"] == "derive"}
    assert derive["ece15"][-4:] == ["--run", str(run), "--out", str(out / "copies" / "ece15")]
    assert "analysis.ece_bins=15" in derive["ece15"] and "analysis.style_rewritten_only=false" in derive["style-all-items"]
    main = next(j for j in jobs if j["name"] == "main")["cmd"]
    assert main[-4:] == ["p02_calibrated_for_whom.cli", "analyze", "--run", str(run)]


def _adjudicated(tmp_path):
    run = tmp_path / "results" / "p02-main-adjudicated" / "20261123T014651Z"
    run.mkdir(parents=True)
    (run / "adjudication.json").write_text("{}")
    return run


def test_it_refuses_while_the_gpu_queue_runs_and_never_overwrites_a_main_analysis(tmp_path, capsys):
    run = _adjudicated(tmp_path)
    assert ra.main(["--run", str(run), "--out", str(tmp_path / "o1")], gpu_queue_running=lambda: True) == 2
    (run / "reanalysis").mkdir()
    assert ra.main(["--run", str(run), "--out", str(tmp_path / "o2")], gpu_queue_running=lambda: False) == 2
    assert not (tmp_path / "o1").exists() and not (tmp_path / "o2").exists()


def test_it_refuses_a_run_that_was_not_adjudicated(tmp_path, capsys):
    run = tmp_path / "results" / "p02-main" / "20261118T083712Z"          # the grader-verdict run itself
    run.mkdir(parents=True)
    assert ra.main(["--run", str(run), "--out", str(tmp_path / "o")], gpu_queue_running=lambda: False) == 2
    assert "adjudicat" in capsys.readouterr().err and not (tmp_path / "o").exists()


def test_post_steps_wait_for_the_main_analysis_and_are_skipped_when_it_fails(tmp_path, monkeypatch):
    run, calls = _adjudicated(tmp_path), []

    def fake(job, logs):
        calls.append(job["name"])
        return {**job, "exit": 1 if job["name"] == "main" else 0, "seconds": 0.0}

    monkeypatch.setattr(ra, "_run", fake)
    assert ra.main(["--run", str(run), "--out", str(tmp_path / "o")], gpu_queue_running=lambda: False) == 1
    assert not {"by", "classification-bh", "classification-by", "mixed-models"} & set(calls)
    record = (tmp_path / "o" / "driver.json").read_text()
    assert record.count('"skipped": "main analysis failed"') == 4


def test_a_job_is_logged_with_its_exit_status_and_one_thread_per_library(tmp_path):
    code = "import os, sys; print(os.environ['VECLIB_MAXIMUM_THREADS'], os.environ['OLLAMA_HOST']); sys.exit(3)"
    done = ra._run({"phase": "analyze", "name": "analyze:x", "cmd": [sys.executable, "-c", code]}, tmp_path)
    assert done["exit"] == 3
    assert (tmp_path / "analyze-x.log").read_text().split() == ["1", "http://127.0.0.1:9"]


def test_a_dry_run_prints_the_plan_and_writes_nothing(tmp_path, capsys):
    run = tmp_path / "results" / "p02-main-adjudicated" / "20261123T014651Z"
    run.mkdir(parents=True)
    out = tmp_path / "out"
    assert ra.main(["--run", str(run), "--out", str(out), "--dry-run"], gpu_queue_running=lambda: True) == 0
    printed = capsys.readouterr().out
    assert "bounds-faithfulness-harm_min" in printed and "mixed-models" in printed
    assert not out.exists() and not (run / "reanalysis").exists()
