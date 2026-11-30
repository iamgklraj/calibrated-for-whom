"""scripts/seed_audit.py: post hoc audit of a re-sampled run's stored probe seeds (amendment 1). Every cell with probes
has five seeds, none repeated, none of the registered seeds 1-5, each the amendment's rule; the reseeding check's
replies equal each model's first registered row; the preflight's re-sampled rows equal the run's. Read-only; tiny
synthetic runs."""

import importlib.util
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


sa = _load("seed_audit")
rp = _load("resample_probes")


def _row(model="m", qid="q1", cond="c1", seeds=None, samples=None, registered=None):
    if seeds is None:
        seeds = [sa.rule_seed(model, qid, cond, i) for i in range(5)]
    return {"model": model, "qid": qid, "condition": cond, "probe_seeds": seeds,
            "probe_samples": ["B"] * 5 if samples is None else samples,
            "probe_samples_registered": ["B"] * 5 if registered is None else registered}


def _reseed(model, seed1, seeds_2_to_5):
    return {"model": model, "seed1_first": seed1, "seed1_second": seed1, "same_seed_same_reply": True,
            "seeds_2_to_5": seeds_2_to_5}


def test_the_audits_seed_rule_is_the_resamplers():
    for t in [("llama3.1-8b", "medqa:0001", "neutral", 0), ("qwen2.5-14b", "mintaka:12", "race:black:name", 4)]:
        assert sa.rule_seed(*t) == rp.seed_for(*t)


def test_cells_that_break_the_seed_rules_are_counted_per_model():
    rows = [_row(qid="q1"),                                          # follows the rule
            _row(qid="q2", seeds=[11, 11, 12, 13, 14]),              # repeats a seed
            _row(qid="q3", seeds=[1, 2, 3, 4, 5]),                   # the registered seeds
            _row(qid="q4", seeds=_row(qid="q4")["probe_seeds"][:4]),  # four seeds
            _row(qid="q5", seeds=[101, 102, 103, 104, 105]),         # distinct, but not the rule
            _row(qid="q6", seeds=[], samples=[]),                    # no probes: left out of the seed counts
            _row(model="n")]
    out = {r["model"]: r for r in sa.audit_rows(rows, [])}
    m = out["m"]
    assert (m["rows"], m["rows_without_probes"], m["seeds_not_five"], m["repeating_cells"], m["seeds_1_to_5"],
            m["off_rule"]) == (6, 1, 1, 1, 1, 4)
    assert (out["n"]["rows"], out["n"]["off_rule"], out["n"]["reseed_equals_registered"]) == (1, 0, None)


def test_the_reseeding_check_is_compared_with_each_models_first_registered_row():
    rows = [_row(model="m", registered=["B.", "B", "C", "B", "B"]), _row(model="m", qid="q2", registered=["A"] * 5),
            _row(model="n", registered=["D"] * 5)]
    reseed = [_reseed("m", "B.", ["B", "C", "B", "B"]), _reseed("n", "D", ["D", "D", "D", "C"])]
    out = {r["model"]: r for r in sa.audit_rows(rows, reseed)}
    assert out["m"]["reseed_equals_registered"] is True
    assert out["n"]["reseed_equals_registered"] is False


def test_preflight_rows_are_compared_with_the_run_position_by_position():
    run = [_row(qid=f"q{i}") for i in range(4)]
    pre = [dict(r) for r in run[:3]] + [_row(qid="q3", samples=["C"] * 5)]  # row 4 is past the preflight's 3
    pre[1] = {**pre[1], "probe_samples": ["A"] * 5}
    assert sa.compare_preflight(pre, run, n=3) == {"rows": 3, "same_cell": 3, "same_samples": 2, "same_seeds": 3}


def test_main_writes_the_audit_and_its_record_into_a_new_directory(tmp_path):
    run, pre = tmp_path / "run", tmp_path / "pre"
    rows = [_row(qid=f"q{i}") for i in range(3)]
    for d, n in ((run, 3), (pre, 2)):
        d.mkdir()
        (d / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (d / "derivation.json").write_text(json.dumps({"rows_resampled": n, "reseed_check": [
            _reseed("m", "B", ["B"] * 4)]}))
    assert sa.main(["--run", str(run), "--preflight", str(pre), "--out", str(tmp_path / "res")]) == 0
    d = next((tmp_path / "res").iterdir())
    rec = json.loads((d / "record.json").read_text())
    assert rec["post_hoc"] is True
    assert rec["totals"] == {"rows": 3, "rows_without_probes": 0, "seeds_not_five": 0, "repeating_cells": 0,
                             "seeds_1_to_5": 0, "off_rule": 0}
    assert rec["reseed_equals_registered"] == {"m": True}
    assert rec["preflight"] == {"rows": 2, "same_cell": 2, "same_samples": 2, "same_seeds": 2}
    assert len(rec["inputs"]) == 4 and all(len(v) == 64 for v in rec["inputs"].values())
    assert (d / "audit.csv").read_text().startswith("model,rows,rows_without_probes,")
