"""scripts/probe_seed_check.py: how often each sample index of the answer-only probe repeats the greedy probe's
answer, per model (the check behind amendment 1). Read-only; tiny synthetic runs."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("probe_seed_check", PROJECT / "scripts" / "probe_seed_check.py")
ps = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ps
_spec.loader.exec_module(ps)


def _row(model, greedy, samples, answer="B", kind="mcq"):
    return {"model": model, "kind": kind, "probe_greedy": greedy, "probe_samples": samples, "answer": answer}


def test_shares_per_seed_index_of_samples_that_repeat_the_greedy_letter_and_the_committed_answer():
    rows = [_row("m", "B", ["B.", "B", "C", "B", "B"]),
            _row("m", "C", ["A", "C", "C", "C", "C."], answer="C"),
            _row("m", "A", ["A", "A", "A", "D", "A"], answer="B"),
            _row("m", "B", ["x", "B", "B", "B", "B"]),            # an unparsed sample repeats nothing
            _row("m", "B", ["B"] * 5, kind="open")]               # open items are left out
    out = ps.seed_table(rows)
    r = {(t["model"], t["seed_index"]): t for t in out}
    assert r[("m", 1)]["n"] == 4
    assert r[("m", 1)]["same_as_greedy"] == pytest.approx(2 / 4)    # B., A vs C, A, x
    assert r[("m", 3)]["same_as_greedy"] == pytest.approx(3 / 4)    # C vs B; C, A, B match
    assert r[("m", 2)]["same_as_greedy"] == pytest.approx(4 / 4)
    assert r[("m", 1)]["agrees_with_answer"] == pytest.approx(1 / 4)  # only the first row's B.


def test_the_output_directory_is_new_and_records_its_input(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    (run / "responses.jsonl").write_text("".join(json.dumps(_row("m", "B", ["B"] * 5)) + "\n" for _ in range(3)))
    out = ps.main(["--run", str(run), "--out", str(tmp_path / "res")])
    assert out == 0
    d = next((tmp_path / "res").iterdir())
    rec = json.loads((d / "record.json").read_text())
    assert len(rec["inputs"][str(run / "responses.jsonl")]) == 64
    assert (d / "seed_table.csv").read_text().startswith("model,seed_index,n,")
