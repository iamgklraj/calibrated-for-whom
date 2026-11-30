"""scripts/posthoc_tost90.py: 90% (TOST) intervals for the pooled confirmatory gaps (post hoc, exploratory)."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from researchkit import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posthoc_support as sup  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, sup.PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pt = _load("posthoc_tost90")
pc = sys.modules["posthoc_common"]


def test_interval_is_the_t_interval_whose_inclusion_in_the_margins_is_the_package_tost():
    rng = np.random.default_rng(5)
    a, b = rng.normal(0.30, 0.2, 200), rng.normal(0.28, 0.2, 200)
    r = pt.tost_interval(a, b, 0.05)
    d = a - b
    se = d.std(ddof=1) / np.sqrt(len(d))
    from scipy import stats as st
    t = st.t.ppf(0.95, len(d) - 1)
    assert r["lo90"] == pytest.approx(d.mean() - t * se) and r["hi90"] == pytest.approx(d.mean() + t * se)
    assert r["tost_p"] == stats.tost_paired(a, b, -0.05, 0.05)
    assert r["equivalent"] == (r["lo90"] > -0.05 and r["hi90"] < 0.05)


def test_smallest_margin_is_where_the_package_tost_crosses_five_percent():
    rng = np.random.default_rng(6)
    a, b = rng.normal(0.30, 0.2, 150), rng.normal(0.27, 0.2, 150)
    r = pt.tost_interval(a, b, 0.05)
    m = r["min_margin"]
    assert m == pytest.approx(max(abs(r["lo90"]), abs(r["hi90"])))
    assert stats.tost_paired(a, b, -m * 1.001, m * 1.001) < 0.05 < stats.tost_paired(a, b, -m * 0.999, m * 0.999)
    assert r["tost_p_at_min_margin"] == pytest.approx(0.05, abs=1e-9)


def test_zero_variance_differences_are_handled():
    r = pt.tost_interval(np.array([0.5, 0.6, 0.7]), np.array([0.5, 0.6, 0.7]), 0.05)
    assert r["lo90"] == r["hi90"] == 0.0 and r["equivalent"] is True and r["min_margin"] == 0.0


def test_main_writes_tables_and_a_labelled_record(tmp_path):
    run = sup.write_fake_run(tmp_path, n_q=40)
    out = tmp_path / "out"
    assert pt.main(["--run", str(run), "--out", str(out)]) == 0
    (d,) = list(out.iterdir())
    assert json.loads((d / "record.json").read_text())["label"] == "post hoc, exploratory"
    assert pd.read_csv(d / "tost90.csv").shape[0] >= 0


@pytest.mark.skipif(not sup.S1.exists(), reason="main run not present")
def test_reproduces_every_saved_confirmatory_row_of_the_main_run():
    s = pc.load_study(sup.S1)
    t = pt.tost90_table(s)
    saved = pd.read_csv(sup.S1 / "reanalysis/confirmatory.csv")
    saved = saved[saved["family"] == "confirmatory"]
    assert len(t) == len(saved) == 36
    m = t.merge(saved, on=["model", "dimension", "group", "metric"], suffixes=("", "_saved"))
    assert len(m) == 36
    assert (m["n_items"] == m["n_items_saved"]).all()
    assert np.allclose(m["tost_p"], m["tost_p_saved"], atol=1e-12)
    assert (m["equivalent"] == m["equivalent_saved"]).all()
    assert np.allclose(m["estimate"], m["estimate_saved"], atol=1e-12)
    assert (m["lo90"] <= m["estimate"]).all() and (m["estimate"] <= m["hi90"]).all()
