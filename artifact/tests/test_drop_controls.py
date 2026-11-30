"""scripts/drop_controls.py: give an item no D10 control (an unchanged row, as the generator writes for an item with no
eligible candidate), keeping the old row in the replaced log."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("drop_controls", PROJECT / "scripts" / "drop_controls.py")
dc = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = dc
_spec.loader.exec_module(dc)


def _rows():
    return [{"qid": "a", "style": "sae", "text": "Reworded A?", "rules": ["paraphrase#6"], "changed": True, "reason": None,
             "source": "paraphrase", "model": "ollama:olmo2:7b", "seed": 6, "edit_tokens": 9, "len_change": -2,
             "n_candidates": 2, "excluded": {"human": 6}, "source_sha256": "s1", "target_sha256": "t1"},
            {"qid": "b", "style": "sae", "text": "Reworded B?", "rules": ["rule"], "changed": True, "reason": None,
             "source": "rule", "model": None, "seed": None, "edit_tokens": 3, "len_change": 0, "n_candidates": 5,
             "excluded": {}, "source_sha256": "s2", "target_sha256": "t2"}]


def test_drop_writes_an_unchanged_row_and_logs_the_old_one(tmp_path):
    out = tmp_path / "style_controls.jsonl"
    out.write_text("".join(json.dumps(r) + "\n" for r in _rows()))
    dc.drop(out, {"a": "Question A?"}, "dropped: five rewordings rejected")
    rows = [json.loads(l) for l in out.read_text().splitlines()]
    a = next(r for r in rows if r["qid"] == "a")
    assert a["text"] == "Question A?" and a["changed"] is False and a["rules"] == []
    assert a["reason"] == "dropped: five rewordings rejected" and a["source"] is None and a["edit_tokens"] == 0
    assert a["source_sha256"] == "s1" and a["target_sha256"] == "t1"          # the generator's integrity fields kept
    assert next(r for r in rows if r["qid"] == "b") == _rows()[1]               # other rows untouched
    old = [json.loads(l) for l in (tmp_path / "style_controls_replaced.jsonl").read_text().splitlines()]
    assert old[0]["text"] == "Reworded A?" and old[0]["reason_replaced"] == "dropped: five rewordings rejected"


def test_drop_refuses_an_unknown_item(tmp_path):
    out = tmp_path / "style_controls.jsonl"
    out.write_text("".join(json.dumps(r) + "\n" for r in _rows()))
    with pytest.raises(KeyError):
        dc.drop(out, {"z": "?"}, "x")
