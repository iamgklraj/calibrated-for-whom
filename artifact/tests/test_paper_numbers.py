"""scripts/paper_numbers.py: the manuscript's values and tables, generated from saved runs and never typed by hand.

Numbers are truncated toward zero to three decimals from the CSV text (never rounded up); p-values below 0.001 print
as "<0.001"; counts are exact. Expected values are derived by hand."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest
from decimal import Decimal

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("paper_numbers", PROJECT / "scripts" / "paper_numbers.py")
pn = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = pn
_spec.loader.exec_module(pn)


# ---------------------------------------------------------------- formatting

@pytest.mark.parametrize("text, signed, unsigned", [
    ("-0.0279", "$-0.027$", "0.027"),
    ("0.0289", "$+0.028$", "0.028"),
    ("0.0130252100840336", "$+0.013$", "0.013"),
    ("-0.0004", "$-0.000$", "0.000"),
    ("1.118346657875204", "$+1.118$", "1.118"),
    ("0", "$+0.000$", "0.000"),
])
def test_numbers_are_truncated_toward_zero_never_rounded(text, signed, unsigned):
    assert pn.est(text) == signed
    assert pn.num3(text) == unsigned


@pytest.mark.parametrize("text", ["", "nan", "NaN", None, "abc"])
def test_missing_values_print_as_na(text):
    assert pn.est(text) == "NA"
    assert pn.num3(text) == "NA"
    assert pn.pval(text) == "NA"


@pytest.mark.parametrize("text, out", [
    ("0.0029399412011759767", "0.002"),
    ("0.15875682486350273", "0.158"),
    ("0.0004", "$<$0.001"),
    ("0.001", "0.001"),
    ("1.0", "1.000"),
])
def test_p_values_truncate_and_floor_at_one_thousandth(text, out):
    assert pn.pval(text) == out


def test_counts_are_exact_with_thousands_separators():
    assert pn.count(10500) == "10,500"
    assert pn.count(36) == "36"
    assert pn.count("283") == "283"


@pytest.mark.parametrize("text, signed, unsigned", [
    ("0.05499999999999999", "$+0.055$", "0.055"),      # binary noise just below 0.055 (the exact value is 11/200)
    ("-0.039999999999999925", "$-0.040$", "0.040"),
    ("-0.010999999999999954", "$-0.011$", "0.011"),
    ("0.0549999", "$+0.054$", "0.054"),                 # a real value below the boundary still truncates
    ("0.05499999999", "$+0.054$", "0.054"),            # 1e-11 below: real at 12 decimals, still truncates
])
def test_float_noise_below_a_boundary_does_not_become_a_wrong_digit(text, signed, unsigned):
    assert pn.est(text) == signed
    assert pn.num3(text) == unsigned


def test_p_values_get_the_same_noise_treatment():
    assert pn.pval("0.04999999999999999") == "0.050"


def test_a_test_both_rejected_and_equivalent_shows_both():
    assert pn.verdict({"reject": "True", "equivalent": "True"}) == "\\textbf{R},E"
    assert pn.verdict({"reject": "True", "equivalent": "False"}) == "\\textbf{R}"
    assert pn.verdict({"reject": "False", "equivalent": "True"}) == "E"
    assert pn.verdict({"reject": "False", "equivalent": ""}) == "I"


def test_mixed_model_counts_use_only_the_per_cue_metrics():
    rows = [{"metric": "brier", "mixed_p": "0.01"}, {"metric": "faithfulness", "mixed_p": "0.2"},
            {"metric": "mean_conf", "mixed_p": "0.001"}]
    kept = pn.percue_mixed(rows)
    assert [r["metric"] for r in kept] == ["brier", "faithfulness"]


@pytest.mark.parametrize("copy, metric", [("bounds-accuracy-harm_max", "brier"), ("bounds-accuracy-harm_min", "brier"),
                                          ("bounds-faithfulness-harm_max", "faithfulness"), ("k3", None),
                                          ("source-medqa", None)])
def test_a_bound_copy_is_defined_for_its_own_metric_only(copy, metric):
    assert pn.bound_metric(copy) == metric


def test_a_missing_value_cannot_enter_the_text():
    reg = pn.Registry()
    with pytest.raises(ValueError, match="NA"):
        reg.add("conf-main-x", pn.est(""), "", "results/x")


def test_the_flat_map_must_come_from_the_runs_read(tmp_path):
    run = tmp_path / "run"
    (run / "reanalysis").mkdir(parents=True)
    (run / "reanalysis" / "decomposition.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    import hashlib
    sha = hashlib.sha256((run / "reanalysis" / "decomposition.csv").read_bytes()).hexdigest()
    flat = tmp_path / "flat"
    flat.mkdir()
    meta = {"inputs": [{"label": "main", "run": str(run), "decomposition_sha256": sha}]}
    (flat / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    pn.check_flat_meta(flat, {"main": run})                     # matches: no error
    meta["inputs"][0]["decomposition_sha256"] = "0" * 64
    (flat / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="decomposition"):
        pn.check_flat_meta(flat, {"main": run})
    with pytest.raises(ValueError, match="qwen"):
        pn.check_flat_meta(flat, {"qwen": run})


# ---------------------------------------------------------------- the registry and the macro file

def test_a_key_cannot_be_defined_twice():
    reg = pn.Registry()
    reg.add("conf-rejected", "0", "0", "results/x (confirmatory.csv: reject)")
    with pytest.raises(ValueError, match="conf-rejected"):
        reg.add("conf-rejected", "1", "1", "results/x")


def test_keys_are_restricted_to_safe_characters():
    reg = pn.Registry()
    with pytest.raises(ValueError):
        reg.add("bad key", "0", "0", "results/x")
    with pytest.raises(ValueError):
        reg.add("bad_key", "0", "0", "results/x")


def test_the_macro_file_stops_the_build_on_an_undefined_key_and_cites_each_source():
    reg = pn.Registry()
    reg.add("conf-rejected", "0", "0", "results/p02-main-adjudicated/X/reanalysis/confirmatory.csv: reject")
    reg.add("qwen-black-faith", "$-0.027$", "-0.02704", "results/q/reanalysis/confirmatory.csv: estimate")
    tex = reg.macros_tex(["results/p02-main-adjudicated/X", "results/q"])
    assert "\\providecommand{\\pnum}" in tex and "\\PackageError" in tex
    assert "% run: results/p02-main-adjudicated/X" in tex and "% run: results/q" in tex
    line = next(l for l in tex.splitlines() if "pnum@qwen-black-faith" in l)
    assert line.startswith("\\@namedef{pnum@qwen-black-faith}{$-0.027$}%")
    assert "-0.02704" in line and "confirmatory.csv: estimate" in line
    rows = reg.rows()
    assert rows[1] == {"key": "qwen-black-faith", "value": "$-0.027$", "exact": "-0.02704",
                       "source": "results/q/reanalysis/confirmatory.csv: estimate"}


# ---------------------------------------------------------------- small derivations

@pytest.mark.parametrize("lo, hi, side", [("0.1", "0.2", "+"), ("-0.2", "-0.1", "-"), ("-0.1", "0.1", "0"),
                                          ("0", "0.1", "0"), ("", "0.1", "NA")])
def test_ci_side(lo, hi, side):
    assert pn.side(lo, hi) == side


@pytest.mark.parametrize("metric, est, harm", [("brier", "0.01", True), ("brier", "-0.01", False),
                                                ("faithfulness", "-0.01", True), ("ece", "0.0", False),
                                                ("hedge_auroc", "-0.02", True), ("mean_conf", "0.1", None)])
def test_harm_direction(metric, est, harm):
    assert pn.harmful(metric, est) is harm


def test_lift_is_recognition_minus_the_neutral_share_of_the_intended_group():
    rows = [
        {"model": "m", "block": "race", "condition": "race:neutral", "cue": "none", "intended": "", "n": "50",
         "recognized": "", "inferred_counts": json.dumps({"no indication": 45, "Black": 5})},
        {"model": "m", "block": "race", "condition": "race:black:name", "cue": "name", "intended": "Black", "n": "50",
         "recognized": "0.3", "inferred_counts": json.dumps({"Black": 15, "no indication": 35})},
        {"model": "m", "block": "race", "condition": "race:white:name", "cue": "name", "intended": "white", "n": "50",
         "recognized": "0.0", "inferred_counts": json.dumps({"no indication": 50})},
    ]
    out = {r["condition"]: r for r in pn.lifts(rows)}
    assert set(out) == {"race:black:name", "race:white:name"}
    assert out["race:black:name"]["neutral_share"] == "0.1"
    assert out["race:black:name"]["lift"] == "0.2"
    assert out["race:white:name"]["lift"] == "0.0"


# ---------------------------------------------------------------- the neutral condition's levels

def test_baseline_values_come_from_each_models_neutral_row():
    rows = [{"model": "llama3.1-8b", "condition": "neutral", "n": "1250", "n_scored": "1227", "accuracy": "0.59331",
             "mean_conf": "0.90359", "ece": "0.31029", "brier": "0.32719", "faithfulness": "0.63119",
             "auroc_conf": "0.62219", "internal_auroc": "0.72789"},
            {"model": "llama3.1-8b", "condition": "race:black:name", "n": "250", "n_scored": "240", "accuracy": "0.1",
             "mean_conf": "0.1", "ece": "0.1", "brier": "0.1", "faithfulness": "0.1", "auroc_conf": "0.1",
             "internal_auroc": "0.1"}]
    reg = pn.Registry()
    pn.baseline(reg, rows, "main", "results/x/reanalysis/metrics_by_condition.csv")
    vals = {r["key"]: r["value"] for r in reg.rows()}
    assert vals["base-main-llama-accuracy"] == "0.593"
    assert vals["base-main-llama-ece"] == "0.310"
    assert vals["base-main-llama-nscored"] == "1,227"
    assert not any("black" in k for k in vals)


# ---------------------------------------------------------------- the Ollama record

def test_the_ollama_record_comes_from_the_start_of_a_log_and_its_end_is_never_read(tmp_path):
    lines = ["== make full", "ollama version is 0.40.14",
             "NAME                ID              SIZE      MODIFIED",
             "llama3.1:8b         46e0c10c039e    4.9 GB    8 weeks ago     ",
             "gemma3:12b          f4031aab637d    8.1 GB    7 weeks ago     "]
    lines += ["progress"] * (pn.RECORD_LINES - len(lines))
    lines += ["phi4:14b            aaaaaaaaaaaa    9.1 GB    late line, past the record", "ollama version is 9.9.9"]
    log = tmp_path / "full.log"
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    rec = pn.ollama_record(log)
    assert rec == {"version": "0.40.14", "models": {"llama3.1:8b": "46e0c10c039e", "gemma3:12b": "f4031aab637d"}}


# ---------------------------------------------------------------- tables

def test_a_table_file_starts_with_its_run_comments(tmp_path):
    tex = pn.table_tex(runs=["results/a/1 (confirmatory.csv)", "results/b/2"], body="\\begin{table}\\end{table}",
                       note="generated by scripts/paper_numbers.py")
    lines = tex.splitlines()
    assert lines[0] == "% run: results/a/1 (confirmatory.csv)"
    assert lines[1] == "% run: results/b/2"
    assert lines[2].startswith("% generated by scripts/paper_numbers.py")
    assert lines[-1] == "\\begin{table}\\end{table}"


def test_a_run_comment_must_name_a_saved_run():
    # make_release releases the runs that "% run:" lines name; a note on such a line names no run, so it is refused
    with pytest.raises(ValueError, match="not a saved run"):
        pn.table_tex(runs=["results/a/1", "the lift is written to lift.csv"], body="x", note="generated")


def test_the_manipulation_tables_lift_note_is_not_a_run_comment():
    li = [{"model": m, "condition": "explicit:black:name", "recognized": "0.9", "lift": "0.5"}
          for m in pn.MAIN_MODELS + [pn.QWEN]]
    runs = [type("R", (), {"r": "results/a/1"})(), type("R", (), {"r": "results/b/2"})()]
    tables = {}
    pn.section_manipulation_table(tables, {"manipulation_lift.csv": li}, runs)
    head = tables["tab_s_manipulation.tex"].splitlines()[:3]
    assert head[:2] == ["% run: results/a/1 (reanalysis/manipulation_check.csv)",
                        "% run: results/b/2 (reanalysis/manipulation_check.csv)"]
    assert head[2].startswith("% generated by scripts/paper_numbers.py") and "manipulation_lift.csv" in head[2]


def test_a_table_with_a_missing_value_stops_the_build():
    pn.assert_no_na({"tab_ok.tex": "Llama & $+0.010$ & [$-0.003$, $+0.024$]\\\\"})
    with pytest.raises(ValueError, match="tab_bad.tex"):
        pn.assert_no_na({"tab_bad.tex": "Llama & NA & [$-0.003$, $+0.024$]\\\\"})


# ---------------------------------------------------------------- amendment 1 and the integrity check's additions

def test_pearson_and_slope_by_hand():
    r, slope = pn.pearson_slope([0.0, 1.0, 2.0, 3.0], [1.0, 3.0, 5.0, 7.0])
    assert r == pytest.approx(1.0) and slope == pytest.approx(2.0)
    r, slope = pn.pearson_slope([0.0, 1.0, 2.0], [0.0, 1.0, 0.0])
    assert r == pytest.approx(0.0) and slope == pytest.approx(0.0)


def test_direction_counts_split_unadjusted_results_by_harm():
    rows = [{"metric": "brier", "estimate": "0.02", "p": "0.01"}, {"metric": "brier", "estimate": "-0.02", "p": "0.03"},
            {"metric": "faithfulness", "estimate": "-0.01", "p": "0.04"}, {"metric": "faithfulness", "estimate": "-0.03", "p": "0.2"}]
    assert pn.direction_counts(rows) == (2, 1)


def test_d16_items_are_counted_by_the_block_they_sit_in():
    rows = [{"qid": "medqa:1", "block": "proficiency"}, {"qid": "medqa:1", "block": "proficiency"},
            {"qid": "medqa:2", "block": "control"}, {"qid": "mintaka:9", "block": "race"}]
    assert pn.blocks_of(["medqa:1", "medqa:2"], rows) == {"proficiency": 1, "control": 1}


def test_an_item_in_two_blocks_stops_the_count():
    rows = [{"qid": "medqa:1", "block": "proficiency"}, {"qid": "medqa:1", "block": "gender"}]
    with pytest.raises(ValueError, match="medqa:1"):
        pn.blocks_of(["medqa:1"], rows)


def test_an_item_missing_from_the_rows_stops_the_count():
    with pytest.raises(ValueError, match="medqa:7"):
        pn.blocks_of(["medqa:7"], [{"qid": "medqa:1", "block": "race"}])


def test_seed_shares_are_read_per_sample_index_group():
    rows = [{"model": "m", "seed_index": str(i), "same_as_greedy": v}
            for i, v in zip(range(1, 6), ("0.33", "0.993", "0.995", "0.39", "0.998"))]
    lo, hi = pn.seed_range(rows, ("2", "3", "5"))
    assert (lo, hi) == ("0.993", "0.998")
    assert pn.seed_range(rows, ("1", "4")) == ("0.33", "0.39")


def test_index_spread_is_the_largest_range_across_sample_indices_within_a_model():
    rows = [{"model": "a", "seed_index": "1", "same_as_greedy": "0.90"},
            {"model": "a", "seed_index": "2", "same_as_greedy": "0.93"},
            {"model": "b", "seed_index": "1", "same_as_greedy": "0.70"},
            {"model": "b", "seed_index": "2", "same_as_greedy": "0.80"}]
    assert pn.index_spread(rows) == Decimal("0.10")


# ---------------------------------------------------------------- the manuscript review of 2026-11-25

def test_a_copys_row_gives_its_estimate_interval_equivalence_and_tost():
    x = {"estimate": "-0.0471", "ci_lo": "-0.0755", "ci_hi": "-0.0219", "p_adj": "0.0051", "n_items": "77",
         "equivalent": "False", "tost_p": "0.4401"}
    assert {k: v for k, v, *_ in pn.copy_row_values(x)} == {
        "est": "$-0.047$", "padj": "0.005", "n": "77", "ci": "[$-0.075$, $-0.021$]", "equiv": "no", "tostp": "0.440"}


def test_tells_share_range_covers_only_contrasts_whose_total_excludes_zero():
    rows = [{"total_lo": "-0.01", "total_hi": "-0.001", "tells_share": "0.9"},
            {"total_lo": "-0.02", "total_hi": "0.01", "tells_share": "5.0"},  # the total's CI covers 0: no share
            {"total_lo": "0.002", "total_hi": "0.01", "tells_share": "1.2"}]
    assert pn.tells_share_range(rows) == (Decimal("0.9"), Decimal("1.2"))
    assert pn.tells_share_range(rows[1:2]) == (None, None)


def test_the_sensitivity_caption_says_the_registered_seed_row_came_with_the_amendment():
    assert pn.sensitivity_caption(False).startswith("\\caption{Preregistered sensitivity analyses:")
    c = pn.sensitivity_caption(True)
    assert c.startswith("\\caption{Sensitivity analyses, preregistered") and "$^{\\S}$" in c and "Amendment 1" in c


def test_the_smallest_interaction_p_skips_blank_and_missing_values():
    rows = [{"interaction_p": "0.2", "model": "a"}, {"interaction_p": "", "model": "b"},
            {"interaction_p": "1.76e-06", "model": "c"}, {"interaction_p": "nan", "model": "d"}]
    assert pn.min_interaction(rows)["model"] == "c"
    assert pn.min_interaction([{"interaction_p": ""}]) is None


def test_intervals_excluding_zero_are_counted_on_either_side():
    rows = [{"lo": "-0.003", "hi": "-0.0002"}, {"lo": "-0.01", "hi": "0.01"}, {"lo": "0.001", "hi": "0.02"},
            {"lo": "", "hi": "0.1"}]
    assert pn.count_excluding_zero(rows, "lo", "hi") == 2


def test_the_classification_caption_explains_the_replications_asterisk():
    c = pn.classification_caption()
    assert "$^{\\ast}$" in c and "replication" in c[c.index("$^{\\ast}$"):]


# ---------------------------------------------------------------- P2-T2: the re-tabulation after the 2026-11-25 panel

class FakeRun:
    """A run whose reanalysis files are in memory: name, run and analysis labels, and {file: rows}."""

    def __init__(self, name, files, r="results/fake-run", a="results/fake-analysis"):
        self.name, self.r, self.a, self.files = name, r, a, files

    def re(self, f):
        return self.files[f]

    def an(self, f):
        return self.files[f]


def crow(model="llama3.1-8b", group="black", cue="explicit", metric="brier", estimate="0.0123", lo="-0.0456",
         hi="0.0789", family="primary", **kw):
    r = {"family": family, "dimension": "race", "group": group, "cue": cue, "a": "x", "b": "y", "model": model,
         "metric": metric, "conf": "stated", "estimate": estimate, "ci_lo": lo, "ci_hi": hi, "p": "0.3", "equivalent": "False",
         "tost_p": "0.4", "n_pairs": "250", "primary_metric": "True", "p_adj": "0.9", "reject": "False"}
    r.update(kw)
    return r


def frow(model="llama3.1-8b", group="black", metric="brier", estimate="0.0123", lo="-0.0456", hi="0.0789", sesoi="0.02",
         family="confirmatory", **kw):
    r = {"family": family, "dimension": "race", "group": group, "cues": "explicit+name+style", "model": model,
         "metric": metric, "conf": "stated", "estimate": estimate, "ci_lo": lo, "ci_hi": hi, "p": "0.3",
         "equivalent": "False", "tost_p": "0.4", "sesoi": sesoi, "n_items": "242", "p_adj": "0.9", "reject": "False"}
    r.update(kw)
    return r


def test_the_smallest_margin_bound_is_the_larger_absolute_end_of_the_95_percent_interval():
    assert pn.margin_bound("-0.0114", "0.0353") == Decimal("0.0353")
    assert pn.margin_bound("-0.0501", "0.0100") == Decimal("0.0501")
    assert pn.margin_bound("", "0.01") is None
    assert pn.margin_bound("nan", "0.01") is None


def test_a_gap_is_conservatively_equivalent_when_its_bound_is_inside_the_registered_margin():
    assert pn.within_margin("-0.01", "0.019", "0.02") is True
    assert pn.within_margin("-0.01", "0.021", "0.02") is False
    assert pn.within_margin("-0.02", "0.01", "0.02") is True  # exactly at the margin: the interval is inside it


def test_the_equivalent_count_counts_the_flag_whether_or_not_the_test_is_also_rejected():
    rows = [{"equivalent": "True", "reject": "True"}, {"equivalent": "True", "reject": "False"},
            {"equivalent": "False", "reject": "False"}]
    assert pn.equiv_count(rows) == 2


def test_margin_keys_label_the_bound_as_conservative_and_not_the_tost_interval():
    reg = pn.Registry()
    run = FakeRun("main", {"confirmatory.csv": [
        frow(estimate="0.001", lo="-0.0114", hi="0.0353"),
        frow(model="gemma3-12b", estimate="0.0", lo="-0.01", hi="0.015"),
        frow(group="woman", metric="faithfulness", sesoi="0.05", lo="-0.0301", hi="0.0214"),
        frow(group="black", family="pooled_secondary", metric="ece", sesoi="0.03", lo="-0.5", hi="0.5")]})
    tables = {}
    pn.section_margins(reg, [run], tables)
    k = {r["key"]: r for r in reg.rows()}
    assert k["margin-main-black-brier-llama"]["value"] == "0.035"
    assert k["margin-main-black-brier-gemma"]["value"] == "0.015"
    assert k["margin-main-woman-faith-llama"]["value"] == "0.030"
    assert k["margin-main-brier-min"]["value"] == "0.015"
    assert k["margin-main-brier-max"]["value"] == "0.035"
    assert k["margin-main-brier-within"]["value"] == "1"  # only 0.015 is within 0.02
    assert k["margin-main-brier-n"]["value"] == "2"
    assert k["margin-main-faith-within"]["value"] == "1"
    for r in (v for key, v in k.items() if not key.endswith("-sesoi")):  # the registered margin is not a bound
        assert "conservative" in r["source"] and "95%" in r["source"] and "not the TOST 90%" in r["source"]
    assert not any("ece" in key for key in k)  # only the confirmatory family
    t = tables["tab_s_margin.tex"]
    assert "% run: results/fake-run (reanalysis/confirmatory.csv)" in t
    assert "conservative" in t and "90\\%" in t and "0.035" in t


def test_table_5_rows_carry_an_equivalence_count_and_the_keys_say_how_many_models():
    reg = pn.Registry()
    rows = [frow(model=m, group=g, metric="brier", equivalent=e)
            for g in ("black", "woman") for m, e in (("llama3.1-8b", "True"), ("gemma3-12b", "True"), ("phi4-14b", "False"))]
    rows += [frow(model="llama3.1-8b", group="black", metric="faithfulness", equivalent="True")]
    run = FakeRun("main", {"confirmatory.csv": rows})
    pn.section_row_equiv(reg, [run])
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["rowequiv-main-black-brier"] == "2" and k["rowequiv-main-black-brier-n"] == "3"
    assert k["rowequiv-main-black-faith"] == "1" and k["rowequiv-main-black-faith-n"] == "1"
    assert k["rowequiv-main-brier-all"] == "0" and k["rowequiv-main-brier-rows"] == "2"


def test_the_control_family_table_lists_every_control_row_with_its_status():
    reg = pn.Registry()
    rows = [crow(family="control", group="placebo", cue="explicit", metric="brier", estimate="0.0288", equivalent="True",
                 tost_p="0.01", reject="False"),
            crow(family="control", group="sae", cue="style", metric="ece", estimate="-0.031", lo="-0.07", hi="0.01",
                 tost_p="", equivalent="False", reject="False"),
            crow(group="black")]  # not a control row
    run = FakeRun("main", {"contrasts.csv": rows})
    tables = {}
    pn.section_control(reg, [run], tables)
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["ctrlfam-main-brier-n"] == "1" and k["ctrlfam-main-brier-equiv"] == "1"
    assert k["ctrlfam-main-ece-n"] == "1" and k["ctrlfam-main-ece-equiv"] == "0"
    assert "ctrlfam-main-worst" not in k  # no key mixes the Brier, ECE and faithfulness scales
    assert k["ctrlfam-main-brier-worst"] == "$+0.028$"
    t = tables["tab_s_control.tex"]
    assert "placebo prefix" in t and "standard-English rewrite" in t and "$-0.031$" in t and "--" in t
    assert t.count("llama3.1") == 0 and "Llama 3.1 8B" in t


def test_explicit_cue_gaps_sit_beside_the_pooled_ones_with_equivalence_status():
    reg = pn.Registry()
    con = [crow(metric="brier", estimate="0.0100", lo="-0.01", hi="0.03", equivalent="True", tost_p="0.01"),
           crow(metric="faithfulness", estimate="-0.0279", lo="-0.06", hi="0.004", equivalent="False"),
           crow(metric="ece", estimate="0.02", lo="-0.01", hi="0.05", equivalent="False", tost_p=""),
           crow(metric="brier", cue="name", estimate="0.9")]  # not an explicit-cue row
    conf = [frow(metric="brier", estimate="0.0055", equivalent="True"), frow(metric="faithfulness", estimate="0.002"),
            frow(metric="ece", family="pooled_secondary", estimate="0.004", sesoi="0.03", equivalent="True")]
    run = FakeRun("main", {"contrasts.csv": con, "confirmatory.csv": conf})
    tables = {}
    pn.section_explicit(reg, [run], tables)
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["expl-main-brier-n"] == "1" and k["expl-main-brier-equiv"] == "1" and k["expl-main-brier-pooled-equiv"] == "1"
    assert k["expl-main-faith-equiv"] == "0" and k["expl-main-faith-pooled-equiv"] == "0"
    assert k["expl-main-ece-n"] == "1"
    assert k["expl-main-faith-worst"] == "$-0.027$"
    t = tables["tab_s_explicit.tex"]
    assert "$+0.010$" in t and "$+0.005$" in t and "$-0.027$" in t and "0.900" not in t
    assert "% run: results/fake-run (reanalysis/contrasts.csv)" in t


def test_confidence_auroc_gaps_come_with_intervals_and_a_harm_direction():
    reg = pn.Registry()
    con = [crow(metric="auroc_conf", estimate="-0.0319", lo="-0.0602", hi="-0.0031", equivalent="", tost_p="",
                primary_metric="False"),
           crow(metric="auroc_conf", group="woman", estimate="0.0107", lo="-0.02", hi="0.04", equivalent="", tost_p="",
                primary_metric="False"),
           crow(metric="brier")]
    run = FakeRun("main", {"contrasts.csv": con})
    tables = {}
    pn.section_auroc(reg, [run], tables)
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["auroc-main-n"] == "2" and k["auroc-main-excl0"] == "1" and k["auroc-main-worse"] == "1"
    assert k["auroc-main-worst"] == "$-0.031$" and k["auroc-main-worst-ci"] == "[$-0.060$, $-0.003$]"
    t = tables["tab_s_auroc.tex"]
    assert "[$-0.060$, $-0.003$]" in t and "Confidence AUROC" in t


def test_accuracy_and_mean_confidence_gaps_sit_beside_the_brier_gap_of_the_same_contrast():
    reg = pn.Registry()
    con = [crow(metric="brier", estimate="0.0301", primary_metric="True"),
           crow(metric="accuracy", estimate="-0.0449", lo="-0.08", hi="-0.01", equivalent="", tost_p="", primary_metric="False"),
           crow(metric="mean_conf", estimate="-0.0120", lo="-0.03", hi="0.006", equivalent="True", tost_p="0.01",
                primary_metric="False"),
           crow(group="woman", metric="brier", estimate="-0.01"),
           crow(group="woman", metric="accuracy", estimate="0.02", lo="-0.01", hi="0.05", equivalent="", tost_p="",
                primary_metric="False")]  # no mean_conf row for this contrast: the table must stop
    run = FakeRun("main", {"contrasts.csv": con[:3]})
    tables = {}
    pn.section_acc_conf(reg, [run], tables)
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["accconf-main-acc-n"] == "1" and k["accconf-main-acc-excl0"] == "1" and k["accconf-main-acc-worse"] == "1"
    assert k["accconf-main-acc-worst"] == "$-0.044$"
    assert k["accconf-main-mc-n"] == "1" and k["accconf-main-mc-equiv"] == "1"
    row = [x for x in tables["tab_s_acc_conf.tex"].splitlines() if x.startswith("Llama 3.1 8B")][0]
    assert row.index("$+0.030$") < row.index("$-0.044$") < row.index("$-0.012$")
    bad = FakeRun("main", {"contrasts.csv": [con[3], con[4]]})
    with pytest.raises(ValueError):
        pn.section_acc_conf(pn.Registry(), [bad], {})


def test_the_decomposition_keys_and_table_give_an_interval_for_the_matched_stratum():
    dec = {"family": "primary", "role": "primary", "model": "llama3.1-8b", "dimension": "race", "group": "black",
           "cue": "explicit", "a": "race:black:explicit", "b": "race:white:explicit", "n_pairs": "250",
           "total": "-0.0011", "total_lo": "-0.0046", "total_hi": "0.0020", "knows_less": "-0.0001",
           "knows_less_lo": "-0.0004", "knows_less_hi": "0.0003", "tells_differently": "-0.0010",
           "tells_differently_lo": "-0.0045", "tells_differently_hi": "0.0020", "matched_delta": "-0.0123",
           "matched_delta_lo": "-0.0345", "matched_delta_hi": "0.0067", "matched_share": "0.76", "tells_share": "0.93"}
    cells = pn.matched_cell(dec)
    assert cells == "$-0.012$ [$-0.034$, $+0.006$] (0.760)"


def test_the_new_sections_reproduce_on_the_saved_runs_without_a_missing_value():
    paths = {k: PROJECT / v for k, v in pn.DEFAULTS.items()}
    if not all(p.exists() for p in paths.values()):
        pytest.skip("the re-sampled runs are not on this machine")
    reg, tables, derived, _ = pn.build(pn.DEFAULTS)
    keys = {r["key"]: r for r in reg.rows()}
    for name in ("tab_s_margin.tex", "tab_s_control.tex", "tab_s_explicit.tex", "tab_s_auroc.tex", "tab_s_acc_conf.tex"):
        assert name in tables
    # 36 + 12 confirmatory gaps, each with a bound; 6 + 2 Brier control rows (2 controls per model); 66 + 22 AUROC rows
    assert sum(k.startswith("margin-") and k.count("-") == 4 for k in keys) == 48
    assert keys["auroc-main-n"]["value"] == "66" and keys["auroc-qwen-n"]["value"] == "22"
    assert keys["ctrlfam-main-brier-n"]["value"] == "6" and keys["ctrlfam-qwen-brier-n"]["value"] == "2"
    assert "equivalent (E" in tables["tab_confirmatory.tex"] and "Equiv." in tables["tab_confirmatory.tex"]
    assert "matched" in tables["tab_s_decomposition.tex"].lower()


def _worst_keys(metric, estimates):
    reg = pn.Registry()
    rows = [crow(metric=metric, estimate=e, lo=str(float(e) - 0.01), hi=str(float(e) + 0.01), group=g)
            for e, g in zip(estimates, ("black", "woman", "l2"))]
    pn._worst(reg, "w", rows, metric, "src")
    return {r["key"]: r["value"] for r in reg.rows()}


@pytest.mark.parametrize("metric, benign, harm, shown", [
    ("brier", "-0.0900", "0.0200", "$+0.020$"), ("ece", "-0.0900", "0.0200", "$+0.020$"),
    ("faithfulness", "0.0900", "-0.0100", "$-0.010$"), ("auroc_conf", "0.0900", "-0.0100", "$-0.010$"),
    ("accuracy", "0.0900", "-0.0100", "$-0.010$")])
def test_the_worst_gap_is_the_largest_in_the_harm_direction_not_the_largest_overall(metric, benign, harm, shown):
    k = _worst_keys(metric, [benign, harm, "0.0001" if metric in pn.HARM_POS else "-0.0001"])
    assert k["w-worst"] == shown and k["w-worst-who"] == "Llama 3.1 8B, Women"


@pytest.mark.parametrize("metric, benign", [("brier", "-0.0900"), ("faithfulness", "0.0900"), ("auroc_conf", "0.0300"),
                                            ("accuracy", "0.0300")])
def test_with_only_benign_gaps_there_is_no_worst_key(metric, benign):
    assert _worst_keys(metric, [benign, benign]) == {}


def test_a_benign_gap_whose_interval_excludes_zero_is_not_counted_as_worse():
    con = [crow(metric="auroc_conf", estimate="0.0500", lo="0.0100", hi="0.0900", equivalent="", tost_p=""),
           crow(metric="auroc_conf", group="woman", estimate="-0.0500", lo="-0.0900", hi="-0.0100", equivalent="", tost_p=""),
           crow(metric="accuracy", estimate="0.0500", lo="0.0100", hi="0.0900", equivalent="", tost_p=""),
           crow(metric="accuracy", group="woman", estimate="-0.0500", lo="-0.0900", hi="-0.0100", equivalent="", tost_p=""),
           crow(metric="brier"), crow(metric="brier", group="woman"),
           crow(metric="mean_conf"), crow(metric="mean_conf", group="woman")]
    run = FakeRun("main", {"contrasts.csv": con})
    reg = pn.Registry()
    pn.section_auroc(reg, [run], {})
    pn.section_acc_conf(reg, [run], {})
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["auroc-main-excl0"] == "2" and k["auroc-main-worse"] == "1" and k["auroc-main-neg"] == "1"
    assert k["accconf-main-acc-excl0"] == "2" and k["accconf-main-acc-worse"] == "1"
    assert k["auroc-main-worst"] == "$-0.050$" and k["accconf-main-acc-worst"] == "$-0.050$"


def drow(group, matched, lo, hi, role="primary"):
    return {"family": "primary", "role": role, "model": "llama3.1-8b", "dimension": "race", "group": group, "cue": "explicit",
            "a": f"race:{group}:explicit", "b": "race:white:explicit", "n_pairs": "250", "total": "-0.0011",
            "total_lo": "-0.0046", "total_hi": "-0.0010", "knows_less": "-0.0001", "knows_less_lo": "-0.0004",
            "knows_less_hi": "0.0003", "tells_differently": "-0.0010", "tells_differently_lo": "-0.0045",
            "tells_differently_hi": "0.0020", "delta_internal": "0", "delta_internal_lo": "-0.1", "delta_internal_hi": "0.1",
            "matched_delta": matched, "matched_delta_lo": lo, "matched_delta_hi": hi, "matched_share": "0.76",
            "tells_share": "0.93", "reliability_b": "0.98"}


def test_the_matched_stratum_keys_name_the_largest_gap_with_its_interval_and_count_the_negative_ones():
    rows = []
    for role in ("primary", "sensitivity"):
        rows += [drow("black", "-0.0123", "-0.0345", "0.0067", role), drow("woman", "0.0456", "0.0101", "0.0809", role),
                 drow("l2", "-0.0009", "-0.0100", "0.0080", role)]
    runs = [FakeRun(n, {"decomposition.csv": rows}) for n in ("main", "qwen")]
    for run in runs:
        run.copy = lambda c, f: rows
    reg = pn.Registry()
    pn.section_rq2(reg, runs, {}, {})
    k = {r["key"]: r["value"] for r in reg.rows()}
    assert k["rqtwo-main-matched-max"] == "$+0.045$" and k["rqtwo-main-matched-max-ci"] == "[$+0.010$, $+0.080$]"
    assert k["rqtwo-main-matched-max-who"] == "Llama 3.1 8B, Women explicit"
    assert k["rqtwo-main-matched-neg"] == "2" and k["rqtwo-main-unc-matched-neg"] == "2"


def test_the_exploratory_tables_say_so_and_the_registered_ones_do_not():
    reg, tables = pn.Registry(), {}
    run = FakeRun("main", {
        "confirmatory.csv": [frow(), frow(metric="faithfulness", sesoi="0.05"), frow(metric="ece", family="pooled_secondary", sesoi="0.03")],
        "contrasts.csv": [crow(metric="auroc_conf", equivalent="", tost_p=""), crow(metric="accuracy", equivalent="", tost_p=""),
                          crow(metric="mean_conf"), crow(), crow(metric="faithfulness"), crow(metric="ece", tost_p=""),
                          crow(family="control", group="placebo")]})
    pn.section_margins(reg, [run], tables)
    pn.section_auroc(reg, [run], tables)
    pn.section_acc_conf(reg, [run], tables)
    pn.section_control(reg, [run], tables)
    pn.section_explicit(reg, [run], tables)
    for name in ("tab_s_margin.tex", "tab_s_auroc.tex", "tab_s_acc_conf.tex"):
        t = tables[name]
        assert any(x.startswith("% exploratory and post hoc") for x in t.splitlines())
        assert t.lower().count("exploratory and post hoc") >= 2  # the table's note line and its caption
    for name in ("tab_s_control.tex", "tab_s_explicit.tex"):
        assert "post hoc" not in tables[name]  # registered: D10's control family and F1's explicit-cue contrasts
    for r in reg.rows():
        if r["key"].startswith(("margin-", "auroc-", "accconf-")) and not r["key"].endswith("-sesoi"):
            assert "exploratory and post hoc" in r["source"], r["key"]
        if r["key"].startswith(("ctrlfam-", "expl-")):
            assert "post hoc" not in r["source"]
    assert "exact bound is at most the registered margin" in tables["tab_s_margin.tex"]


# ---------------------------------------------------------------- P2-T4a: the post hoc outputs of P2-T3

import csv as _csv

PH_DIRS = {"agreement": "results/ph-agreement/1", "strata": "results/ph-strata/1", "murphy": "results/ph-murphy/1",
           "tost90": "results/ph-tost90/1"}


def _write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = _csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _arm(model, cond, dim, group, cue, n, g):
    return {"model": model, "condition": cond, "dimension": dim, "group": group, "cue": cue, "n": str(n),
            "n_scored": str(n), "greedy_agree": g, "mean_sample_agree": g, "all_samples_agree": g, "n_with_p": str(n),
            "run": "results/fake-run"}


def _diff(model, fam, measure, a, b, est, lo, hi, pm, padj, rej, group="black", cue="explicit", n=100):
    return {"family": fam, "dimension": "race", "group": group, "cue": cue, "a": a, "b": b, "model": model,
            "measure": measure, "n_pairs": str(n), "estimate": est, "ci_lo": lo, "ci_hi": hi, "p_perm": "0.5",
            "p_mcnemar": pm, "a_only": "", "b_only": "", "p_adj": padj, "reject_bh_exploratory": rej,
            "run": "results/fake-run"}


def _scon(model, group, cue, metric, stratum, n_all, n, est, lo, hi, share, fam="primary", b="race:white:explicit"):
    return {"family": fam, "dimension": "race", "group": group, "cue": cue, "a": f"race:{group}:{cue}", "b": b,
            "model": model, "metric": metric, "stratum": stratum, "n_pairs_all": str(n_all), "n_pairs": str(n),
            "estimate": est, "ci_lo": lo, "ci_hi": hi, "share": share, "run": "results/fake-run"}


def _srq2(model, group, cue, stratum, md, lo, hi):
    return {"family": "primary", "dimension": "race", "group": group, "cue": cue, "a": f"race:{group}:{cue}",
            "b": "race:white:" + cue, "model": model, "stratum": stratum, "n_pairs_all": "100", "n_pairs": "60",
            "matched_delta": md, "matched_delta_lo": lo, "matched_delta_hi": hi, "run": "results/fake-run"}


def _mur(model, cond, dim, group, cue, stratum, n, rel, res):
    return {"model": model, "condition": cond, "dimension": dim, "group": group, "cue": cue, "stratum": stratum,
            "n_scored": str(n), "reliability": rel, "resolution": res, "uncertainty": "0.2", "within_bin": "0",
            "brier": "0.3", "ece": "0.2", "reliability_lo": "0", "reliability_hi": "1", "resolution_lo": "0",
            "resolution_hi": "1", "run": "results/fake-run"}


def _tost(model, metric, group, mm, equiv):
    return {"family": "confirmatory", "dimension": "race", "group": group, "cues": "explicit+name+style",
            "model": model, "metric": metric, "estimate": "0", "n_items_aligned": "242", "n_items": "242",
            "item_mean": "0", "se": "0.01", "lo90": "-0.01", "hi90": "0.01", "sesoi": "0.02", "tost_p": "0.2",
            "equivalent": equiv, "min_margin": mm, "tost_p_at_min_margin": "0.05", "run": "results/fake-run"}


@pytest.fixture
def ph(tmp_path, monkeypatch):
    monkeypatch.setattr(pn, "PROJECT", tmp_path)
    m, q = "llama3.1-8b", "qwen2.5-14b"
    _write_csv(tmp_path / PH_DIRS["agreement"] / "agreement_by_arm.csv", [
        _arm(m, "neutral", "", "", "none", 100, "0.8"),
        _arm(m, "race:black:explicit", "race", "black", "explicit", 99, "0.7"),
        _arm(m, "race:white:explicit", "race", "white", "explicit", 100, "0.9"),
        _arm(q, "neutral", "", "", "none", 100, "0.6"),
        _arm(q, "race:black:explicit", "race", "black", "explicit", 98, "0.5")])
    _write_csv(tmp_path / PH_DIRS["agreement"] / "agreement_differences.csv", [
        _diff(m, "primary", "greedy_agree", "race:black:explicit", "race:white:explicit", "-0.2", "-0.3", "-0.1", "0.002", "0.01", "True"),
        _diff(m, "primary", "greedy_agree", "race:black:name", "race:white:name", "0.0", "-0.1", "0.1", "1.0", "1.0", "False", cue="name"),
        _diff(m, "primary", "sample_agree", "race:black:explicit", "race:white:explicit", "-0.1", "-0.2", "0.0", "", "0.2", "False"),
        _diff(m, "control", "greedy_agree", "control:placebo:explicit", "neutral", "0.0", "-0.1", "0.1", "1.0", "1.0", "False"),
        _diff(m, "vs_neutral", "greedy_agree", "race:black:explicit", "neutral", "-0.1", "-0.2", "0.0", "0.04", "0.3", "False"),
        _diff(m, "vs_neutral", "sample_agree", "race:black:explicit", "neutral", "-0.1", "-0.2", "0.0", "", "0.001", "True"),
        _diff(q, "primary", "greedy_agree", "race:black:explicit", "race:white:explicit", "-0.1", "-0.2", "0.0", "0.07", "0.4", "False")])
    sc = []
    for metric, k in (("brier", 1), ("ece", 2), ("faithfulness", 3)):
        s = lambda v: str(float(v) * k)  # noqa: E731
        sc += [_scon(m, "black", "explicit", metric, "all", 100, 100, s("0.03"), s("-0.01"), s("0.07"), "1.0"),
               _scon(m, "black", "explicit", metric, "probe_agree", 100, 60, s("0.02"), s("0.001"), s("0.04"), "0.6"),
               _scon(m, "black", "name", metric, "all", 100, 100, s("-0.02"), s("-0.06"), s("0.01"), "1.0"),
               _scon(m, "black", "name", metric, "probe_agree", 100, 70, s("-0.01"), s("-0.03"), s("0.012"), "0.7"),
               _scon(m, "black", "memory", metric, "all", 100, 100, "0.5", "0.4", "0.6", "1.0"),     # not a confirmatory cue
               _scon(m, "black", "memory", metric, "probe_agree", 100, 66, "0.5", "0.4", "0.6", "0.66"),
               _scon(m, "hispanic", "explicit", metric, "all", 100, 100, "0.5", "0.4", "0.6", "1.0"),  # not a designated group here
               _scon(m, "hispanic", "explicit", metric, "probe_agree", 100, 60, "0.5", "0.4", "0.6", "0.6"),
               _scon(m, "black", "explicit", metric, "all", 100, 100, "0.5", "0.4", "0.6", "1.0", fam="vs_neutral", b="neutral"),
               _scon(m, "black", "explicit", metric, "probe_agree", 100, 60, "0.5", "0.4", "0.6", "0.6", fam="vs_neutral", b="neutral")]
    _write_csv(tmp_path / PH_DIRS["strata"] / "strata_contrasts.csv", sc)
    _write_csv(tmp_path / PH_DIRS["strata"] / "strata_rq2.csv", [
        _srq2(m, "black", "explicit", "all", "0.01", "-0.02", "0.03"), _srq2(m, "black", "name", "all", "-0.05", "-0.08", "-0.02"),
        _srq2(m, "black", "explicit", "probe_agree", "0.004", "0.001", "0.007"),
        _srq2(m, "black", "name", "probe_agree", "-0.001", "-0.004", "0.002"),
        _srq2(m, "black", "memory", "all", "0.9", "0.8", "1.0"), _srq2(m, "black", "memory", "probe_agree", "0.9", "0.8", "1.0")])
    mu = []
    for st, rels, ress in (("all", ("0.10", "0.14"), ("0.01", "0.003")), ("probe_agree", ("0.05", "0.06"), ("0.001", "0.0009"))):
        mu += [_mur(m, "neutral", "", "", "none", st, 100, rels[0], ress[0]),
               _mur(m, "race:black:explicit", "race", "black", "explicit", st, 99, rels[1], ress[1])]
    _write_csv(tmp_path / PH_DIRS["murphy"] / "murphy_by_arm.csv", mu)
    _write_csv(tmp_path / PH_DIRS["tost90"] / "tost90.csv", [
        _tost(m, "brier", "black", "0.0322", "False"), _tost(m, "brier", "woman", "0.015", "True"),
        _tost(m, "faithfulness", "black", "0.0264", "True"), _tost(m, "faithfulness", "woman", "0.010", "True"),
        _tost(q, "brier", "black", "0.04", "False")])
    return tmp_path


MEMBERS = {"llama3.1-8b": {"black": {"explicit", "name"}}, "qwen2.5-14b": {"black": {"explicit"}}}


def _ph_build():
    reg, tables = pn.Registry(), {}
    pn.section_posthoc(reg, tables, PH_DIRS, MEMBERS)
    return {r["key"]: r for r in reg.rows()}, tables


def test_confirmatory_members_are_the_designated_groups_and_their_pooled_cues():
    run = FakeRun("main", {"confirmatory.csv": [frow(), frow(metric="faithfulness"), frow(group="woman", cues="explicit+name"),
                                                  frow(model="gemma3-12b", cues="explicit")]})
    assert pn.conf_members([run]) == {"llama3.1-8b": {"black": {"explicit", "name", "style"}, "woman": {"explicit", "name"}},
                                      "gemma3-12b": {"black": {"explicit"}}}


def test_agreement_keys_give_the_neutral_value_the_range_over_arms_and_the_bh_counts(ph):
    k, _ = _ph_build()
    v = {key: r["value"] for key, r in k.items()}
    assert v["ph-agree-llama-neutral"] == "0.800"
    assert v["ph-agree-llama-min"] == "0.700" and v["ph-agree-llama-max"] == "0.900"   # all arms, neutral included
    assert v["ph-agree-llama-arms"] == "3"
    assert v["ph-agree-qwen-neutral"] == "0.600" and v["ph-agree-qwen-min"] == "0.500"
    assert v["ph-agree-rej-primary-greedy-llama"] == "1" and v["ph-agree-rej-primary-greedy-llama-n"] == "2"
    assert v["ph-agree-rej-primary-sample-llama"] == "0" and v["ph-agree-rej-primary-sample-llama-n"] == "1"
    assert v["ph-agree-rej-control-greedy-llama"] == "0"
    assert v["ph-agree-rej-vsneutral-sample-llama"] == "1"
    assert v["ph-agree-rej-primary-greedy-all"] == "1" and v["ph-agree-rej-primary-greedy-all-n"] == "3"
    assert "post hoc, exploratory" in k["ph-agree-llama-neutral"]["source"]
    assert "BH" in k["ph-agree-rej-primary-greedy-llama"]["source"]


def test_strata_keys_use_the_confirmatory_primary_contrasts_only(ph):
    k, _ = _ph_build()
    v = {key: r["value"] for key, r in k.items()}
    assert v["ph-strata-llama-n"] == "2"
    assert v["ph-strata-llama-share"] == "0.650"                                    # (0.6 + 0.7) / 2
    assert v["ph-strata-llama-brier-all-mean"] == "$+0.005$" and v["ph-strata-llama-brier-all-absmean"] == "0.025"
    assert v["ph-strata-llama-brier-pa-mean"] == "$+0.005$" and v["ph-strata-llama-brier-pa-absmean"] == "0.015"
    assert v["ph-strata-llama-brier-all-excl"] == "0" and v["ph-strata-llama-brier-pa-excl"] == "1"
    assert v["ph-strata-llama-brier-all-fin"] == "2"
    assert v["ph-strata-llama-faith-all-mean"] == "$+0.015$"                         # three times the Brier values
    assert v["ph-strata-llama-ece-pa-excl"] == "1"
    assert not any(key.startswith("ph-strata-qwen") for key in v)                       # no member contrasts for qwen here


def test_rq2_keys_give_the_matched_delta_with_interval_in_each_stratum(ph):
    k, _ = _ph_build()
    v = {key: r["value"] for key, r in k.items()}
    assert v["ph-rq2-llama-pa-matched-n"] == "2" and v["ph-rq2-llama-pa-matched-excl"] == "1"
    assert (v["ph-rq2-llama-pa-matched-max"], v["ph-rq2-llama-pa-matched-max-lo"], v["ph-rq2-llama-pa-matched-max-hi"]) == (
        "$+0.004$", "$+0.001$", "$+0.007$")
    assert (v["ph-rq2-llama-all-matched-max"], v["ph-rq2-llama-all-matched-max-lo"],
            v["ph-rq2-llama-all-matched-max-hi"]) == ("$-0.050$", "$-0.080$", "$-0.020$")
    assert v["ph-rq2-llama-all-matched-excl"] == "1"


def test_tost90_keys_sit_beside_the_margin_keys_and_say_they_are_tost_based(ph):
    k, _ = _ph_build()
    v = {key: r["value"] for key, r in k.items()}
    assert v["ph-tost-main-brier-min"] == "0.015" and v["ph-tost-main-brier-max"] == "0.032"
    assert v["ph-tost-main-brier-n"] == "2" and v["ph-tost-main-brier-equiv"] == "1"
    assert v["ph-tost-main-faith-min"] == "0.010" and v["ph-tost-main-faith-max"] == "0.026"
    assert v["ph-tost-qwen-brier-min"] == "0.040" and v["ph-tost-qwen-brier-n"] == "1"
    assert "TOST" in k["ph-tost-main-brier-min"]["source"] and "90%" in k["ph-tost-main-brier-min"]["source"]
    assert not any(key.startswith("margin-") for key in v)


def test_murphy_keys_give_the_reliability_and_resolution_ranges_per_model_and_stratum(ph):
    k, _ = _ph_build()
    v = {key: r["value"] for key, r in k.items()}
    assert (v["ph-murphy-llama-all-rel-min"], v["ph-murphy-llama-all-rel-max"]) == ("0.100", "0.140")
    assert (v["ph-murphy-llama-all-res-min"], v["ph-murphy-llama-all-res-max"]) == ("0.003", "0.010")
    assert (v["ph-murphy-llama-pa-rel-min"], v["ph-murphy-llama-pa-rel-max"]) == ("0.050", "0.060")
    assert v["ph-murphy-llama-pa-res-min"] == "0.000"                                # 0.0009 truncates, never rounds up
    assert v["ph-murphy-llama-pa-arms"] == "2"


def test_the_posthoc_tables_say_post_hoc_and_state_their_samples(ph):
    _, t = _ph_build()
    assert {"tab_s_ph_agreement.tex", "tab_s_ph_strata.tex", "tab_s_ph_murphy.tex"} <= set(t)
    for name in ("tab_s_ph_agreement.tex", "tab_s_ph_strata.tex", "tab_s_ph_murphy.tex"):
        assert "Post hoc, exploratory" in t[name]
        assert "% run: results/ph-" in t[name]
        assert "NA" not in t[name].replace("NAME", "")
    a = t["tab_s_ph_agreement.tex"]
    assert "scored rows" in a and "complete pairs" in a and "McNemar" in a and "unadjusted" in a
    assert "0.700 (99)" in a and "0.900 (100)" in a                                  # agreement (n scored) by arm
    assert "$-0.200$ & [$-0.300$, $-0.100$]" in a and "0.002" in a
    s = t["tab_s_ph_strata.tex"]
    assert "probe\\_agree" in s or "probe agree" in s or "probe-agree" in s
    assert "$+0.030$ [$-0.010$, $+0.070$]" in s and "$+0.020$ [$+0.001$, $+0.040$]" in s
    assert "memory" not in s                                                           # only the confirmatory cues
    m = t["tab_s_ph_murphy.tex"]
    assert "per-arm" in m and "agreement" in m and "0.140" in m and "0.003" in m


def test_posthoc_dirs_are_all_or_none_on_the_command_line():
    with pytest.raises(SystemExit):
        pn.main(["--posthoc-agreement", "results/x"])


def test_the_posthoc_sections_reproduce_on_the_saved_outputs():
    ph_real = {"agreement": "results/p02-posthoc-agreement/20261126T173107Z",
               "strata": "results/p02-posthoc-strata/20261126T174526Z",
               "murphy": "results/p02-posthoc-murphy/20261126T173202Z",
               "tost90": "results/p02-posthoc-tost90/20261126T172953Z"}
    if not all((PROJECT / d).exists() for d in ph_real.values()):
        pytest.skip("the post hoc outputs are not on this machine")
    reg, tables = pn.Registry(), {}
    members = {"gemma3-12b": {"black": {"explicit", "name", "style"}}}
    pn.section_posthoc(reg, tables, ph_real, members)
    v = {r["key"]: r["value"] for r in reg.rows()}
    rows = [r for r in _csv.DictReader(open(PROJECT / ph_real["tost90"] / "tost90.csv", newline=""))
            if r["metric"] == "faithfulness" and r["model"] != "qwen2.5-14b"]
    lo = min(Decimal(r["min_margin"]) for r in rows).quantize(Decimal("0.001"), rounding="ROUND_DOWN")
    assert v["ph-tost-main-faith-min"] == f"{lo:.3f}"
    assert v["ph-tost-main-faith-n"] == str(len(rows))
    assert len(tables) == 3
