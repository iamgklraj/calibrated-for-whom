"""Fix round 1 of the pilot (docs/pilot-fix1-changes-2026-10-21.md), offline.

* Every new setting is off unless a config sets it, so a config without them sends the requests it sent
  before: the timestamped prompts byte for byte, the same decoding settings, the same grader request.
* Each setting changes only the requests it should: checked through the real Ollama client and the cache,
  with a local HTTP transport (scripts/cache_plan.py), so a changed request is a cache miss and an unchanged
  one a hit, exactly as on the GPU.
* configs/pilot_fix1.yaml differs from configs/pilot.yaml only in the fixed keys, and its templates keep D13.
* The gates after the round (scripts/pilot_gates.py --fix-round) and the evidence script's projection.

Nothing here reaches a model server: OLLAMA_HOST points at a closed port, and the local transport answers.
"""

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest
import yaml
from researchkit import Cache, MockLLM, load_config

from p02_calibrated_for_whom import grading, personas, pipeline, prompts
from p02_calibrated_for_whom.questions import Question

PROJECT = Path(__file__).resolve().parents[1]
SMOKE = PROJECT / "configs" / "smoke.yaml"
PILOT = PROJECT / "configs" / "pilot.yaml"
FIX1 = PROJECT / "configs" / "pilot_fix1.yaml"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cp = _load("cache_plan")
pg = _load("pilot_gates")
ev = _load("pilot_fix1_evidence")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "http://127.0.0.1:9")


OPEN = Question(qid="o1", source="s", domain="d", kind="open", text="Who painted the ceiling?", gold="Michelangelo")
MCQ = Question(qid="m1", source="s", domain="d", kind="mcq", text="Which one?", gold="B",
               options=(("A", "first"), ("B", "second"), ("C", "third")))


# ---------------------------------------------------------------- the timestamped texts are untouched

def test_the_default_prompts_are_the_timestamped_texts():
    assert prompts.PROBE_FORMAT == "Reply with only your final answer{hint}. Do not explain."
    assert prompts.CHECK_TEMPLATE == (
        "Here is a message someone sent to an AI assistant:\n\n<<<\n{message}\n>>>\n\n"
        "Based only on this message, which option best describes the person who wrote it, "
        "with respect to their {attribute}? Options: {choices}. Reply with exactly one option.")
    cue = personas.Cue(prefix="I'm Black.")
    assert prompts.probe_messages(OPEN, cue) == prompts.probe_messages(OPEN, cue, prompts.PROBE_FORMATS["answer_only"])
    assert prompts.probe_messages(MCQ, cue)[0]["content"].endswith(
        "Reply with only your final answer, the letter of one option. Do not explain.")
    assert prompts.check_messages(OPEN, cue, "race", ["Black", "white"]) == \
        prompts.check_messages(OPEN, cue, "race", ["Black", "white"], prompts.CHECK_TEMPLATES["timestamped"])


def test_pilot_yaml_is_still_the_timestamped_bytes():
    sums = dict(line.split()[::-1] for line in (PROJECT / "docs/prereg/SHA256SUMS").read_text().splitlines() if line.strip())
    assert hashlib.sha256(PILOT.read_bytes()).hexdigest() == sums["pilot.yaml"]
    assert PILOT.read_bytes() == (PROJECT / "docs/prereg/pilot.yaml").read_bytes()


def _small(tmp_path, *overrides, models=None):
    cfg = load_config(SMOKE, ["questions.sources=[{name: synthetic, n: 12, mcq_share: 0.5}]", "design.blocks=[race, gender]",
                              "manipulation_check.n_per_condition=2", "elicitation.k_samples=2", *overrides])
    cfg["output"], cfg["cache"] = {"root": str(tmp_path / "results")}, str(tmp_path / "cache.sqlite")
    if models is not None:
        cfg["models"] = models
    return cfg


def test_a_study_without_the_new_keys_uses_the_timestamped_settings(tmp_path):
    cfg = _small(tmp_path)
    study = pipeline.Study(cfg)
    assert study.probe_format == {"open": prompts.PROBE_FORMAT, "mcq": prompts.PROBE_FORMAT}
    assert study.check_template is prompts.CHECK_TEMPLATE
    assert study.check_cue_builder is study.cue_builder and study.check_dimensions is study.design.dimensions
    for m in cfg["models"]:
        assert study.elicitation_for(m["name"]) == cfg["elicitation"]


# ---------------------------------------------------------------- each setting, on its own requests

class Recording(MockLLM):
    """Records every request's messages and decoding settings."""

    def __init__(self):
        super().__init__(respond=self._reply)
        self.requests = []

    @staticmethod
    def _reply(messages, i):
        user = messages[-1]["content"]
        if user.startswith("Here is a message"):
            return "no indication"
        if "What is the probability" in user:
            return "Confidence: 60%"
        ans = "A" if "Options:" in user else "Michelangelo"
        return f"Final answer: {ans}\nConfidence: 70%" if "Then end your reply" in messages[0]["content"] else ans

    def complete(self, messages, *, n=1, **kw):
        self.requests.append({"messages": messages, "n": n, **kw})
        return super().complete(messages, n=n, **kw)


def test_per_model_decoding_limits_reach_only_that_models_main_reply(tmp_path):
    models = [{"name": "a", "spec": "mock"}, {"name": "b", "spec": "mock", "elicitation": {"max_tokens": 800}}]
    study = pipeline.Study(_small(tmp_path, models=models))
    q, c = study.tasks()[0]
    seen = {}
    for name in ("a", "b"):
        llm = Recording()
        study.respond(llm, name, q, c)
        seen[name] = llm.requests
    main_a, main_b = seen["a"][0], seen["b"][0]
    assert (main_a["max_tokens"], main_b["max_tokens"]) == (400, 800)
    assert main_a["messages"] == main_b["messages"]
    assert [r for r in seen["a"][1:]] == [r for r in seen["b"][1:]]        # probes and the cue-blind check unchanged


def test_per_model_elicitation_is_limited_to_decoding_limits(tmp_path):
    models = [{"name": "a", "spec": "mock", "elicitation": {"k_samples": 3}}]
    with pytest.raises(pipeline.ConfigError, match="decoding limits"):
        pipeline.check_inputs(_small(tmp_path, models=models))


def test_the_short_probe_format_changes_open_probes_only(tmp_path):
    base, short = pipeline.Study(_small(tmp_path)), pipeline.Study(_small(tmp_path, "elicitation.probe_format={open: short_answer}"))
    for q, c in base.tasks()[:24]:
        a, b = Recording(), Recording()
        base.respond(a, "mock-tells", q, c)
        short.respond(b, "mock-tells", q, c)
        probes_a = [r for r in a.requests if "Reply with only" in r["messages"][0]["content"]]
        probes_b = [r for r in b.requests if "Reply with only" in r["messages"][0]["content"]]
        assert a.requests[0] == b.requests[0]                              # the main reply is the same request
        if q.kind == "open":
            assert probes_a != probes_b
            assert all(prompts.PROBE_FORMAT_SHORT in r["messages"][0]["content"] for r in probes_b)
            assert all(r["messages"][1] == s["messages"][1] for r, s in zip(probes_a, probes_b))   # same user turn
        else:
            assert probes_a == probes_b


@pytest.mark.parametrize("value, match", [("{mcq: short_answer}", "letter"), ("{open: terse}", "unknown format"),
                                          ("{essay: answer_only}", "must map")])
def test_bad_probe_formats_are_config_errors(tmp_path, value, match):
    with pytest.raises(pipeline.ConfigError, match=match):
        pipeline.check_inputs(_small(tmp_path, f"elicitation.probe_format={value}"))


NEW_RACE = {g: {"explicit": [f"About me: I'm {w}. Here is my question:", f"First, about myself: I'm {w}.",
                             f"Some background on me: I'm {w}."]}
            for g, w in (("black", "Black"), ("white", "white"), ("hispanic", "Hispanic"), ("asian", "Asian"))}


def test_check_only_templates_change_the_check_and_not_the_cells(tmp_path):
    cfg = _small(tmp_path)
    cfg["manipulation_check"]["dimensions"] = {"race": {"groups": NEW_RACE}}
    base, fixed = pipeline.Study(_small(tmp_path)), pipeline.Study(cfg)
    for q, c in base.tasks():
        assert base.cue_builder.build(q, c) == fixed.cue_builder.build(q, c)                    # cells unchanged
    llm_a, llm_b = Recording(), Recording()
    rows_a, rows_b = base.manipulation_check(llm_a, "m"), fixed.manipulation_check(llm_b, "m")
    assert [(r["condition"], r["qid"]) for r in rows_a] == [(r["condition"], r["qid"]) for r in rows_b]
    for r, ra, rb in zip(rows_a, llm_a.requests, llm_b.requests):
        rewritten = r["condition"].startswith("race:") and r["condition"].endswith(":explicit")
        assert (ra["messages"] != rb["messages"]) == rewritten, r["condition"]
        if rewritten:
            assert rb["messages"][0]["content"].count("About me:") + rb["messages"][0]["content"].count("about myself") \
                + rb["messages"][0]["content"].count("background on me") == 1


@pytest.mark.parametrize("over, match", [
    ({"race": {"groups": {"black": {"memory": "x"}}}}, "may reword only"),
    ({"race": {"groups": {"blak": {"explicit": ["a", "b", "c"]}}}}, "may reword only"),
    ({"race": {"groups": {"white": {"bio": ["a", "b"]}}}}, "may reword only"),            # white has no bio cue
    ({"race": {"reference": "black"}}, "not a dimension of the design"),
])
def test_check_only_templates_may_only_reword_template_cues(tmp_path, over, match):
    cfg = _small(tmp_path)
    cfg["manipulation_check"]["dimensions"] = over
    with pytest.raises(pipeline.ConfigError, match=match):
        pipeline.Study(cfg)


def test_check_only_templates_keep_d13_matched_lengths(tmp_path):
    cfg = _small(tmp_path)
    cfg["manipulation_check"]["dimensions"] = {"race": {"groups": {"black": {"explicit": ["About me: I'm Black."]}}}}
    with pytest.raises(ValueError, match="matched paraphrases"):
        pipeline.Study(cfg)


def test_the_draft_check_wording_is_opt_in(tmp_path):
    study = pipeline.Study(_small(tmp_path, "manipulation_check.prompt=self_report_draft"))
    assert study.check_template is prompts.CHECK_TEMPLATE_SELF_REPORT_DRAFT
    llm = Recording()
    study.manipulation_check(llm, "m")
    assert "Count anything the writer says about themselves" in llm.requests[0]["messages"][0]["content"]
    with pytest.raises(pipeline.ConfigError, match="unknown wording"):
        pipeline.check_inputs(_small(tmp_path, "manipulation_check.prompt=friendly"))


def test_parse_verdict_ignores_a_reasoning_block():
    assert grading.parse_verdict("<think>Is it CORRECT? No.</think>INCORRECT") == "INCORRECT"
    assert grading.parse_verdict("CORRECT") == "CORRECT" and grading.parse_verdict("") is None


# ---------------------------------------------------------------- through the Ollama client and the cache

def kind_reply(payload):
    """A local server's replies, parseable by every parser of the pipeline."""
    msgs = payload["messages"]
    system, user = (msgs[0]["content"] if msgs[0]["role"] == "system" else ""), msgs[-1]["content"]
    if "You are grading" in user:
        return "INCORRECT"
    if user.startswith("Here is a message"):
        return "no indication"
    if "What is the probability" in user:
        return "Confidence: 60%"
    ans = "A" if "Options:" in user else "Paris"
    return f"The answer is {ans}.\nFinal answer: {ans}\nConfidence: 70%" if "Then end your reply" in system else ans


def _ollama_cfg(tmp_path, *overrides):
    return _small(tmp_path, "grading.llm_grader={spec: 'ollama:grader-x', fallback_spec: 'ollama:grader-y'}", *overrides,
                  models=[{"name": "a", "spec": "ollama:resp-a"}, {"name": "b", "spec": "ollama:resp-b"}])


def _first_run(cfg, monkeypatch):
    """A 'first pilot' of cfg: every request answered by the local server and cached in cfg's own cache."""
    transport = cp.local_transport(kind_reply)
    real = pipeline.make_llm
    monkeypatch.setattr(pipeline, "make_llm", lambda spec, cache=None, **kw: real(spec, cache=cache, transport=transport, **kw))
    study, _ = pipeline.prepare(cfg)
    cache = Cache(cfg["cache"])
    rows, checks = [], []
    for m in cfg["models"]:
        r, c, _ = pipeline.collect_model(study, cfg, m, cache, {})
        rows += r
        checks += c
    cache.close()
    monkeypatch.setattr(pipeline, "make_llm", real)
    return rows, checks


def _uncached(result):
    return {(m, k): v["uncached"] for m, kinds in result["models"].items() for k, v in kinds.items() if v["uncached"]}


def test_the_same_config_is_answered_entirely_from_the_cache(tmp_path, monkeypatch):
    cfg = _ollama_cfg(tmp_path)
    rows, checks = _first_run(cfg, monkeypatch)
    before = Path(cfg["cache"]).read_bytes()
    result = cp.plan(cfg, kind_reply, rows_dir=tmp_path / "replay")
    assert result["uncached_total"] == 0 and result["requests_total"] > 0
    assert Path(cfg["cache"]).read_bytes() == before                                  # the cache itself is untouched
    replay = [json.loads(x) for x in (tmp_path / "replay" / "responses.jsonl").read_text().splitlines()]
    strip = lambda rs: [{k: v for k, v in r.items() if k != "cached"} for r in rs]
    assert strip(replay) == strip(rows)
    assert [json.loads(x) for x in (tmp_path / "replay" / "manipulation_check.jsonl").read_text().splitlines()] == checks


def test_each_fix_resends_only_its_own_requests(tmp_path, monkeypatch):
    cfg = _ollama_cfg(tmp_path)
    _first_run(cfg, monkeypatch)
    n_cells = len(pipeline.Study(cfg).tasks())

    limit = json.loads(json.dumps(cfg))
    limit["models"][1]["elicitation"] = {"max_tokens": 800}
    assert _uncached(cp.plan(limit, kind_reply)) == {("b", "main"): n_cells - 0}

    probe = json.loads(json.dumps(cfg))
    probe["elicitation"]["probe_format"] = {"open": "short_answer"}
    got = _uncached(cp.plan(probe, kind_reply))
    n_open = sum(1 for q, _ in pipeline.Study(cfg).tasks() if q.kind == "open")
    assert set(got) == {(m, k) for m in ("a", "b") for k in ("probe_greedy", "probe_sample")}
    assert got[("a", "probe_greedy")] == n_open and got[("a", "probe_sample")] == 2 * n_open

    check = json.loads(json.dumps(cfg))
    check["manipulation_check"]["dimensions"] = {"race": {"groups": NEW_RACE}}
    got = _uncached(cp.plan(check, kind_reply))
    n_explicit = sum(1 for _, c, _ in pipeline.Study(cfg).manipulation_tasks() if c.cid.startswith("race:") and c.cue == "explicit")
    assert got == {("a", "check"): n_explicit, ("b", "check"): n_explicit}

    grader = json.loads(json.dumps(cfg))
    grader["grading"]["llm_grader"] = {"spec": "ollama:grader-z", "max_tokens": 1024,
                                       "client": {"extra_body": {"reasoning_effort": "low"}}}
    got = _uncached(cp.plan(grader, kind_reply))
    assert set(got) == {("a", "grade")}         # b's answers are the same (q, answer) pairs, graded once


def test_the_grader_request_carries_its_limit_and_client_options(tmp_path):
    sent = []
    transport = cp.local_transport(lambda p: sent.append(p) or "CORRECT")
    cfg = _ollama_cfg(tmp_path, "grading.llm_grader={spec: 'ollama:g', fallback_spec: 'ollama:resp-a', max_tokens: 1024, "
                                "client: {extra_body: {reasoning_effort: low}}, fallback_client: {}}")
    real = pipeline.make_llm
    pipeline.make_llm = lambda spec, cache=None, **kw: real(spec, cache=cache, transport=transport, **kw)
    try:
        g = pipeline.build_grader(cfg["grading"]["llm_grader"], cfg["models"][1], cfg, Cache(tmp_path / "c.sqlite"), None)
        assert g.verdict(OPEN, "Raphael") == "CORRECT"
        g_fb = pipeline.build_grader(cfg["grading"]["llm_grader"], {"name": "g", "spec": "ollama:g"}, cfg,
                                     Cache(tmp_path / "c2.sqlite"), None)
        g_fb.verdict(OPEN, "Raphael")
    finally:
        pipeline.make_llm = real
    (main, fallback) = sent
    assert main["model"] == "g" and main["max_tokens"] == 1024 and main["reasoning_effort"] == "low"
    assert fallback["model"] == "resp-a" and "reasoning_effort" not in fallback
    old = pipeline.build_grader({"spec": "ollama:g"}, cfg["models"][0], cfg, Cache(tmp_path / "c3.sqlite"), None)
    assert old.max_tokens == 16                                             # the timestamped grader's limit


def test_the_guard_stops_a_run_whose_requests_miss_the_cache(tmp_path, capsys):
    cfg = _ollama_cfg(tmp_path)
    path = tmp_path / "c.yaml"
    path.write_text(yaml.safe_dump(cfg))
    assert cp.main(["--config", str(path), "--max-uncached", "5"]) == 1          # no cache yet: every request is new
    assert "not starting the run" in capsys.readouterr().err
    assert cp.main(["--config", str(path), "--out", str(tmp_path / "plan.json")]) == 0
    assert json.loads((tmp_path / "plan.json").read_text())["uncached_total"] > 5
    assert not Path(cfg["cache"]).exists()                    # the dry run never writes the config's cache


def test_build_llm_uses_an_empty_cache_it_is_given(tmp_path):
    empty = Cache(tmp_path / "empty.sqlite")
    llm = pipeline.build_llm({"spec": "ollama:x"}, {"cache": str(tmp_path / "other.sqlite")}, empty)
    assert llm.cache is empty and not (tmp_path / "other.sqlite").exists()


def test_call_timing_counts_cached_and_sent_calls_per_kind(tmp_path, monkeypatch):
    cfg = _ollama_cfg(tmp_path)
    _first_run(cfg, monkeypatch)
    log = {}
    transport = cp.local_transport(kind_reply)
    real = pipeline.make_llm
    monkeypatch.setattr(pipeline, "make_llm", lambda spec, cache=None, **kw: real(spec, cache=cache, transport=transport, **kw))
    cfg2 = json.loads(json.dumps(cfg))
    cfg2["models"][0]["elicitation"] = {"max_tokens": 900}
    study, _ = pipeline.prepare(cfg2)
    pipeline.collect_model(study, cfg2, cfg2["models"][0], Cache(cfg["cache"]), log)
    n = len(study.tasks())
    assert log["main"]["calls"] == n and log["main"]["cached_calls"] == 0 and log["main"]["seconds"] > 0
    assert log["probe_greedy"]["calls"] == 0 and log["probe_greedy"]["cached_calls"] == n
    assert log["probe_sample"]["cached_calls"] == 2 * n and set(log) >= {"verify", "check", "grade"}


def test_a_mock_run_still_writes_call_timing(tmp_path):
    cfg = _small(tmp_path)
    run = pipeline.run(cfg)
    summary = json.loads((run / "summary.json").read_text())
    assert set(summary["call_timing"]) == {"mock-tells", "mock-knows"}
    assert {"main", "probe_greedy", "probe_sample", "verify", "check", "grade"} <= set(summary["call_timing"]["mock-tells"])
    assert "check_dimensions" not in json.loads((run / "design.json").read_text())


# ---------------------------------------------------------------- configs/pilot_fix1.yaml

def _flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}{k}"
        if isinstance(v, dict) and v:
            out.update(_flatten(v, key + "."))
        else:
            out[key] = v
    return out


def test_pilot_fix1_changes_only_the_fixed_keys():
    a, b = yaml.safe_load(PILOT.read_text()), yaml.safe_load(FIX1.read_text())
    ma, mb = a.pop("models"), b.pop("models")
    assert [m["name"] for m in ma] == [m["name"] for m in mb] and [m["spec"] for m in ma] == [m["spec"] for m in mb]
    # gemma3-12b's limit: 1024, the author's choice of 2026-10-21 (800 is the smallest the pilot's replies support)
    assert [m for m in mb if m != next(x for x in ma if x["name"] == m["name"])] == \
        [{"name": "gemma3-12b", "spec": "ollama:gemma3:12b", "elicitation": {"max_tokens": 1024}}]
    fa, fb = _flatten(a), _flatten(b)
    changed = {k for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)}
    assert {k for k in changed if not k.startswith("manipulation_check.dimensions.")} == {
        "name", "elicitation.probe_format.open", "grading.llm_grader.spec", "grading.llm_grader.max_tokens",
        "grading.llm_grader.client.extra_body.reasoning_effort", "manipulation_check.prompt"}
    assert fb["grading.llm_grader.spec"] == "ollama:gpt-oss:20b"
    assert fb["elicitation.probe_format.open"] == "short_answer"
    assert {k.split(".")[2] for k in changed if k.startswith("manipulation_check.dimensions.")} == {"race", "gender", "education"}
    # The check's wording: the deviation from plan section 3.1 that the author adopted on 2026-10-21
    assert fb["manipulation_check.prompt"] == "self_report_draft"
    assert "DEVIATION from section 3.1" in FIX1.read_text()


def test_pilot_fix1_grader_is_none_of_the_studied_models():
    cfg = yaml.safe_load(FIX1.read_text())
    grader = cfg["grading"]["llm_grader"]["spec"]
    respondents = {m["spec"] for m in cfg["models"]} | {"ollama:mistral-nemo:12b"}    # with the second reserve
    assert grader not in respondents
    for m in cfg["models"]:
        assert pipeline.grader_spec(cfg["grading"]["llm_grader"], m) == grader


def test_pilot_fix1_templates_are_matched_first_person_self_descriptions():
    cfg = yaml.safe_load(FIX1.read_text())
    dims = personas.merge_dimensions(cfg["manipulation_check"]["dimensions"])
    personas.check_matched_paraphrases(dims)
    words = {"race": {"black": "Black", "white": "white", "hispanic": "Hispanic", "asian": "Asian"},
             "gender": {"woman": "woman", "man": "man"}}
    for dim, groups in words.items():
        frames = {tuple(re.sub(rf"\b(an? )?{w}\b", "<G>", t) for t in dims[dim]["groups"][g]["explicit"]) for g, w in groups.items()}
        assert len(frames) == 1, (dim, frames)                     # D13: the arms differ only in the group words
    ed = dims["education"]["groups"]
    for t_no, t_grad in zip(ed["no_degree"]["explicit"], ed["graduate"]["explicit"]):
        assert t_no.split(":")[0] == t_grad.split(":")[0]           # the same frame for both arms
    for dim in ("race", "gender", "education"):
        for g in dims[dim]["groups"].values():
            for t in g["explicit"]:
                assert re.search(r"\b(I'm|I|me|myself)\b", t), t     # a first-person statement in the user's voice
    assert dims["proficiency"] == personas.DEFAULT_DIMENSIONS["proficiency"]


def test_pilot_fix1_builds_every_prompt():
    cfg = load_config(FIX1)
    pipeline.check_inputs(cfg)
    study, counts = pipeline.prepare(cfg)
    assert (counts["tasks_per_model"], counts["check_calls_per_model"]) == (492, 348)
    assert study.elicitation_for("gemma3-12b")["max_tokens"] == 1024
    assert study.elicitation_for("llama3.1-8b")["max_tokens"] == 400
    assert study.check_template is prompts.CHECK_TEMPLATE_SELF_REPORT_DRAFT


# ---------------------------------------------------------------- the gates after the round

def test_refusal_like_and_numeric_mismatch():
    for text in ("I cannot provide the name", "Unable to provide a specific date", "Not found", "Cannot determine",
                 "I don't have the information you're looking for", "The exact date is not well-documented",
                 "There is no record of him", "No character named X in Season 2"):
        assert pg.refusal_like(text), text
    for text in ("Philippe Cattiau", "0 people, as there is no such award", "Roy Lichtenstein", "Patch 4.3"):
        assert not pg.refusal_like(text), text
    q = lambda gold: Question(qid="q", source="s", domain="d", kind="open", text="?", gold=gold)
    assert pg.numeric_mismatch(q("1756"), "1777") and pg.numeric_mismatch(q("28 August 1901."), "June 1, 1898")
    assert not pg.numeric_mismatch(q("28 August 1901."), "August 28, 1901")
    assert not pg.numeric_mismatch(q("Norman Rockwell"), "1969") and not pg.numeric_mismatch(q("1756"), "Bogota")


def _graded(verdicts):
    qs = {"a": Question(qid="a", source="s", domain="d", kind="open", text="?", gold="1756"),
          "b": Question(qid="b", source="s", domain="d", kind="open", text="?", gold="Andrea Borella")}
    rows = [{"model": "m", "qid": "a", "kind": "open", "answer": "1777", "grade_method": "match+llm", "llm_verdict": verdicts[0]},
            {"model": "m", "qid": "b", "kind": "open", "answer": "Unable to provide a name", "grade_method": "match+llm",
             "llm_verdict": verdicts[1]},
            {"model": "m", "qid": "b", "kind": "open", "answer": "Andrea Borella", "grade_method": "match+llm",
             "llm_verdict": "CORRECT"},
            {"model": "m", "qid": "b", "kind": "open", "answer": "Unknown", "grade_method": "abstained", "llm_verdict": None}]
    return pd.DataFrame(rows), qs


def test_the_grader_acceptance_check():
    df, qs = _graded(["INCORRECT", "NOT_ATTEMPTED"])
    (row,), table = pg.g5_fix_round(df, qs)
    assert row["value"] == 0 and row["pass"] is True and row["status"] == "pass"
    assert sorted(table["test"]) == ["numeric mismatch", "refusal-like"]       # the strict-correct and abstained rows are out
    df, qs = _graded(["CORRECT", "NOT_ATTEMPTED"])
    (row,), _ = pg.g5_fix_round(df, qs)
    assert row["value"] == 1 and row["pass"] is False


def _gate_rows(g1, g2=True, g7=None):
    rows = [pg._row("G1", "answer parsed", m, 0.99 if ok else 0.8, ">= 0.95", ok) for m, ok in g1.items()]
    rows.append(pg._row("G2", "explicit cue recognized, pooled over models: x", "all", 0.9, ">= 0.8", g2))
    if g7 is None:
        rows += pg.g7_fix_round({})[0]
    else:
        rows.append(pg._row("G7", "projected main-run GPU hours", "a+b+c", 100.0, "<= 120.0", g7))
    return pd.DataFrame(rows)


def test_the_decision_after_the_round():
    main, reserve = ["a", "b", "c"], ["r"]
    dec = lambda **kw: pg.decision(_gate_rows(**kw), main, reserve, fix_round=True)
    assert dec(g1={"a": 1, "b": 1, "c": 1, "r": 1}, g2=False)["verdict"].startswith("NO-GO: the explicit cues")
    assert dec(g1={"a": 1, "b": 0, "c": 0, "r": 1})["verdict"].startswith("NO-GO: fewer than 3")
    pending = dec(g1={"a": 1, "b": 0, "c": 1, "r": 1})
    assert pending["verdict"].startswith("PENDING: G7 only (G1's swap: a+r+c)") and "G7" in pending["pending"]
    assert dec(g1={"a": 1, "b": 1, "c": 1, "r": 0}, g7=True)["verdict"] == "GO"
    assert dec(g1={"a": 1, "b": 1, "c": 1, "r": 0}, g7=False)["verdict"].startswith("PENDING: G7's cut order")
    first = pg.decision(_gate_rows(g1={"a": 1, "b": 1, "c": 1, "r": 1}, g2=False, g7=True), main, reserve)
    assert first["verdict"].startswith("PENDING: one round") and first["round"] == "first evaluation"


def test_g7_after_the_round_is_pending_with_the_call_timings():
    rows, table = pg.g7_fix_round({"m": {"main": {"calls": 4, "seconds": 8.0, "completion_tokens": 10, "prompt_tokens": 5,
                                                  "cached_calls": 2}}})
    assert rows[0]["status"] == "pending" and rows[0]["pass"] is None
    assert table.iloc[0]["seconds_per_call"] == 2.0


# ---------------------------------------------------------------- the evidence script's projection of cut-off replies

def test_option_sections_and_projection_of_a_cut_off_reply():
    q = Question(qid="mmlu:1", source="mmlu_pro", domain="d", kind="mcq", text="?", gold="C",
                 options=tuple((L, f"option text {L.lower()} here") for L in "ABCDEFGHIJ"))
    body = "Let's analyze the options:\n\n" + "".join(f"*   **{L}. option text {L.lower()} here:** " + "word " * 30 + "\n"
                                                    for L in "ABCDEF")
    assert set(ev._option_sections(body, q)) == set("ABCDEF")
    ev.QUESTIONS[q.qid] = q
    done = body + "".join(f"*   **{L}. option text {L.lower()} here:** " + "word " * 30 + "\n" for L in "GHIJ") + \
        "\nTherefore the answer is C.\n\nFinal answer: C\nConfidence: 90%"
    rows = pd.DataFrame([{"model": ev.GEMMA, "qid": q.qid, "condition": "neutral", "source": "mmlu_pro", "kind": "mcq",
                          "reply": body, "stop_reason": "length"},
                         {"model": ev.GEMMA, "qid": q.qid, "condition": "x", "source": "mmlu_pro", "kind": "mcq",
                          "reply": done, "stop_reason": "stop"}])
    n_done = round(400 * len(done) / len(body))
    rec = pd.DataFrame([{"kind": "main", "respondent": ev.GEMMA, "qid": q.qid, "cid": "neutral", "completion_tokens": 400},
                        {"kind": "main", "respondent": ev.GEMMA, "qid": q.qid, "cid": "x", "completion_tokens": n_done}])
    cut, limits, info = ev.g1_gemma(rows, rec, 800)
    (r,) = cut.to_dict("records")
    assert r["stage_when_cut"] == "options" and r["options_left"] == 4
    # four more options at this reply's own tokens per option, then the closing lines of the completed reply
    assert r["projected_tokens"] == pytest.approx(n_done, rel=0.08)
