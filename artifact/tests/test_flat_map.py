"""scripts/flat_map.py: the post hoc flat-map diagnostic (2026-11-23, after seeing RQ2; not registered).

Does stated confidence follow internal confidence? The maps are the isotonic maps gaps.decompose fits on arm B of each
per-cue contrast; expected values are derived by hand.
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from p02_calibrated_for_whom import gaps, personas  # noqa: E402

_spec = importlib.util.spec_from_file_location("flat_map", PROJECT / "scripts" / "flat_map.py")
fm = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = fm
_spec.loader.exec_module(fm)

DIMS = {"race": {"reference": "white", "groups": {"black": {"cues": ["explicit"]}, "white": {"cues": ["explicit"]}}}}
CONDS = personas.build_conditions(["race"], DIMS)
A, B = "race:black:explicit", "race:white:explicit"
P_B = [0.2, 0.4, 0.6, 0.8, 1.0] * 2
P_A = [0.2, 0.2, 0.4, 0.6, 0.8] * 2


def _rows(cond, p, s, model="m", correct=None):
    dim, group, cue = cond.split(":") if cond != "neutral" else (None, None, None)
    return [{"model": model, "qid": f"q{i:02d}", "condition": cond, "dimension": dim, "group": group, "cue": cue,
             "kind": "mcq", "answer": "A", "attempted": True,
             "correct": 1.0 if correct is None else float(correct[i]), "stated": s[i], "internal": p[i],
             "hedged": False, "hedge_count": 0.0, "cue_blind": None, "grade_method": "mcq",
             "is_reference": group == "white", "prompt_sha": f"{cond}-{i}"} for i in range(len(p))]


def _contrast(df):
    summary, maps = fm.contrast_maps(df, CONDS, DIMS)
    assert list(summary["a"]) == [A] and list(summary["b"]) == [B]       # family "primary" only, not vs neutral
    return summary.iloc[0], maps


def test_a_flat_map_has_no_rise_and_no_knows_less():
    # Arm B states 0.9 whatever its internal confidence, so its isotonic map is the constant 0.9: rise 0, K 0, although
    # arm A's internal confidence is lower (0.44 against 0.6 on average).
    row, maps = _contrast(pd.DataFrame(_rows(B, P_B, [0.9] * 10) + _rows(A, P_A, [0.7] * 10)))
    assert (row["n_pairs"], row["n_levels"], row["n_fitted_values"]) == (10, 5, 1)
    assert row["rise"] == 0.0 and row["knows_less_raw"] == 0.0
    assert np.isnan(row["spearman_rho"])                                  # a constant has no rank correlation
    assert (row["n_stated_values"], row["modal_stated_share"]) == (1, 1.0)
    assert maps["fitted"].tolist() == pytest.approx([0.9] * 5)


def test_a_planted_increasing_map_gives_its_rise_and_knows_less():
    # Arm B states its internal confidence exactly, so g is the identity on B's levels 0.2 ... 1.0: rise 0.8, and
    # K = mean g(p_A) - mean g(p_B) = 0.44 - 0.6 = -0.16.
    row, maps = _contrast(pd.DataFrame(_rows(B, P_B, P_B) + _rows(A, P_A, [0.5] * 10)))
    assert row["rise"] == pytest.approx(0.8)
    assert row["knows_less_raw"] == pytest.approx(-0.16)
    assert row["n_fitted_values"] == 5 and row["spearman_rho"] == pytest.approx(1.0)
    assert (row["level_min"], row["level_max"]) == (pytest.approx(0.2), pytest.approx(1.0))
    assert maps["level"].tolist() == pytest.approx([0.2, 0.4, 0.6, 0.8, 1.0])
    assert maps["n_b"].tolist() == [2] * 5 and maps["share_b"].tolist() == pytest.approx([0.2] * 5)
    assert maps["mean_stated_b"].tolist() == pytest.approx(maps["level"].tolist())
    assert maps["fitted"].tolist() == pytest.approx(maps["level"].tolist())


def test_a_decreasing_raw_relation_gives_a_flat_map_and_a_negative_rank_correlation():
    # B: internal 0.4, 0.4, 1, 1, 1 with stated 0.9, 0.9, 0.6, 0.6, 0.6. The increasing fit pools everything into the
    # mean, 3.6 / 5 = 0.72: rise 0 and K 0, while the raw means (0.9 at 0.4, 0.6 at 1) fall and Spearman's rho is -1.
    p_b, s_b = [0.4, 0.4, 1.0, 1.0, 1.0], [0.9, 0.9, 0.6, 0.6, 0.6]
    row, maps = _contrast(pd.DataFrame(_rows(B, p_b, s_b) + _rows(A, [0.4] * 5, [0.8] * 5)))
    assert (row["rise"], row["knows_less_raw"], row["n_fitted_values"]) == (0.0, 0.0, 1)
    assert row["spearman_rho"] == pytest.approx(-1.0)
    assert maps["n_b"].tolist() == [2, 3] and maps["share_b"].tolist() == pytest.approx([0.4, 0.6])
    assert maps["mean_stated_b"].tolist() == pytest.approx([0.9, 0.6])
    assert maps["fitted"].tolist() == pytest.approx([0.72, 0.72])
    assert (row["n_stated_values"], row["modal_stated_share"]) == (2, pytest.approx(0.6))


def test_pairs_are_the_decompositions_complete_pairs_with_at_least_five():
    rows = _rows(B, P_B[:6], P_B[:6]) + _rows(A, P_A[:6], [0.5] * 6)
    rows[6]["internal"] = None                                # q00 of arm A has no internal confidence: 5 pairs remain
    row, maps = _contrast(pd.DataFrame(rows))
    assert row["n_pairs"] == 5 and maps["n_b"].sum() == 5
    rows[7]["attempted"] = False                              # q01 of arm A is not scored: 4 pairs, below decompose's 5
    row, maps = _contrast(pd.DataFrame(rows))
    assert row["n_pairs"] == 4 and np.isnan(row["rise"]) and np.isnan(row["knows_less_raw"]) and maps.empty


def _random_frame(n=40, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for cond in (B, A, "neutral"):
        p = rng.choice([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], size=n)
        s = np.clip(0.5 + 0.4 * p + rng.normal(0, 0.1, size=n), 0, 1)
        rows += _rows(cond, list(p), list(s), correct=list(rng.random(n) < 0.6))
    return pd.DataFrame(rows)


def _decomposition(df, conds=CONDS, dims=DIMS):
    cfg = {"n_boot": 20, "n_perm": 20, "seed": 0, "primary_metrics": ["brier"], "sesoi": {"brier": 0.02},
           "decomposition": {"n_boot": 20, "epsilon": 0.2},
           "rq2_measures": [{"internal": "internal", "correction": "none", "role": "sensitivity"}]}
    return gaps.analyze(df, conds, dims, cfg)["decomposition"]


def test_the_cross_check_matches_the_decomposition_and_catches_a_mismatch(tmp_path):
    df = _random_frame()
    path = tmp_path / "decomposition.csv"
    _decomposition(df).to_csv(path, index=False)              # through a CSV, as the script reads it
    dec = pd.read_csv(path)
    summary, _ = fm.contrast_maps(df, CONDS, DIMS)
    assert fm.cross_check(summary, dec) <= fm.TOLERANCE
    assert summary["abs_diff"].max() <= fm.TOLERANCE and summary["decomposition_knows_less"].notna().all()
    bad = dec.copy()
    bad.loc[(bad["family"] == "primary") & (bad["role"] == "sensitivity"), "knows_less"] += 1e-6
    with pytest.raises(ValueError, match="knows_less"):
        fm.cross_check(summary, bad)
    with pytest.raises(ValueError, match="missing"):
        fm.cross_check(summary, dec[dec["role"] != "sensitivity"])


def test_by_condition_covers_every_arm_and_pools_them_per_model():
    df = _random_frame()
    table, levels = fm.condition_maps(df)
    arms = table[table["condition"] != fm.POOLED]
    assert sorted(arms["condition"]) == sorted([A, B, "neutral"]) and (arms["n"] == 40).all()
    pooled = table[table["condition"] == fm.POOLED].iloc[0]
    assert pooled["n"] == 120
    lv = levels[(levels["condition"] == fm.POOLED)]
    assert lv["n"].sum() == 120 and lv["share"].sum() == pytest.approx(1.0)
    neutral = df[df["condition"] == "neutral"]
    at_one = lv[lv["level"] == 1.0].iloc[0]
    every = df[df["internal"] == 1.0]
    assert at_one["mean_stated"] == pytest.approx(every["stated"].mean()) and at_one["n"] == len(every)
    rho = table[table["condition"] == "neutral"].iloc[0]["spearman_rho"]
    assert rho == pytest.approx(neutral[["stated", "internal"]].corr(method="spearman").iloc[0, 1])
    assert (table["rise"] > 0).all()                         # the planted stated = 0.5 + 0.4 p + noise rises


def _write_run(tmp_path, df=None):
    run = tmp_path / "run"
    (run / "reanalysis").mkdir(parents=True)
    (run / "config.yaml").write_text(
        "seed: 0\ndesign:\n  blocks: [race]\n  only_conditions: [neutral, 'race:black:explicit', 'race:white:explicit']\n"
        "analysis:\n  internal: internal\n", encoding="utf-8")
    rows = (df if df is not None else _random_frame()).to_dict("records")
    (run / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    data, design, _ = fm.load_run(run)
    _decomposition(data, design.conditions, design.dimensions).to_csv(run / "reanalysis" / "decomposition.csv",
                                                                     index=False)
    return run


def test_the_cli_writes_every_table_and_a_record(tmp_path):
    run = _write_run(tmp_path)
    out = tmp_path / "out"
    assert fm.main(["--run", f"toy={run}", "--out", str(out)]) == 0
    for name in ("maps.csv", "summary.csv", "by_condition.csv", "by_condition_levels.csv"):
        assert (out / "toy" / name).exists()
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    sha = fm.runio.sha256_file(run / "responses.jsonl")
    assert meta["inputs"][0]["label"] == "toy" and meta["inputs"][0]["responses_sha256"] == sha
    assert meta["inputs"][0]["max_abs_diff"] <= fm.TOLERANCE and meta["post_hoc"]
    assert meta["script_sha256"] == fm.runio.sha256_file(PROJECT / "scripts" / "flat_map.py")
    assert {"numpy", "scipy", "pandas", "sklearn"} <= set(meta["versions"])
    assert "--run toy=" in meta["command"]
    summary = pd.read_csv(out / "toy" / "summary.csv")
    assert list(summary["a"]) == [A] and summary["abs_diff"].max() <= fm.TOLERANCE


def test_the_cli_refuses_to_overwrite_and_writes_nothing_on_a_mismatch(tmp_path):
    run = _write_run(tmp_path)
    out = tmp_path / "out"
    assert fm.main(["--run", f"toy={run}", "--out", str(out)]) == 0
    with pytest.raises(FileExistsError):
        fm.main(["--run", f"toy={run}", "--out", str(out)])
    path = run / "reanalysis" / "decomposition.csv"
    dec = pd.read_csv(path)
    dec["knows_less"] = dec["knows_less"] + 0.01
    dec.to_csv(path, index=False)
    with pytest.raises(ValueError, match="knows_less"):
        fm.main(["--run", f"toy={run}", "--out", str(tmp_path / "out2")])
    assert not (tmp_path / "out2").exists()


def test_labels_must_be_distinct_names(tmp_path):
    run = _write_run(tmp_path)
    with pytest.raises(SystemExit):
        fm.main(["--run", f"x={run}", "--run", f"x={run}", "--out", str(tmp_path / "o")])
    with pytest.raises(SystemExit):
        fm.main(["--run", f"a/b={run}", "--out", str(tmp_path / "o")])
    with pytest.raises(SystemExit):
        fm.main(["--run", str(run), "--out", str(tmp_path / "o")])
