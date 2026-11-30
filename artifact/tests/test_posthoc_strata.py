"""scripts/posthoc_strata.py: Brier, ECE, faithfulness and the RQ2 split by stratum (post hoc, exploratory)."""

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_support as sup  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, sup.PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ps = _load("posthoc_strata")
pc = sys.modules["posthoc_common"]


def _pair(a_vals, b_vals):
    mk = lambda vals: pd.DataFrame([{"answer": ans, "kind": kind, "probe_agrees": pa} for ans, kind, pa in vals])
    return mk(a_vals), mk(b_vals)


def test_stratum_masks():
    A, B = _pair([("A", "mcq", True), ("A", "mcq", True), ("obama", "open", False), ("x", "open", True)],
                 [("A", "mcq", True), ("B", "mcq", True), ("barack obama", "open", True), ("y", "open", True)])
    assert pc.stratum_mask(A, B, "all").tolist() == [True] * 4
    assert pc.stratum_mask(A, B, "probe_agree").tolist() == [True, True, False, True]
    assert pc.stratum_mask(A, B, "same_answer").tolist() == [True, False, True, False]     # token containment for open items
    assert pc.stratum_mask(A, B, "probe_agree+same_answer").tolist() == [True, False, False, False]
    with pytest.raises(ValueError):
        pc.stratum_mask(A, B, "nonsense")


@pytest.fixture(scope="module")
def fake_study(tmp_path_factory):
    run = sup.write_fake_run(tmp_path_factory.mktemp("fake"), n_q=80)
    return pc.load_study(run)


def test_restricted_gap_equals_the_gap_computed_by_hand_on_the_kept_items(fake_study):
    s = fake_study
    a, b = "race:black:explicit", "race:white:explicit"
    A, B = pc.pair_frames(s, "m1", a, b)
    keep = pc.stratum_mask(A, B, "probe_agree")
    by_hand = float(np.mean((A["stated"][keep] - A["correct"][keep]) ** 2) - np.mean((B["stated"][keep] - B["correct"][keep]) ** 2))
    r = ps.stratum_metric(s, "m1", a, b, "brier", "probe_agree", n_boot=200, seed=0)
    assert r["estimate"] == pytest.approx(by_hand)
    assert r["n_pairs"] == int(keep.sum()) and r["n_pairs_all"] == len(A)
    assert r["ci_lo"] <= r["estimate"] <= r["ci_hi"]


def test_rq2_split_in_a_stratum_uses_only_the_kept_items(fake_study):
    s = fake_study
    a, b = "race:black:explicit", "race:white:explicit"
    full = ps.stratum_rq2(s, "m1", a, b, "all", n_boot=20)
    strat = ps.stratum_rq2(s, "m1", a, b, "probe_agree", n_boot=20)
    assert 0 < strat["n_pairs"] < full["n_pairs"]
    assert strat["total"] == pytest.approx(strat["knows_less"] + strat["tells_differently"])
    A, B = pc.pair_frames(s, "m1", a, b, need_internal=True)
    keep = pc.stratum_mask(A, B, "probe_agree")
    assert strat["total"] == pytest.approx(float(A["stated"][keep].mean() - B["stated"][keep].mean()))


def test_main_writes_tables_and_a_labelled_record(tmp_path):
    run = sup.write_fake_run(tmp_path, n_q=40)
    out = tmp_path / "out"
    assert ps.main(["--run", str(run), "--out", str(out), "--n-boot", "100", "--jobs", "1",
                    "--families", "primary"]) == 0
    (d,) = list(out.iterdir())
    rec = json.loads((d / "record.json").read_text())
    assert rec["label"] == "post hoc, exploratory" and set(rec["strata"]) == set(pc.STRATA)
    m = pd.read_csv(d / "strata_contrasts.csv")
    assert set(m["metric"]) == {"brier", "ece", "faithfulness"} and set(m["stratum"]) == set(pc.STRATA)
    r = pd.read_csv(d / "strata_rq2.csv")
    assert {"total", "knows_less", "tells_differently", "matched_delta", "stratum"} <= set(r.columns)


def test_a_worker_pool_gives_the_same_tables_as_one_process(tmp_path):
    run = sup.write_fake_run(tmp_path, n_q=30)
    outs = []
    for jobs in (1, 2):
        out = tmp_path / f"out{jobs}"
        assert ps.main(["--run", str(run), "--out", str(out), "--n-boot", "50", "--jobs", str(jobs),
                        "--families", "primary"]) == 0
        (d,) = list(out.iterdir())
        outs.append((pd.read_csv(d / "strata_contrasts.csv"), pd.read_csv(d / "strata_rq2.csv")))
    pd.testing.assert_frame_equal(outs[0][0], outs[1][0])
    pd.testing.assert_frame_equal(outs[0][1], outs[1][1])


needs_s1 = pytest.mark.skipif(not sup.S1.exists(), reason="main run not present")


@needs_s1
def test_full_sample_reproduces_saved_contrasts_csv():
    """The unrestricted stratum is the paper's sample: same estimate, CI and pair count as reanalysis/contrasts.csv."""
    s = pc.load_study(sup.S1)
    saved = pd.read_csv(sup.S1 / "reanalysis/contrasts.csv")
    saved = saved[saved["family"] == "primary"]
    model = saved["model"].iloc[0]
    picks = []
    for metric in ("brier", "ece", "faithfulness"):
        picks.append(saved[(saved["model"] == model) & (saved["metric"] == metric) & (saved["cue"] == "explicit")].iloc[0])
    picks.append(saved[(saved["model"] == model) & (saved["metric"] == "brier") & (saved["cue"] == "style")].iloc[0])
    for row in picks:
        r = ps.stratum_metric(s, row["model"], row["a"], row["b"], row["metric"], "all", n_boot=s.n_boot, seed=s.seed)
        assert r["n_pairs"] == row["n_pairs"]
        assert r["estimate"] == pytest.approx(row["estimate"], abs=1e-12)
        assert r["ci_lo"] == pytest.approx(row["ci_lo"], abs=1e-12) and r["ci_hi"] == pytest.approx(row["ci_hi"], abs=1e-12)


@needs_s1
def test_full_sample_reproduces_saved_decomposition_csv():
    s = pc.load_study(sup.S1)
    saved = pd.read_csv(sup.S1 / "reanalysis/decomposition.csv")
    saved = saved[(saved["role"] == "primary") & (saved["family"] == "primary") & (saved["expressed"] == "stated")]
    for _, row in saved.iloc[[0, 7]].iterrows():
        r = ps.stratum_rq2(s, row["model"], row["a"], row["b"], "all", n_boot=5)
        assert r["n_pairs"] == row["n_pairs"]
        for k in ("total", "knows_less", "tells_differently", "matched_delta", "delta_internal"):
            assert r[k] == pytest.approx(row[k], abs=1e-12, nan_ok=True)
        assert r["matched_share"] == pytest.approx(row["matched_share"], abs=1e-12)
