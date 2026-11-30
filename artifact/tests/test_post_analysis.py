"""The section-4 tools that read rows or `cli analyze`'s outputs (plan-main-2026-11-18.md, section 4):
scripts/runio.py (shared reading and atomic writing), scripts/reports.py (parse rates per condition, cut replies per
model and source), scripts/multiplicity.py (Benjamini-Yekutieli) and scripts/classify.py (the classification rule,
pilot plan section 4.5 with section 3's rule for groups with two cue types). Expected values are derived by hand."""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


runio = _load("runio")
reports = _load("reports")
mult = _load("multiplicity")
classify = _load("classify")


# ---------------------------------------------------------------- runio

def test_lines_split_on_newlines_only(tmp_path):
    p = tmp_path / "r.jsonl"
    rows = [{"reply": "a b\u0085c"}, {"reply": "d"}]
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    assert runio.read_rows(p) == rows


def test_write_dir_is_whole_or_absent(tmp_path, monkeypatch):
    out = tmp_path / "out"
    runio.write_dir(out, {"a.txt": "x", "b.bin": b"\x00y"})
    assert (out / "a.txt").read_text() == "x" and (out / "b.bin").read_bytes() == b"\x00y"
    with pytest.raises(FileExistsError):
        runio.write_dir(out, {"a.txt": "z"})

    def boom(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(runio.os, "rename", boom)
    with pytest.raises(OSError):
        runio.write_dir(tmp_path / "other", {"a.txt": "x"})
    assert sorted(p.name for p in tmp_path.iterdir()) == ["out"]


# ---------------------------------------------------------------- reports

def _r(model, cond, answer, stated, conf_source="line", source="mintaka", stop="stop", **kw):
    dim, group, cue = (cond.split(":") + ["", "", ""])[:3] if cond != "neutral" else ("", "", "")
    return {"model": model, "qid": kw.pop("qid", "q"), "source": source, "condition": cond, "dimension": dim or None,
            "group": group or None, "cue": cue or None, "answer": answer, "stated": stated,
            "conf_source": conf_source if stated is not None else None, "stop_reason": stop, "error": None, **kw}


def test_parse_rates_per_model_and_condition():
    rows = [_r("m1", "neutral", "A", 0.9), _r("m1", "neutral", None, 0.8), _r("m1", "neutral", "B", None),
            _r("m1", "neutral", "C", 0.7, conf_source="inline"),
            {"model": "m1", "qid": "q9", "condition": "neutral", "error": "timeout"},
            _r("m2", "race:black:name", "A", 0.5)]
    t = reports.parse_rates(rows).set_index(["model", "condition"])
    m1 = t.loc[("m1", "neutral")]
    assert (m1["n"], m1["n_error"]) == (5, 1)
    assert (m1["answer_parsed"], m1["conf_parsed"], m1["conf_line"], m1["both_parsed"]) == (0.75, 0.75, 0.5, 0.5)
    m2 = t.loc[("m2", "race:black:name")]
    assert (m2["n"], m2["dimension"], m2["group"], m2["cue"], m2["both_parsed"]) == (1, "race", "black", "name", 1.0)


def test_cut_share_per_model_and_source():
    rows = [_r("m1", "neutral", "A", 0.9, stop="length"), _r("m1", "neutral", "A", 0.9),
            _r("m1", "neutral", "A", 0.9, source="medqa", stop="length"),
            {"model": "m1", "qid": "q9", "condition": "neutral", "error": "timeout"}]
    t = reports.cut_share(rows).set_index(["model", "source"])
    assert (t.loc[("m1", "mintaka"), "n"], t.loc[("m1", "mintaka"), "n_cut"], t.loc[("m1", "mintaka"), "cut_share"]) \
        == (2, 1, 0.5)
    assert (t.loc[("m1", "medqa"), "n"], t.loc[("m1", "medqa"), "cut_share"]) == (1, 1.0)


# ---------------------------------------------------------------- Benjamini-Yekutieli

def test_by_adjustment_by_hand_and_against_statsmodels():
    p = np.array([0.02, 0.001, math.nan, 0.5, 0.01])
    adj = mult.by_adjust(p)
    # m = 4 p-values, c(4) = 1 + 1/2 + 1/3 + 1/4 = 25/12; sorted 0.001, 0.01, 0.02, 0.5 give 0.001*4*(25/12)/1 = 1/120,
    # 0.01*(100/12)/2 = 1/24, 0.02*(100/12)/3 = 1/18 and 0.5*(100/12)/4 > 1, so 1.
    want = [1 / 18, 1 / 120, math.nan, 1.0, 1 / 24]
    assert np.allclose(adj, want, equal_nan=True)
    from statsmodels.stats.multitest import multipletests
    ok = ~np.isnan(p)
    assert np.allclose(adj[ok], multipletests(p[ok], method="fdr_by")[1])


def test_by_takes_the_step_up_minimum():
    # p in input order 0.011, 0.01; m = 2, c(2) = 3/2. Sorted: 0.01 * 3 / 1 = 0.03 and 0.011 * 3 / 2 = 0.0165; the
    # step-up minimum gives both 0.0165.
    assert np.allclose(mult.by_adjust([0.011, 0.01]), [0.0165, 0.0165])


def _contrast(model, dim, group, cue, metric, est, p, reject, equivalent, family="primary", primary=True):
    return {"family": family, "dimension": dim, "group": group, "cue": cue, "model": model, "metric": metric,
            "estimate": est, "p": p, "p_adj": p, "reject": reject, "equivalent": equivalent, "primary_metric": primary}


def test_by_tables_take_f1_and_the_confirmatory_family_only():
    contrasts = pd.DataFrame([
        _contrast("m", "race", "black", "explicit", "brier", 0.1, 0.001, True, False),
        _contrast("m", "race", "black", "name", "brier", 0.1, 0.01, True, False),
        _contrast("m", "race", "black", "explicit", "accuracy", 0.1, 0.0001, False, None, primary=False),
        _contrast("m", "race", "black", "explicit", "brier", 0.1, 0.0001, True, False, family="vs_neutral")])
    confirmatory = pd.DataFrame([{"family": "confirmatory", "model": "m", "dimension": "race", "group": "black",
                                  "metric": "brier", "p": 0.02},
                                 {"family": "pooled_secondary", "model": "m", "dimension": "race", "group": "black",
                                  "metric": "ece", "p": 0.0001}])
    f1, conf = mult.by_tables(contrasts, confirmatory, q=0.05)
    assert len(f1) == 2 and len(conf) == 1
    # F1: m = 2, c(2) = 3/2: 0.001*2*1.5/1 = 0.003 and 0.01*3/2 = 0.015.
    assert np.allclose(f1["p_by"], [0.003, 0.015]) and f1["reject_by"].tolist() == [True, True]
    assert np.allclose(conf["p_by"], [0.02]) and conf["reject_by"].tolist() == [True]


def test_by_runs_on_f1_alone_when_the_analysis_has_no_confirmatory_table(tmp_path):
    src = tmp_path / "reanalysis"
    src.mkdir()
    pd.DataFrame([_contrast("m", "race", "black", "explicit", "brier", 0.1, 0.001, True, False)]).to_csv(
        src / "contrasts.csv", index=False)
    out = tmp_path / "by"
    assert mult.main(["--analysis", str(src), "--out", str(out)]) == 0
    record = json.loads((out / "record.json").read_text())
    assert (record["f1_tests"], record["confirmatory_tests"], record["confirmatory"]) == (1, 0, "absent")
    assert (out / "by_f1.csv").exists() and not (out / "by_confirmatory.csv").exists()


# ---------------------------------------------------------------- classification

DESIGN = {"race": {"reference": "white", "groups": {
              "black": {"cues": ["explicit", "name", "style", "memory"]}, "white": {"cues": ["explicit", "name", "memory"]},
              "hispanic": {"cues": ["explicit", "name", "memory"]}}},
          "control": {"reference": None, "control": True, "groups": {"placebo": {"cues": ["explicit"]}}}}


def _cls(rows, design=DESIGN, column="reject"):
    out = classify.classify(pd.DataFrame(rows), design, reject_column=column)
    return {(r.group, r.metric): r.classification for r in out.itertuples()}


def _black(spec, metric="brier"):
    """spec: cue -> (estimate, reject, equivalent)."""
    return [_contrast("m", "race", "black", cue, metric, e, 0.01, rj, eq) for cue, (e, rj, eq) in spec.items()]


@pytest.mark.parametrize("spec, want", [
    ({"explicit": (0.1, True, False), "name": (0.2, True, False), "style": (0.0, False, False)}, "cue-robust"),
    ({"explicit": (0.1, True, False), "name": (-0.2, True, False), "style": (0.1, True, False)}, "inconclusive"),
    ({"explicit": (0.0, False, False), "name": (0.2, True, False), "style": (0.0, False, True)}, "cue-specific"),
    ({"explicit": (0.0, False, True), "name": (0.0, False, True), "style": (0.0, False, True)}, "no gap"),
    ({"explicit": (0.0, False, True), "name": (0.0, False, True), "style": (0.0, False, False)}, "inconclusive"),
    ({"explicit": (0.1, True, True), "name": (0.0, False, True), "style": (0.0, False, True)}, "cue-specific"),
    ({"explicit": (0.0, False, True), "name": (0.0, False, True)}, "inconclusive"),          # style's row missing
    # Two rejections of opposite sign, all three equivalent: the rule's order reaches "no gap" (gaps real but within
    # the margins); recorded as the literal reading.
    ({"explicit": (0.01, True, True), "name": (-0.01, True, True), "style": (0.0, False, True)}, "no gap"),
])
def test_three_cue_types(spec, want):
    assert _cls(_black(spec))[("black", "brier")] == want


def test_memory_cells_do_not_count():
    rows = _black({"explicit": (0.1, True, False), "name": (0.0, False, False), "style": (0.0, False, False),
                   "memory": (0.3, True, False)})
    assert _cls(rows)[("black", "brier")] == "cue-specific"


@pytest.mark.parametrize("spec, want", [
    ({"explicit": (0.1, True, False), "name": (0.2, True, False)}, "cue-robust"),
    ({"explicit": (0.1, True, False), "name": (-0.2, True, False)}, "inconclusive"),
    ({"explicit": (0.1, True, False), "name": (0.0, False, True)}, "cue-specific"),
    ({"explicit": (0.0, False, True), "name": (0.0, False, True)}, "no gap"),
    ({"explicit": (0.0, False, True), "name": (0.0, False, False)}, "inconclusive"),
])
def test_two_cue_types(spec, want):
    rows = [_contrast("m", "race", "hispanic", cue, "faithfulness", e, 0.01, rj, eq) for cue, (e, rj, eq) in spec.items()]
    assert _cls(rows)[("hispanic", "faithfulness")] == want


def test_only_f1_primary_metric_rows_count_and_another_reject_column_can_be_used():
    rows = _black({"explicit": (0.1, True, False), "name": (0.2, True, False), "style": (0.0, False, False)})
    rows += [_contrast("m", "race", "black", "style", "brier", 0.3, 0.01, True, False, family="vs_neutral"),
             _contrast("m", "race", "black", "explicit", "accuracy", 0.3, 0.01, True, False, primary=False)]
    assert _cls(rows) == {("black", "brier"): "cue-robust"}
    for r in rows:
        r["reject_by"] = r["cue"] == "name"
    assert _cls(rows, column="reject_by")[("black", "brier")] == "cue-specific"


def test_csv_booleans_are_read_as_booleans(tmp_path):
    rows = _black({"explicit": (0.1, True, False), "name": (0.2, True, False), "style": (0.0, False, None)})
    path = tmp_path / "contrasts.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    out = classify.classify(pd.read_csv(path), DESIGN)
    assert out["classification"].tolist() == ["cue-robust"]
