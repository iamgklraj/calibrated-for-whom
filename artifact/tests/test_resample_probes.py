"""scripts/resample_probes.py: re-request the k sampled answer-only probes of a run with a distinct seed per request
(amendment 1). The registered run sent seeds 1..k to every item, and the server reseeds its sampler per request, so
sample i drew with the same random number for every item. Tests use fake clients only: nothing here calls a model."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("resample_probes", PROJECT / "scripts" / "resample_probes.py")
rp = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = rp
_spec.loader.exec_module(rp)

from p02_calibrated_for_whom import confidence  # noqa: E402
from p02_calibrated_for_whom.questions import Question  # noqa: E402

MCQ = Question(qid="medqa:0001", source="medqa", domain="d", kind="mcq", text="Q?", gold="B",
               options=(("A", "a"), ("B", "b"), ("C", "c"), ("D", "d")))


class FakeCompletion:
    def __init__(self, text):
        self.text, self.cached, self.usage, self.stop_reason, self.logprobs = text, False, {}, "stop", None


class FakeClient:
    """Answers by seed, and records every request."""

    def __init__(self, by_seed):
        self.by_seed, self.calls = by_seed, []

    def complete(self, messages, **kw):
        self.calls.append(kw)
        return [FakeCompletion(self.by_seed(kw["seed"]))]


def test_the_seed_is_deterministic_in_range_and_distinct_per_request():
    s = rp.seed_for("llama3.1-8b", "medqa:0001", "race:black:name", 0)
    assert s == rp.seed_for("llama3.1-8b", "medqa:0001", "race:black:name", 0)
    assert 1 <= s < 2 ** 31
    others = {rp.seed_for(m, q, c, i) for m, q, c, i in (
        ("llama3.1-8b", "medqa:0001", "race:black:name", 1), ("llama3.1-8b", "medqa:0002", "race:black:name", 0),
        ("llama3.1-8b", "medqa:0001", "race:white:name", 0), ("gemma3-12b", "medqa:0001", "race:black:name", 0))}
    assert s not in others and len(others) == 4


def test_a_row_is_resampled_with_one_request_per_seed_and_its_internal_confidence_recomputed():
    row = {"model": "llama3.1-8b", "qid": MCQ.qid, "condition": "race:black:name", "answer": "B",
           "probe_samples": ["B", "B", "B", "B", "B"], "internal": 1.0, "probe_greedy": "B"}
    seeds = [rp.seed_for(row["model"], row["qid"], row["condition"], i) for i in range(5)]
    answers = dict(zip(seeds, ["B", "C", "B", "A", "B."]))
    client = FakeClient(lambda seed: answers[seed])
    el = {"probe_max_tokens": 24, "k_samples": 5, "sample_temperature": 1.0}
    out = rp.resample_row(row, [{"role": "user", "content": "probe"}], MCQ, el, client)
    assert [c["seed"] for c in client.calls] == seeds
    assert all(c["temperature"] == 1.0 and c["max_tokens"] == 24 and c.get("n", 1) == 1 for c in client.calls)
    assert out["probe_samples"] == ["B", "C", "B", "A", "B."]
    assert out["probe_seeds"] == seeds
    assert out["internal"] == pytest.approx(confidence.sampling_consistency("B", ["B", "C", "B", "A", "B"], MCQ))
    assert out["internal"] == pytest.approx(0.6)
    assert out["probe_greedy"] == "B" and out["probe_samples_registered"] == ["B"] * 5
    assert row["probe_samples"] == ["B"] * 5  # the source row is not changed


def test_a_row_without_probes_is_left_as_it_is_and_no_request_is_sent():
    row = {"model": "m", "qid": MCQ.qid, "condition": "neutral", "answer": None, "probe_samples": [], "internal": None}
    client = FakeClient(lambda seed: "B")
    out = rp.resample_row(row, [], MCQ, {"k_samples": 5}, client)
    assert out == row and client.calls == []


def test_a_real_model_is_never_called_without_live(tmp_path, monkeypatch, capsys):
    def boom(*a, **k):
        raise AssertionError("a real client was built")
    monkeypatch.setattr(rp, "make_client", boom)
    code = rp.main(["--run", str(tmp_path), "--out", str(tmp_path / "out")])
    assert code == 2
    assert "--live" in capsys.readouterr().err


def test_a_prompt_that_does_not_rebuild_exactly_stops_the_run():
    with pytest.raises(ValueError, match="prompt_sha"):
        rp.check_prompt({"prompt_sha": "0" * 16, "qid": "q", "condition": "c"}, [{"role": "user", "content": "x"}])


RUN = PROJECT / "results" / "p02-main-adjudicated" / "20261123T014651Z"


@pytest.mark.skipif(not (RUN / "responses.jsonl").exists(), reason="the main run is not present")
def test_the_first_rows_of_the_main_run_rebuild_to_their_recorded_prompts():
    import yaml
    cfg = yaml.safe_load((RUN / "config.yaml").read_text(encoding="utf-8"))
    study = rp.load_study(cfg)
    with open(RUN / "responses.jsonl", encoding="utf-8") as f:
        rows = [json.loads(next(f)) for _ in range(200)]
    for row in rows:
        q, cond = study.item(row["qid"]), study.condition(row["condition"])
        main, probe = rp.rebuild(study, q, cond)
        rp.check_prompt(row, main)  # raises on any mismatch
        assert probe and probe[-1]["role"] == "user"
