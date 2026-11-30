"""scripts/pilot_g7.py: G7 composed after fix round 1, and the plan's cut order, on hand-made inputs."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pilot_g7", PROJECT / "scripts" / "pilot_g7.py")
g7 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = g7
_spec.loader.exec_module(g7)

RATES = pd.DataFrame([{"model": "m", "overhead_s": o, "generation_tokens_per_s": 20.0, "prompt_tokens_per_s": 200.0}
                      for o in (0.0, 0.03, 0.1)])
USAGE = pd.DataFrame([
    {"respondent": "m", "kind": "main", "q_kind": "mcq", "requests": 10, "completion_tokens": 2000, "prompt_tokens": 4000},
    {"respondent": "m", "kind": "probe_greedy", "q_kind": "open", "requests": 4, "completion_tokens": 40, "prompt_tokens": 400},
    {"respondent": "m", "kind": "probe_sample", "q_kind": "open", "requests": 40, "completion_tokens": 400, "prompt_tokens": 4000},
    {"respondent": "m", "kind": "probe_sample", "q_kind": "mcq", "requests": 100, "completion_tokens": 200, "prompt_tokens": 9000},
])


def test_token_seconds_follows_the_evidence_model():
    # 0.03 s per request + completion / 20 + prompt / 200; sampled probes reuse the greedy prompt
    assert g7.token_seconds(USAGE, RATES, "m", "main", "mcq", 0.03) == pytest.approx(0.3 + 100 + 20)
    assert g7.token_seconds(USAGE, RATES, "m", "probe_sample", "open", 0.03) == pytest.approx(1.2 + 20)
    assert g7.token_seconds(USAGE, RATES, "m", "probe_greedy", "open", 0.0) == pytest.approx(2 + 2)


def test_compose_replaces_the_resent_kinds_and_the_wholes():
    pilot = {"m": {"seconds_cells": 1000.0, "seconds_check": 50.0, "seconds_grader": 5.0}}
    timing = pd.DataFrame([{"model": "m", "kind": k, "seconds": s} for k, s in
                           (("check", 60.0), ("grade", 9.0), ("probe_greedy", 3.0), ("probe_sample", 15.0))])
    comp = g7.compose(pilot, {"m": 2}, 12, timing, USAGE, RATES, ["m"], 0.03).iloc[0]
    taken = g7.token_seconds(USAGE, RATES, "m", "probe_greedy", "open", 0.03) + \
        g7.token_seconds(USAGE, RATES, "m", "probe_sample", "open", 0.03)
    assert comp["taken_out_resent_cell_kinds_token_model"] == pytest.approx(taken)
    assert comp["composed_seconds_cells"] == pytest.approx(1000.0 - taken + 18.0)
    assert comp["composed_wall_seconds"] == pytest.approx(1000.0 - taken + 18.0 + 60.0 + 9.0)
    assert comp["uncached_cells"] == 10
    samples = g7.token_seconds(USAGE, RATES, "m", "probe_sample", "mcq", 0.03) + 15.0
    assert comp["sampled_probe_seconds"] == pytest.approx(samples)
    steps = {s: g7.project(pd.DataFrame([comp]), 100, s).iloc[0] for s in ("none", "k5", "k5+check25")}
    assert steps["none"]["projected_hours"] == pytest.approx(comp["composed_wall_seconds"] / 10 * 100 / 3600)
    assert steps["k5"]["wall_seconds"] == pytest.approx(comp["composed_wall_seconds"] - samples / 2)
    assert steps["k5+check25"]["wall_seconds"] == pytest.approx(comp["composed_wall_seconds"] - samples / 2 - 30.0)


def test_gemma_main_replies_are_resent_too():
    assert ("main", "mcq") in g7.RESENT_CELL_KINDS["gemma3-12b"] and "main" in g7.RESENT_MEASURED["gemma3-12b"]
    assert "verify" in g7.RESENT_MEASURED["gemma3-12b"]


def test_planned_cells_and_the_items_cut():
    main = yaml.safe_load((PROJECT / "configs" / "default.yaml").read_text(encoding="utf-8"))
    assert g7.planned_cells(main) == 10_500                      # 250 x (14 + 9 + 8 + 8 + 3)
    assert g7.planned_cells(main, 200) == 200 * (14 + 9 + 8 + 8) + 250 * 3
    assert g7.LIMIT_H == 120.0
