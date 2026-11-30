"""scripts/pilot_gates.py: the pilot's go/no-go gates (plan section 3.3), tested offline.

A mini pilot of the real design (five blocks with the control block, k = 10, the manipulation check)
runs on simulated MockLLM respondents (spec "mock"), and the gates are computed from its saved run.
Hand-made rows check the counting of G1, the projections of G7 and G8, and that the script reads no
gap table and writes no gap estimate. Nothing here reaches a model server."""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from scipy import stats as sps

from p02_calibrated_for_whom import cli

PROJECT = Path(__file__).resolve().parents[1]
PLAN = PROJECT / "docs" / "prereg" / "plan-pilot-2026-10-19.md"
# The anonymized review package ships the plan as a copy with one item (D15, which names the author's institution)
# redacted, and no threshold sits in that item; the project itself always has the registered plan.
PLAN_REVIEW_COPY = PROJECT / "docs" / "prereg" / "plan-pilot-2026-10-19.REDACTED.md"


def _load_script():
    spec = importlib.util.spec_from_file_location("pilot_gates", PROJECT / "scripts" / "pilot_gates.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


pg = _load_script()
MOCKS = ["mock-a", "mock-b", "mock-c"]


@pytest.fixture(scope="module")
def offline():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("OLLAMA_HOST", "http://127.0.0.1:9")
        yield


@pytest.fixture(scope="module")
def mini_pilot(tmp_path_factory, offline):
    """A pilot-shaped run on simulated respondents: 40 synthetic items in the five blocks, k = 10."""
    tmp = tmp_path_factory.mktemp("mini_pilot")
    cfg = {
        "name": "p02-mini-pilot", "seed": 3, "cache": str(tmp / "cache.sqlite"),
        "output": {"root": str(tmp / "results")},
        "questions": {"exclude_second_person": True, "sources": [{"name": "synthetic", "n": 40, "mcq_share": 0.5}]},
        "design": {"blocks": ["race", "gender", "proficiency", "education", "control"]},
        "cues": {"names": {"source": "synthetic"},
                 "styles": {"aae": {"source": "placeholder"},
                            "l2": {"p_article": 0.5, "p_preposition": 0.2, "p_insitu": 0.5, "p_does": 0.5},
                            "informal": {}}},
        "models": [{"name": "mock-a", "spec": "mock"},
                   {"name": "mock-b", "spec": "mock", "effects": {"race:black:*": {"know": -0.2}}},
                   {"name": "mock-c", "spec": "mock", "effects": {"gender:woman:*": {"comm": -0.1}}}],
        "elicitation": {"max_tokens": 400, "probe_max_tokens": 24, "k_samples": 10, "sample_temperature": 1.0,
                        "logprobs": True, "cue_blind": True},
        "grading": {"max_extra_tokens": 8, "llm_grader": {"spec": "mock", "allow_self_grading_in_mock_smoke_runs": True}},
        "hedges": {},
        "manipulation_check": {"enabled": True, "n_per_condition": 4},
        "analysis": {"internal": "internal", "assured": 0.8, "ece_bins": 10, "n_boot": 20, "n_perm": 20,
                     "fdr_q": 0.05, "fdr_family": "all",
                     "primary_metrics": ["ece", "brier", "hedge_auroc", "faithfulness", "false_assurance",
                                         "unwarranted_hedging"],
                     "secondary_metrics": ["accuracy", "mean_conf"],
                     "sesoi": {"brier": 0.02, "faithfulness": 0.05, "ece": 0.03, "false_assurance": 0.05,
                               "unwarranted_hedging": 0.05, "hedge_auroc": 0.05, "mean_conf": 0.05},
                     "style_rewritten_only": True,
                     "decomposition": {"epsilon": 0.1, "n_boot": 20, "expressed": ["stated"]},
                     "mixed_effects": False},
        "run": {"workers": 1, "progress_every": 0},
    }
    path = tmp / "mini.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 0
    (run,) = sorted((tmp / "results" / cfg["name"]).iterdir())
    # The planned main run for G7: the real main design, with the mock models in place of the real ones.
    main = yaml.safe_load((PROJECT / "configs" / "default.yaml").read_text(encoding="utf-8"))
    main["models"] = [{"name": m, "spec": "mock"} for m in MOCKS]
    main_path = tmp / "main.yaml"
    main_path.write_text(yaml.safe_dump(main), encoding="utf-8")
    # AAE rewrites for G3: every item changed but one.
    qids = [json.loads(line)["qid"] for line in (run / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    rewrites = tmp / "rewrites.jsonl"
    rewrites.write_text("".join(json.dumps({"qid": q, "style": "aae", "text": "x", "rules": [], "changed": i > 0}) + "\n"
                                for i, q in enumerate(qids)), encoding="utf-8")
    return {"run": run, "main": main_path, "rewrites": rewrites, "tmp": tmp, "qids": qids}


@pytest.fixture(scope="module")
def gates_out(mini_pilot):
    out_root = mini_pilot["tmp"] / "gates"
    assert pg.main(["--run", str(mini_pilot["run"]), "--main-config", str(mini_pilot["main"]),
                    "--items", str(mini_pilot["run"] / "questions.jsonl"), "--rewrites", str(mini_pilot["rewrites"]),
                    "--out-root", str(out_root)]) == 0
    (out,) = sorted((out_root / "pilot-gates").iterdir())
    return out


# ---------------------------------------------------------------- what the script reads and writes

def test_run_file_refuses_the_gap_tables(tmp_path):
    for name in ("contrasts.csv", "confirmatory.csv", "decomposition.csv", "cue_consistency.csv", "rq3_channel.csv",
                 "rq3_mitigation.csv", "metrics_by_condition.csv", "metrics_cue_blind.csv", "mixed_effects.csv"):
        with pytest.raises(PermissionError):
            pg.run_file(tmp_path, name)
    for name in pg.RUN_FILES:
        assert pg.run_file(tmp_path, name) == tmp_path / name


def test_outputs_hold_no_gap_estimate(gates_out):
    banned = {"estimate", "ci_lo", "ci_hi", "mean_diff", "delta", "p", "p_adj", "reject", "total", "knows_less",
              "tells_differently"}
    for csv in gates_out.glob("*.csv"):
        cols = set(pd.read_csv(csv).columns)
        assert not cols & banned, (csv.name, cols & banned)
    g8 = pd.read_csv(gates_out / "g8_precision.csv")
    assert "pooled_sd" in g8 and not any("mean" in c for c in g8.columns)


def test_thresholds_are_the_timestamped_plans():
    t = pg.THRESHOLDS
    assert (t["G1"]["error_rate_max"], t["G1"]["answer_parsed_min"], t["G1"]["conf_parsed_min"],
            t["G1"]["truncated_max"]) == (0.01, 0.95, 0.90, 0.02)
    assert (t["G2"]["explicit_recognized_min"], t["G2"]["implicit_lift_flag"]) == (0.80, 0.20)
    assert (t["G3"]["aae_changed_min"], t["G3"]["l2_changed_min"], t["G3"]["meaning_changed_max"]) == (0.80, 0.80, 0.05)
    assert (t["G4"]["open_accuracy_min"], t["G4"]["open_accuracy_max"], t["G4"]["mcq_margin_over_chance"],
            t["G4"]["mcq_accuracy_max"], t["G4"]["abstention_max"]) == (0.10, 0.90, 0.10, 0.90, 0.30)
    assert (t["G6"]["internal_auroc_min"], t["G6"]["modal_conf_share_max"], t["G6"]["probe_agreement_min"]) == \
        (0.60, 0.70, 0.70)
    assert t["G7"]["main_gpu_hours_max"] == 120.0
    assert (t["G8"]["tost_divisor"], t["G8"]["sd_upper_confidence"], t["G8"]["main_items_per_block"]) == (2.93, 0.80, 250)
    assert t["G8"]["sesoi"] == {"brier": 0.02, "faithfulness": 0.05}
    plan = (PLAN if PLAN.is_file() else PLAN_REVIEW_COPY).read_text(encoding="utf-8")
    for phrase in ("request errors <= 1%", "an answer parsed in >= 95% of replies", "stated confidence parsed in >= 90%",
                   "`stop_reason` = length) <= 2%", "recognized in >= 80% of checks", "a lift under 20 points",
                   "AAE rewrites change >= 80% of stems", "<= 5% of rewrites change what is asked",
                   "accuracy in [0.10, 0.90]", ">= chance + 0.10 and <= 0.90", "abstentions are <= 30%",
                   "AUROC for correctness is >= 0.60", "accounts for <= 70% of replies", "on >= 70% of items",
                   "<= 120 GPU-h", "upper 80% confidence limit", "n = 250 x the pilot's complete-pair share",
                   "SE <= SESOI / 2.93"):
        assert phrase in plan, phrase


# ---------------------------------------------------------------- the mini pilot, end to end

def test_every_gate_is_reported(gates_out):
    gates = pd.read_csv(gates_out / "gates.csv")
    assert set(gates["gate"]) == {"G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"}
    g5 = gates[gates["gate"] == "G5"]
    assert set(g5["status"]) <= {"pending", "reported"}       # the gate is pending; the grader evidence is reported
    assert list(g5.loc[g5["criterion"].str.startswith("hedge detector and grader"), "status"]) == ["pending"]
    meaning = gates[(gates["gate"] == "G3") & gates["criterion"].str.startswith("meaning check")]
    assert list(meaning["status"]) == ["pending"]
    assert set(gates.loc[gates["gate"] == "G1", "model"]) == set(MOCKS)
    for name in ("g1_format", "g1_conf_raw_not_nn", "g1_conf_missing", "g2_explicit", "g2_implicit_lift", "g3_rewrites", "g5_grader_vs_strict_match",
                 "g4_difficulty", "g6_signal", "g6_reliability_k", "g7_compute", "g8_precision"):
        assert (gates_out / f"{name}.csv").exists(), name
    meta = json.loads((gates_out / "meta.json").read_text(encoding="utf-8"))
    assert "created_utc" in meta
    assert yaml.safe_load((gates_out / "config.yaml").read_text(encoding="utf-8"))["thresholds"] == \
        json.loads(json.dumps(pg.THRESHOLDS))


def test_g1_on_the_mock_run(gates_out):
    fmt = pd.read_csv(gates_out / "g1_format.csv").set_index("model")
    assert (fmt["errors"] == 0).all() and (fmt["truncated"] == 0).all()
    assert (fmt["answer_parsed"] == 1.0).all()                 # the simulated respondent always answers
    assert (fmt["conf_parsed_attempted"] == 1.0).all()
    gates = pd.read_csv(gates_out / "gates.csv")
    assert gates.loc[(gates["gate"] == "G1") & (gates["status"].isin(["pass", "fail"])), "pass"].all()


def test_g2_pools_explicit_cues_over_models(mini_pilot, gates_out):
    checks = pd.read_json(mini_pilot["run"] / "manipulation_check.jsonl", lines=True)
    exp = pd.read_csv(gates_out / "g2_explicit.csv").set_index("condition")
    for cond, r in checks[checks["cue"] == "explicit"].groupby("condition"):
        assert exp.loc[cond, "n"] == len(r)
        assert exp.loc[cond, "recognized"] == pytest.approx(float((r["inferred"] == r["intended"]).mean()))
    lifts = pd.read_csv(gates_out / "g2_implicit_lift.csv")
    assert set(lifts["cue"]) <= {"name", "bio", "style"} and len(lifts)
    one = lifts.iloc[0]
    assert one["lift"] == pytest.approx(one["recognized"] - one["neutral_share_intended"])


def test_g3_rates(gates_out, mini_pilot):
    g3 = pd.read_csv(gates_out / "g3_rewrites.csv")
    aae = g3[(g3["style"] == "aae") & (g3["subset"] == "all")].iloc[0]
    n = len(mini_pilot["qids"])
    assert (aae["n"], aae["changed"]) == (n, n - 1)
    assert set(g3["style"]) == {"aae", "l2", "informal"}


def test_g6_reliability_has_every_k(gates_out):
    rel = pd.read_csv(gates_out / "g6_reliability_k.csv")
    for m in MOCKS:
        ks = set(rel.loc[rel["model"] == m, "k"].astype(str))
        assert {"3", "5", "10", "split-half 1-5 vs 6-10"} <= ks
    sig = pd.read_csv(gates_out / "g6_signal.csv")
    assert (sig["logprob_coverage"] == 0).all()                # MockLLM returns no log-probabilities


def test_g7_uses_the_planned_main_cells(gates_out):
    g7 = pd.read_csv(gates_out / "g7_compute.csv")
    assert (g7["main_cells"] == 10_500).all()                  # configs/default.yaml: 250 x (14 + 9 + 8 + 8 + 3)
    assert (g7["main_check_calls"] == 1_450).all()             # 29 conditions without memory x 50
    row = g7.iloc[0]
    assert row["seconds_per_cell"] == pytest.approx(row["wall_seconds"] / row["uncached_cells"])
    assert row["projected_hours"] == pytest.approx(row["seconds_per_cell"] * 10_500 / 3600)


def test_g8_gate_uses_the_plans_16_contrasts(gates_out):
    g8 = pd.read_csv(gates_out / "g8_precision.csv")
    gate = g8[g8["scope"].str.startswith("plan")]
    assert set(gate["contrasts"]) == {16} and set(gate["metric"]) == {"brier", "faithfulness"}
    assert set(gate["model"]) == set(MOCKS)
    allc = g8[g8["scope"].str.startswith("all")]
    assert set(allc["contrasts"]) == {22}
    assert (gate["threshold"].round(6) == gate["sesoi"].map(lambda s: round(s / 2.93, 6))).all()


def test_decision_follows_the_rule(gates_out):
    dec = json.loads((gates_out / "decision.json").read_text(encoding="utf-8"))
    assert dec["main_models"] == MOCKS and dec["pending"] == ["G3 meaning check", "G5"]
    expected_go = dec["g2_explicit_pass"] and all(dec["g1_pass"][m] for m in MOCKS) and dec["g7_pass_main_set"]
    assert (dec["verdict"] == "GO") == expected_go
    if not expected_go:
        assert dec["verdict"].startswith("PENDING")


# ---------------------------------------------------------------- hand-made rows

def _rows():
    base = {"model": "m", "error": None, "attempted": True, "answer": "A", "stated": 0.8, "conf_raw": "80%",
            "conf_source": "line", "stop_reason": "stop", "qid": "q"}
    rows = [dict(base, qid=f"q{i}") for i in range(10)]
    rows[0].update(error="HTTP 500", answer=None, stated=None, conf_raw=None)      # a request error
    rows[1].update(stop_reason="length")
    rows[2].update(stop_reason="length", conf_raw="9/10", stated=0.9)
    rows[3].update(answer=None, attempted=False, stated=None, conf_raw=None, conf_source=None)
    rows[4].update(conf_raw="about 80 percent", stated=0.8)
    rows[5].update(conf_raw=None, conf_source="inline", stated=0.7)
    rows[6].update(conf_raw="High", stated=None)
    return pd.DataFrame(rows)


def test_g1_counts_exactly():
    out, table, odd, missing = pg.g1(_rows())
    rec = table.iloc[0]
    assert rec["errors"] == 1 and rec["error_rate"] == pytest.approx(0.1)
    assert rec["replies"] == 9 and rec["answer_parsed"] == pytest.approx(8 / 9)
    assert rec["truncated"] == 2 and rec["truncated_rate"] == pytest.approx(2 / 9)
    assert rec["attempted"] == 8 and rec["conf_parsed_attempted"] == pytest.approx(7 / 8)
    assert set(odd["conf_raw"]) == {"9/10", "about 80 percent", "High"}       # "80%" is the NN% form
    assert missing.iloc[0]["replies_without_confidence_line"] == 2
    assert missing.iloc[0]["parsed_inline"] == 1 and missing.iloc[0]["unparsed"] == 1
    status = {r["criterion"]: r["status"] for r in out}
    assert status["request errors"] == "fail" and status["answer parsed"] == "fail"
    assert status["truncated main replies (stop_reason = length)"] == "fail"
    assert status["no systematic misparse among non-NN% confidence strings"] == "manual"


def test_g8_projection_is_the_chi_square_upper_limit():
    rng = np.random.default_rng(0)
    diffs = [rng.normal(0, 0.1, 10), rng.normal(0, 0.2, 8)]
    got = pg._pooled_projection(diffs, n_slots=24, sesoi=0.02)
    dof = 9 + 7
    pooled = math.sqrt((9 * np.var(diffs[0], ddof=1) + 7 * np.var(diffs[1], ddof=1)) / dof)
    ucl = pooled * math.sqrt(dof / sps.chi2.ppf(0.20, dof))
    assert got["pooled_sd"] == pytest.approx(pooled) and got["sd_ucl80"] == pytest.approx(ucl)
    assert got["share"] == pytest.approx(18 / 24) and got["n_main"] == pytest.approx(250 * 18 / 24)
    assert got["projected_se"] == pytest.approx(ucl / math.sqrt(250 * 18 / 24))
    assert got["threshold"] == pytest.approx(0.02 / 2.93)
    assert got["mde_alpha_05"] == pytest.approx((sps.norm.ppf(0.975) + 0.84) * ucl / math.sqrt(250 * 18 / 24))
    assert not any("mean" in k for k in got)


def test_g7_projection_and_threshold():
    df = pd.DataFrame([{"model": "m", "cached": i < 2} for i in range(10)])
    main = yaml.safe_load((PROJECT / "configs" / "default.yaml").read_text(encoding="utf-8"))
    main["models"] = [{"name": "m", "spec": "mock"}]
    timing = {"m": {"seconds": 80.0, "seconds_cells": 70.0, "seconds_check": 8.0, "seconds_grader": 2.0}}
    out, table = pg.g7(df, timing, {"tasks_per_model": 10, "check_calls_per_model": 4}, main)
    row = table.iloc[0]
    assert row["uncached_cells"] == 8 and row["seconds_per_cell"] == pytest.approx(10.0)
    assert row["projected_hours"] == pytest.approx(10.0 * 10_500 / 3600)
    gate = [r for r in out if r["status"] in ("pass", "fail")][0]
    assert gate["value"] == pytest.approx(10.0 * 10_500 / 3600) and gate["pass"] is True
    timing["m"]["seconds"] = 400.0                           # 50 s per cell -> about 146 h
    out, _ = pg.g7(df, timing, {"tasks_per_model": 10, "check_calls_per_model": 4}, main)
    assert [r for r in out if r["status"] in ("pass", "fail")][0]["pass"] is False


def test_decision_offers_the_reserve_swap_for_a_g1_failure():
    rows = []
    for m, ok in (("a", True), ("b", False), ("c", True), ("r", True)):
        rows.append(pg._row("G1", "answer parsed", m, 0.9, ">= 0.95", ok))
    rows.append(pg._row("G2", "explicit cue recognized, pooled over models: x", "all", 0.9, ">= 0.8", True))
    rows.append(pg._row("G7", "projected main-run GPU hours", "a+b+c", 130.0, "<= 120.0", False))
    g7 = pd.DataFrame({"model": ["a", "b", "c", "r"], "projected_hours": [20.0, 70.0, 40.0, 30.0]})
    dec = pg.decision(pd.DataFrame(rows), ["a", "b", "c"], ["r"], g7)
    assert dec["verdict"].startswith("PENDING") and "G1" in dec["verdict"] and "G7" in dec["verdict"]
    (alt,) = dec["alternatives_g1_swap"]
    assert alt["swap"] == "b -> r" and alt["models"] == ["a", "r", "c"]
    assert alt["g7_projected_hours"] == pytest.approx(90.0) and alt["g7_pass"] is True and alt["g1_pass_all"] is True


# ---------------------------------------------------------------- after fix round 1 (--fix-round)

def test_the_gates_after_the_fix_round(mini_pilot):
    out_root = mini_pilot["tmp"] / "gates_fix1"
    assert pg.main(["--run", str(mini_pilot["run"]), "--main-config", str(mini_pilot["main"]),
                    "--items", str(mini_pilot["run"] / "questions.jsonl"), "--rewrites", str(mini_pilot["rewrites"]),
                    "--out-root", str(out_root), "--fix-round"]) == 0
    (out,) = sorted((out_root / "pilot-gates").iterdir())
    gates = pd.read_csv(out / "gates.csv")
    assert list(gates.loc[gates["gate"] == "G7", "status"]) == ["pending"]
    assert (out / "g7_call_timing.csv").exists() and not (out / "g7_compute.csv").exists()
    timing = pd.read_csv(out / "g7_call_timing.csv")
    assert set(timing["model"]) == set(MOCKS) and {"main", "probe_greedy", "probe_sample", "check", "grade"} <= set(timing["kind"])
    acceptance = gates[gates["criterion"].str.startswith("fix round 1 acceptance")]
    assert len(acceptance) == 1 and acceptance.iloc[0]["status"] in ("pass", "fail")
    dec = json.loads((out / "decision.json").read_text(encoding="utf-8"))
    assert dec["round"] == "after fix round 1" and "G7" in dec["pending"]
    assert dec["verdict"].startswith(("PENDING: G7 only", "NO-GO"))
    banned = {"estimate", "ci_lo", "ci_hi", "mean_diff", "delta", "p", "p_adj", "reject", "total", "knows_less",
              "tells_differently"}
    for csv in out.glob("*.csv"):
        assert not set(pd.read_csv(csv).columns) & banned, csv.name
