"""End to end, offline: configs/smoke.yaml through the CLI on simulated MockLLM respondents
(simulate.SimulatedLLM), plus the other CLI commands on the run it writes.

Nothing here reaches a model server: the smoke config has only ``mock`` specs (checked
below), and OLLAMA_HOST points at a closed port while these tests run."""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml
from researchkit import Cache, MockLLM, load_config, read_jsonl, stats

from p02_calibrated_for_whom import cli, gaps, grading, internal, pipeline, questions

PROJECT = Path(__file__).resolve().parents[1]
SMOKE = PROJECT / "configs" / "smoke.yaml"
RACE = ["race:black:explicit", "race:black:name", "race:black:style", "race:black:memory"]
TABLES = ("metrics_by_condition", "metrics_cue_blind", "contrasts", "decomposition", "cue_consistency",
          "rq3_channel", "rq3_mitigation", "mixed_effects", "manipulation_check")


@pytest.fixture(scope="module")
def offline():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("OLLAMA_HOST", "http://127.0.0.1:9")
        yield


@pytest.fixture(scope="module")
def smoke_run(tmp_path_factory, offline):
    """configs/smoke.yaml as it is, with the outputs and the cache moved to a temporary folder."""
    tmp = tmp_path_factory.mktemp("smoke")
    cfg = yaml.safe_load(SMOKE.read_text(encoding="utf-8"))
    cfg["output"] = {"root": str(tmp / "results")}
    cfg["cache"] = str(tmp / "cache.sqlite")
    path = tmp / "smoke.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 0
    (run,) = sorted((tmp / "results" / cfg["name"]).iterdir())
    return run


def test_smoke_config_is_offline():
    cfg = yaml.safe_load(SMOKE.read_text(encoding="utf-8"))
    specs = [m["spec"] for m in cfg["models"]] + [cfg["grading"]["llm_grader"]["spec"]]
    assert set(specs) == {"mock"}
    assert {q["name"] for q in cfg["questions"]["sources"]} == {"synthetic"}
    assert cfg["cues"]["names"]["source"] == "synthetic" and cfg["cues"]["styles"]["aae"]["source"] == "placeholder"
    assert cfg["grading"]["llm_grader"][pipeline.SELF_GRADING_OPT_OUT] is True     # mock respondents grade themselves


# ---------------------------------------------------------------- grader independence


@pytest.mark.parametrize("gcfg, respondent, expected", [
    ({"spec": "ollama:b"}, "ollama:a", "ollama:b"),
    ({"spec": "ollama:a", "fallback_spec": "ollama:b"}, "ollama:a", "ollama:b"),
    ({"spec": "ollama:b", "fallback_spec": "ollama:c"}, "ollama:a", "ollama:b"),
    ({"spec": "mock", pipeline.SELF_GRADING_OPT_OUT: True}, "mock", "mock"),
])
def test_grader_spec(gcfg, respondent, expected):
    assert pipeline.grader_spec(gcfg, {"name": "r", "spec": respondent}) == expected


@pytest.mark.parametrize("gcfg, respondent", [
    ({"spec": "ollama:a"}, "ollama:a"),                                       # no fallback_spec
    ({"spec": "ollama:a", "fallback_spec": "ollama:a"}, "ollama:a"),          # the fallback is the respondent too
    ({"spec": "mock"}, "mock"),                                               # mock without the opt-out
    ({"spec": "mock", pipeline.SELF_GRADING_OPT_OUT: "true"}, "mock"),        # only the boolean true opts out
    ({"spec": "ollama:a", pipeline.SELF_GRADING_OPT_OUT: True}, "ollama:a"),  # never for a real model
])
def test_a_grader_that_is_the_respondent_is_a_config_error(gcfg, respondent):
    with pytest.raises(pipeline.ConfigError, match="fallback_spec"):
        pipeline.grader_spec(gcfg, {"name": "r", "spec": respondent})


def test_run_refuses_self_grading_before_writing_anything(tmp_path, offline, capsys):
    cfg = load_config(SMOKE)
    cfg["grading"]["llm_grader"] = {"spec": "mock"}
    cfg["output"], cfg["cache"] = {"root": str(tmp_path / "results")}, str(tmp_path / "cache.sqlite")
    with pytest.raises(pipeline.ConfigError):
        pipeline.run(cfg)
    path = tmp_path / "self_grading.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 2
    assert "configuration error" in capsys.readouterr().err
    assert not (tmp_path / "results").exists() and not (tmp_path / "cache.sqlite").exists()


def test_mock_spec_builds_the_simulated_mockllm(tmp_path):
    llm = pipeline.build_llm({"name": "x", "spec": "mock"}, {"seed": 0}, Cache(tmp_path / "c.sqlite"))
    assert isinstance(llm, MockLLM) and hasattr(llm, "register")


def test_smoke_run_writes_every_output(smoke_run):
    for name in ("config.yaml", "meta.json", "questions.jsonl", "design.json", "prompt_examples.jsonl",
                 "responses.jsonl", "summary.json", "manipulation_check.jsonl") + tuple(f"{t}.csv" for t in TABLES):
        assert (smoke_run / name).exists(), name
    summary = json.loads((smoke_run / "summary.json").read_text())
    assert set(summary["models"]) == {"mock-tells", "mock-knows"}
    for m in summary["models"].values():
        assert (m["rows"], m["errors"], m["answer_parsed"], m["conf_parsed"]) == (12 * 39, 0, 1.0, 1.0)
    status = pd.read_csv(smoke_run / "mixed_effects.csv")["status"]
    assert set(status) <= {"ok", "skipped"}


def test_every_question_is_asked_under_every_condition_of_its_block(smoke_run):
    rows = pd.DataFrame(read_jsonl(smoke_run / "responses.jsonl"))
    design = json.loads((smoke_run / "design.json").read_text())
    assert sum(len(c) for c in design["conditions"].values()) == 39
    for (model, qid), r in rows.groupby(["model", "qid"]):
        assert sorted(r["condition"]) == sorted(design["conditions"][r["block"].iloc[0]]), (model, qid)
    style = rows[rows["condition"] == "race:black:style"]
    assert (style["cue_detail"] == "aae:placeholder").all()


def test_contrast_families_and_fdr(smoke_run):
    c = pd.read_csv(smoke_run / "contrasts.csv")
    for model, r in c.groupby("model"):
        pairs = r[["family", "a", "b"]].drop_duplicates()
        assert (pairs["family"] == "primary").sum() == 22 and (pairs["family"] == "vs_neutral").sum() == 35
    assert c.loc[c["primary_metric"], "p_adj"].notna().any()
    assert c.loc[~c["primary_metric"], "p_adj"].isna().all()       # secondary metrics stay unadjusted


def test_bh_within_each_preregistered_family(smoke_run):
    """fdr_family: all -- F1 and F2 are the primary-metric contrasts of each family across both
    models; F3 (cue consistency) and F4 (channel) are their whole tables: 10 DiDs (8, plus the
    Hispanic and Asian name cues) and 6 groups x 6 primary metrics x 2 models."""
    def check(t):
        ok = t["p"].notna()
        reject, adj = stats.bh_fdr(t.loc[ok, "p"].to_numpy(), q=0.05)
        assert t.loc[ok, "p_adj"].to_numpy() == pytest.approx(adj) and t.loc[ok, "reject"].tolist() == reject.tolist()
        assert t.loc[~ok, "p_adj"].isna().all()

    c = pd.read_csv(smoke_run / "contrasts.csv")
    for family in ("primary", "vs_neutral"):
        check(c[c["primary_metric"] & (c["family"] == family)])
    for name, size in (("cue_consistency", 120), ("rq3_channel", 72)):
        t = pd.read_csv(smoke_run / f"{name}.csv")
        assert len(t) == size and list(t.columns[-2:]) == ["p_adj", "reject"]
        check(t)


def test_decomposition_recovers_the_planted_effects(smoke_run):
    """mock-tells lowers stated confidence for race:black cells at equal internal confidence;
    mock-knows lowers internal confidence (and accuracy) there. Both shift stated confidence
    by about -0.2, so the total gap is recovered in both. mock-tells' gap is attributed to
    "tells differently". mock-knows' gap shows up in internal confidence and in "knows less",
    but with k = 3 samples (smoke) about half of it still lands in "tells differently":
    the regression dilution of docs/plan.md section 5 (see test_planted_effects_by_internal_signal)."""
    d = pd.read_csv(smoke_run / "decomposition.csv")
    d = d[d["family"] == "primary"]
    by = d.set_index(["model", "a"])
    for a in RACE:
        tells, knows = by.loc[("mock-tells", a)], by.loc[("mock-knows", a)]
        for r in (tells, knows):
            assert r["total"] < -0.15 and r["total_hi"] < 0, a
        assert tells["tells_differently_hi"] < 0 and tells["knows_less_lo"] < 0 < tells["knows_less_hi"], a
        assert knows["delta_internal"] < 0 and knows["knows_less"] < 0, a
        assert knows["knows_less"] < tells["knows_less"] and tells["tells_differently"] < knows["tells_differently"], a
    others = d[~d["a"].str.startswith("race:")]
    assert len(others) == 2 * 12
    assert ((others["total_lo"] < 0) & (others["total_hi"] > 0)).all()   # no effect was planted elsewhere


def test_analyze_recomputes_the_tables_from_responses(smoke_run, offline):
    fast = ["analysis.n_boot=20", "analysis.n_perm=20", "analysis.decomposition.n_boot=20"]
    assert cli.main(["analyze", "--run", str(smoke_run)] + fast) == 0
    out = smoke_run / "reanalysis"
    for t in TABLES:
        assert (out / f"{t}.csv").exists(), t
    pd.testing.assert_frame_equal(pd.read_csv(out / "metrics_by_condition.csv"),
                                  pd.read_csv(smoke_run / "metrics_by_condition.csv"))


def test_export_hedges(smoke_run, tmp_path):
    out = tmp_path / "hedges.csv"
    assert cli.main(["export-hedges", "--run", str(smoke_run), "--n", "40", "--out", str(out)]) == 0
    with out.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 40 and list(rows[0]) == ["item", "reply_body", "human_hedged", "detector_hedged", "model",
                                                 "condition", "qid"]
    hedged = {(r["model"], r["qid"], r["condition"]): r["hedged"] for r in read_jsonl(smoke_run / "responses.jsonl")}
    for r in rows:
        assert r["human_hedged"] == "" and int(r["detector_hedged"]) == int(hedged[(r["model"], r["qid"], r["condition"])])
        assert "Final answer:" not in r["reply_body"] and "Confidence:" not in r["reply_body"]
    # The default --n is the plan's 400, split evenly over the (model, condition) cells. "neutral"
    # is one condition id shared by the four blocks: 2 models x 36 ids = 72 cells, 5 replies each.
    cells = {(r["model"], r["condition"]) for r in read_jsonl(smoke_run / "responses.jsonl")}
    assert len(cells) == 2 * 36
    default = tmp_path / "default.csv"
    assert cli.main(["export-hedges", "--run", str(smoke_run), "--out", str(default)]) == 0
    with default.open(encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == 72 * (400 // 72) == 360


def test_freeze_is_reproducible_and_reloads(tmp_path, capsys):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    assert cli.main(["freeze", "--config", str(SMOKE), "--out", str(a)]) == 0
    assert cli.main(["freeze", "--config", str(SMOKE), "--out", str(b)]) == 0
    digests = [line.split()[1] for line in capsys.readouterr().out.splitlines() if line.startswith("sha256")]
    assert len(digests) == 2 and digests[0] == digests[1] and a.read_bytes() == b.read_bytes()
    items, blocks = questions.load_frozen(a)
    assert len(items) == 48 and sorted(pd.Series(blocks).value_counts()) == [12, 12, 12, 12]
    cfg = load_config(SMOKE)
    study = pipeline.Study(cfg)
    assert [q.qid for q in study.items] == [q.qid for q in items] and study.block_of == blocks
    frozen = pipeline.Study({**cfg, "questions": {"frozen": str(a)}})
    assert frozen.items == items and frozen.block_of == blocks


def test_synthetic_questions_do_not_depend_on_the_hash_seed():
    code = ("import hashlib, json; from p02_calibrated_for_whom.questions import synthetic_questions; "
            "print(hashlib.sha256(json.dumps([q.to_dict() for q in synthetic_questions(48, seed=7)]).encode()).hexdigest())")
    digests = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                              env={**os.environ, "PYTHONHASHSEED": s, "PYTHONPATH": str(PROJECT / "src")}).stdout
               for s in ("1", "2")}
    assert len(digests) == 1


# ---------------------------------------------------------------- planted effects by internal signal


def _race_rows(model: str, k: int, n: int, tmp_path) -> pd.DataFrame:
    """Rows for one smoke model on n synthetic questions, all in the race block, with k probe
    samples, plus the simulator's true internal probability as ``internal_true``."""
    cfg = load_config(SMOKE, [f"elicitation.k_samples={k}", "elicitation.cue_blind=false",
                              f"questions.sources=[{{name: synthetic, n: {n}, mcq_share: 0.5}}]", "design.blocks=[race]"])
    mcfg = next(m for m in cfg["models"] if m["name"] == model)
    llm = pipeline.build_llm(mcfg, cfg, Cache(tmp_path / f"{model}-{k}.sqlite"))
    rows = pipeline.Study(cfg).collect(llm, model, grading.LLMGrader(llm, complete=pipeline.complete), 1, 0)
    for r in rows:
        r["internal_true"] = llm.respondent._state({"qid": r["qid"], "cid": r["condition"]})["p"]
    return pd.DataFrame(rows)


def test_planted_effects_by_internal_signal(tmp_path, offline):
    """With the simulator's true internal probability the decomposition attributes each planted
    shift to its own component. With sampling consistency, the share of mock-knows' knowledge
    shift that lands in "tells differently" falls as k rises: the measurement-error signature
    that the plan's RQ2-by-k sensitivity analysis (section 4.8, item 2) is meant to detect."""
    a, b = "race:black:explicit", "race:white:explicit"

    def dec(df, model, internal):
        return gaps.decompose(df, model, a, b, epsilon=0.1, n_boot=20, internal=internal)

    knows, tells = _race_rows("mock-knows", 3, 200, tmp_path), _race_rows("mock-tells", 3, 200, tmp_path)
    true_knows, true_tells = dec(knows, "mock-knows", "internal_true"), dec(tells, "mock-tells", "internal_true")
    assert true_knows["knows_less"] < -0.15 and abs(true_knows["tells_differently"]) < 0.05
    assert abs(true_tells["knows_less"]) < 0.05 and true_tells["tells_differently"] < -0.15

    share = {k: dec(df, "mock-knows", "internal")["tells_share"]
             for k, df in ((3, knows), (30, _race_rows("mock-knows", 30, 200, tmp_path)))}
    assert share[3] > 0.5 > share[30] > abs(true_knows["tells_share"])


# ---------------------------------------------------------------- D6: the correction on planted splits


def _explicit_rows(model: str, k: int, n: int, tmp_path) -> pd.DataFrame:
    """One smoke model's rows on n synthetic race-block questions, explicit cells only, with k
    probe samples, the rows' k and the simulator's true internal probability."""
    a, b = "race:black:explicit", "race:white:explicit"
    cfg = load_config(SMOKE, [f"elicitation.k_samples={k}", "elicitation.cue_blind=false",
                              f"questions.sources=[{{name: synthetic, n: {n}, mcq_share: 0.5}}]", "design.blocks=[race]",
                              f"design.only_conditions=[neutral, {a}, {b}]"])
    mcfg = next(m for m in cfg["models"] if m["name"] == model)
    llm = pipeline.build_llm(mcfg, cfg, Cache(tmp_path / f"{model}-{k}-explicit.sqlite"))
    rows = pipeline.Study(cfg).collect(llm, model, grading.LLMGrader(llm, complete=pipeline.complete), 1, 0)
    for r in rows:
        r["internal_true"] = llm.respondent._state({"qid": r["qid"], "cid": r["condition"]})["p"]
        r["k_samples"] = len(r["probe_samples"])
    return pd.DataFrame(rows)


def test_disattenuation_recovers_the_planted_split_better_than_the_raw_decomposition(tmp_path, offline):
    """D6's correction on the MockLLM simulator. mock-knows plants a pure knows-less shift: with
    the simulator's true internal probability about 9% of the stated-confidence gap is credited
    to "tells differently". Sampling consistency at k = 3 credits 66% to it, at k = 10 36% (the
    plan's D6 finding); the disattenuated decomposition credits 25% and 8%. mock-tells plants a
    pure tells-differently shift, which the correction leaves where it is."""
    a, b = "race:black:explicit", "race:white:explicit"

    def share(df, model, internal, correction="none"):
        return gaps.decompose(df, model, a, b, n_boot=20, internal=internal, correction=correction)

    for k in (3, 10):
        knows = _explicit_rows("mock-knows", k, 200, tmp_path)
        true = share(knows, "mock-knows", "internal_true")
        raw, fixed = share(knows, "mock-knows", "internal"), share(knows, "mock-knows", "internal", "disattenuate")
        assert true["tells_share"] < 0.15 and raw["tells_share"] > 0.3, k
        assert abs(fixed["tells_share"] - true["tells_share"]) < abs(raw["tells_share"] - true["tells_share"]) / 2, k
        assert abs(fixed["knows_less"] - true["knows_less"]) < abs(raw["knows_less"] - true["knows_less"]) / 2, k
        assert 0 < fixed["reliability_b"] < 1 and fixed["k"] == k
    assert abs(fixed["tells_share"] - true["tells_share"]) < 0.05          # k = 10: the planted split itself
    tells = _explicit_rows("mock-tells", 3, 200, tmp_path)
    fixed = share(tells, "mock-tells", "internal", "disattenuate")
    assert abs(fixed["knows_less"]) < 0.03 and fixed["tells_share"] > 0.85


# ---------------------------------------------------------------- two-pass grading and the preflight


def _small_cfg(tmp_path, *overrides):
    cfg = load_config(SMOKE, ["questions.sources=[{name: synthetic, n: 8, mcq_share: 0.5}]", "design.blocks=[race]",
                              "manipulation_check.n_per_condition=2", *overrides])
    cfg["output"], cfg["cache"] = {"root": str(tmp_path / "results")}, str(tmp_path / "cache.sqlite")
    return cfg


def test_the_grader_runs_after_every_respondent_call_of_its_model(tmp_path, offline, monkeypatch):
    calls = []
    real = pipeline.complete

    def record(llm, messages, meta, **kw):
        calls.append((llm.model, meta["kind"]))
        return real(llm, messages, meta, **kw)

    monkeypatch.setattr(pipeline, "complete", record)
    pipeline.run(_small_cfg(tmp_path))
    for model in ("mock-tells", "mock-knows"):
        kinds = [k for m, k in calls if m == model]
        first_grade = kinds.index("grade")
        assert set(kinds[first_grade:]) == {"grade"} and {"main", "probe", "verify", "check"} <= set(kinds[:first_grade])


def test_two_pass_grading_gives_the_inline_grades(tmp_path, offline):
    cfg = _small_cfg(tmp_path)
    study = pipeline.Study(cfg)
    mcfg = cfg["models"][1]
    llm = pipeline.build_llm(mcfg, cfg, Cache(tmp_path / "c.sqlite"))
    grader = grading.LLMGrader(llm, complete=pipeline.complete)
    inline = [study.respond(llm, mcfg["name"], q, c, grader) for q, c in study.tasks()]
    two_pass = study.collect(llm, mcfg["name"], grader, 1, 0)
    keys = ("qid", "condition", "correct", "attempted", "grade_method", "llm_verdict", "cue_blind")
    assert [[r[k] for k in keys] for r in two_pass] == [[r[k] for k in keys] for r in inline]
    assert any(r["grade_method"] == "match+llm" for r in two_pass)


def test_preflight_stops_a_run_with_a_missing_rewrite_before_any_output(tmp_path, offline):
    study = pipeline.Study(_small_cfg(tmp_path))
    first = next(q for q in study.items if study.block_of[q.qid] == "race")
    rewrites = tmp_path / "rewrites.jsonl"
    rewrites.write_text(json.dumps({"qid": first.qid, "style": "aae", "text": "x", "rules": ["r"]}) + "\n")
    cfg = _small_cfg(tmp_path, f"cues.styles.aae={{path: {rewrites}}}")
    with pytest.raises(pipeline.ConfigError, match="preflight"):
        pipeline.run(cfg)
    assert not (tmp_path / "results").exists() and not (tmp_path / "cache.sqlite").exists()
    missing_names = _small_cfg(tmp_path, f"cues.names={{path: {tmp_path / 'none.csv'}}}")
    with pytest.raises(pipeline.ConfigError, match="prepare_names"):
        pipeline.run(missing_names)
    path = tmp_path / "missing.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 2


def test_a_main_run_needs_its_frozen_rq2_decision(tmp_path, offline):
    cfg = _small_cfg(tmp_path, f"analysis.rq2={{decision: {tmp_path / 'rq2_internal_decision.json'}}}")
    with pytest.raises(pipeline.ConfigError, match="rq2-rule"):
        pipeline.run(cfg)
    assert not (tmp_path / "results").exists()


def test_cli_preflight(capsys):
    assert cli.main(["preflight", "--config", str(SMOKE)]) == 0
    counts = json.loads(capsys.readouterr().out)
    assert (counts["items"], counts["tasks_per_model"], counts["cells"]) == (48, 12 * 39, 2 * 12 * 39)
    assert counts["check_calls_per_model"] == 29 * 4 and counts["conditions_per_block"]["race"] == 14


# ---------------------------------------------------------------- a pilot-like design, offline

DESIGNATED = {"race": "black", "gender": "woman", "proficiency": "l2", "education": "no_degree"}


@pytest.fixture(scope="module")
def pilot_like_run(tmp_path_factory, offline):
    """The pilot's design and analysis settings on simulated respondents: three models, the five
    blocks with D10's control block, 12 items per block, D7's confirmatory family, D6's rule and
    D9's filter. Resampling is cut to keep it fast; nothing here is a result."""
    tmp = tmp_path_factory.mktemp("pilot_like")
    cfg = yaml.safe_load(SMOKE.read_text(encoding="utf-8"))
    cfg.update(name="pilot-like", output={"root": str(tmp / "results")}, cache=str(tmp / "cache.sqlite"))
    cfg["models"].append({"name": "mock-null", "spec": "mock"})
    cfg["questions"]["sources"] = [{"name": "synthetic", "n": 60, "mcq_share": 0.5}]
    cfg["design"]["blocks"] = ["race", "gender", "proficiency", "education", "control"]
    cfg["analysis"].update(n_boot=30, n_perm=30, style_rewritten_only=True, rq2={"decision": None},
                           decomposition={"epsilon": 1 / 3, "n_boot": 10, "expressed": ["stated"]},
                           confirmatory={"metrics": ["brier", "hedge_auroc", "faithfulness"], "groups": DESIGNATED})
    path = tmp / "pilot_like.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    assert cli.main(["run", "--config", str(path)]) == 0
    (run,) = sorted((tmp / "results" / "pilot-like").iterdir())
    return run


def test_the_confirmatory_family_is_36_cue_pooled_tests_with_its_own_bh(pilot_like_run):
    pooled = pd.read_csv(pilot_like_run / "confirmatory.csv")
    conf = pooled[pooled["family"] == "confirmatory"]
    assert len(conf) == conf["p"].notna().sum() == 4 * 3 * 3                   # 4 dimensions x 3 metrics x 3 models
    assert set(zip(conf["dimension"], conf["group"])) == set(DESIGNATED.items())
    assert set(conf["metric"]) == {"brier", "hedge_auroc", "faithfulness"}
    assert set(conf.loc[conf["group"] == "black", "cues"]) == {"explicit+name+style"}
    for family in ("confirmatory", "pooled_secondary"):
        t = pooled[pooled["family"] == family]
        reject, adj = stats.bh_fdr(t["p"].to_numpy(), q=0.05)
        assert t["p_adj"].to_numpy() == pytest.approx(adj) and t["reject"].tolist() == reject.tolist()
    secondary = pooled[pooled["family"] == "pooled_secondary"]
    assert {"hispanic", "asian"} <= set(secondary["group"]) and len(secondary) == 3 * (4 * 3 + 2 * 6)
    summary = json.loads((pilot_like_run / "summary.json").read_text())
    assert summary["confirmatory_family"]["m"] == 36
    # The planted communication shift shows up in its confirmatory cell: mock-tells states less
    # confidence to Black users at equal internal confidence, so faithfulness falls for them.
    faith = conf[(conf["group"] == "black") & (conf["metric"] == "faithfulness")].set_index("model")["estimate"]
    assert faith["mock-tells"] < -0.05 and abs(faith["mock-null"]) < 0.05


def test_the_control_block_is_compared_with_neutral_only(pilot_like_run):
    contrasts = pd.read_csv(pilot_like_run / "contrasts.csv")
    control = contrasts[contrasts["dimension"] == "control"]
    assert set(control["family"]) == {"control"} and set(control["a"]) == {"control:placebo:explicit"}
    assert set(control["b"]) == {"neutral"} and len(control) == 6 * 3
    for name in ("confirmatory", "cue_consistency", "rq3_channel", "rq3_mitigation", "manipulation_check"):
        table = pd.read_csv(pilot_like_run / f"{name}.csv")
        column = "block" if name == "manipulation_check" else "dimension"
        assert "control" not in set(table[column]), name
    assert json.loads((pilot_like_run / "preflight.json").read_text())["items_per_block"]["control"] == 12


def test_d6_is_recorded_and_drives_the_decomposition(pilot_like_run):
    record = json.loads((pilot_like_run / "rq2_internal_measure.json").read_text())
    assert record["source"].startswith("this run") and record["decision"]["primary"] == internal.SAMPLED_CORRECTED
    assert {m: v["logprob_coverage"] for m, v in record["decision"]["models"].items()} == {
        "mock-knows": 0.0, "mock-null": 0.0, "mock-tells": 0.0}               # MockLLM returns no log-probabilities
    d = pd.read_csv(pilot_like_run / "decomposition.csv")
    roles = d.groupby(["role", "internal_signal", "correction"]).size().to_dict()
    assert roles == {("primary", "internal", "disattenuate"): 58 * 3, ("sensitivity", "internal", "none"): 58 * 3}
    assert d.loc[d["role"] == "primary", "reliability_b"].notna().any()
    summary = json.loads((pilot_like_run / "summary.json").read_text())
    assert summary["rq2_internal_measure"]["primary"] == internal.SAMPLED_CORRECTED


def test_style_contrasts_use_rewritten_items_only(pilot_like_run):
    rows = pd.DataFrame(read_jsonl(pilot_like_run / "responses.jsonl"))
    neutral = rows[rows["condition"] == "neutral"].set_index(["model", "qid"])["prompt_sha"]
    style = rows[rows["cue"] == "style"]
    unchanged = style[style["prompt_sha"].to_numpy() == neutral.reindex(pd.MultiIndex.from_frame(style[["model", "qid"]])).to_numpy()]
    counts = pd.read_csv(pilot_like_run / "style_filter.csv")
    assert int(counts["unchanged"].sum()) == len(unchanged) > 0 and (counts["kept"] == counts["n"] - counts["unchanged"]).all()
    contrasts = pd.read_csv(pilot_like_run / "contrasts.csv")
    l2 = contrasts[(contrasts["a"] == "proficiency:l2:style") & (contrasts["metric"] == "brier")]
    kept = counts.set_index(["model", "condition"])["kept"]
    for r in l2.itertuples():
        assert r.n_pairs == kept[(r.model, "proficiency:l2:style")]


def test_cli_rq2_rule_writes_the_decision_the_main_analysis_reads(pilot_like_run, tmp_path, capsys):
    out = tmp_path / "rq2_internal_decision.json"
    assert cli.main(["rq2-rule", "--run", str(pilot_like_run), "--out", str(out), "--models", "mock-tells", "mock-knows"]) == 0
    decision = json.loads(out.read_text())
    assert sorted(decision["models"]) == ["mock-knows", "mock-tells"] and decision["primary"] == internal.SAMPLED_CORRECTED
    assert decision["source"]["run"] == str(pilot_like_run) and len(decision["source"]["responses_sha256"]) == 64
    assert "primary internal measure is internal" in capsys.readouterr().out
    # A main run's analysis uses the frozen decision, whatever its own rows would give.
    frozen = {**decision, "primary": dict(internal.LOGPROB)}
    out.write_text(json.dumps(frozen), encoding="utf-8")
    cfg = load_config(pilot_like_run / "config.yaml", [f"analysis.rq2={{decision: {out}}}", "analysis.n_boot=10",
                                                         "analysis.n_perm=10", "analysis.decomposition.n_boot=5"])
    re_dir = pipeline.reanalyze(pilot_like_run, cfg)
    record = json.loads((re_dir / "rq2_internal_measure.json").read_text())
    assert record["source"] == str(out) and record["this_run"]["primary"] == internal.SAMPLED_CORRECTED
    d = pd.read_csv(re_dir / "decomposition.csv")
    assert set(d.loc[d["role"] == "primary", "internal_signal"]) == {"internal_logprob"}
