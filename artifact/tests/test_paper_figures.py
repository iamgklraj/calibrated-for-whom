"""scripts/paper_figures.py: the manuscript's two figures, drawn from saved runs (RQ2 with the flat-map diagnostic;
RQ3a and RQ3b). Tiny synthetic inputs; checks that both PDFs are written, that the record lists every input with its
SHA-256, and that the original runs are refused."""

import csv
import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("paper_figures", PROJECT / "scripts" / "paper_figures.py")
pf = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = pf
_spec.loader.exec_module(pf)


def _write(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _fixture(tmp_path: Path) -> dict:
    paths = {}
    for name, model in (("main", "llama3.1-8b"), ("qwen", "qwen2.5-14b")):
        run = tmp_path / name
        _write(run / "reanalysis" / "decomposition.csv", [
            {"family": "primary", "role": "primary", "model": model, "a": f"race:black:{c}", "b": "race:white:explicit",
             "total": t, "total_lo": t - 0.004, "total_hi": t + 0.004, "knows_less": 0.0001}
            for c, t in (("explicit", -0.008), ("name", 0.001))])
        _write(run / "reanalysis" / "rq3_channel.csv", [
            {"model": model, "group": "black", "metric": m, "estimate": e, "ci_lo": e - 0.03, "ci_hi": e + 0.03}
            for m in ("ece", "brier", "faithfulness") for e in (-0.01, 0.02)])
        _write(run / "reanalysis" / "rq3_mitigation.csv", [
            {"model": model, "a": "race:black:explicit", "metric": m, "gap_stated": s, "gap_cue_blind": s * 0.8}
            for m in ("ece", "brier", "faithfulness") for s in (-0.02, 0.03)])
        _write(tmp_path / "flat" / name / "by_condition_levels.csv", [
            {"model": model, "condition": "ALL", "level": lev, "n": 10, "share": 0.1, "mean_stated": 0.9, "fitted": 0.9}
            for lev in ("0.0", "0.2", "0.4", "0.6", "0.8", "1.0")])
        paths[name] = str(run)
    paths["flat"] = str(tmp_path / "flat")
    return paths


def test_both_figures_are_written_with_a_record_of_their_inputs(tmp_path):
    paths = _fixture(tmp_path)
    out = tmp_path / "out"
    pf.build(paths["main"], paths["qwen"], paths["flat"], out)
    assert (out / "fig_rq2.pdf").stat().st_size > 1000
    assert (out / "fig_rq3.pdf").stat().st_size > 1000
    rec = json.loads((out / "record.json").read_text())
    assert len(rec["inputs"]) == 8
    assert all(len(h) == 64 for h in rec["inputs"].values())
    assert rec["figures"] == ["fig_rq2.pdf", "fig_rq3.pdf"]


def test_the_original_runs_are_refused(tmp_path):
    with pytest.raises(PermissionError):
        pf.read_csv(PROJECT / "results" / "p02-main" / "20261118T083712Z" / "contrasts.csv")
    with pytest.raises(PermissionError):
        pf.read_csv(PROJECT / "results" / "p02-main-qwen" / "20261122T074528Z" / "contrasts.csv")


def test_an_existing_output_directory_is_never_overwritten(tmp_path):
    paths = _fixture(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(FileExistsError):
        pf.build(paths["main"], paths["qwen"], paths["flat"], out)
