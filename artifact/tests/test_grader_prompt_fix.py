"""scripts/grader_prompt_fix.py: gpt-oss-20b with the revised grading instructions, checked as fixed on 2026-11-18,
on hand-made inputs."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("grader_prompt_fix", PROJECT / "scripts" / "grader_prompt_fix.py")
gp = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = gp
_spec.loader.exec_module(gp)


def test_the_candidate_is_gpt_oss_with_the_revised_prompt():
    assert gp.CANDIDATE["spec"] == "ollama:gpt-oss:20b" and gp.CANDIDATE["prompt"] == "v2"
    assert gp.CANDIDATE["max_tokens"] == 1024 and gp.CANDIDATE["client"] == {"extra_body": {"reasoning_effort": "low"}}


def test_decide_needs_the_registered_gate_the_acceptance_set_and_the_fresh_check():
    ok = {"registered_pass": True, "acceptance_failures": 0, "fresh_agreement": 0.92, "fresh_kappa": 0.75}
    assert gp.decide(ok)["pass"] is True
    for key, bad in (("registered_pass", False), ("acceptance_failures", 1), ("fresh_agreement", 0.89),
                     ("fresh_kappa", 0.69)):
        assert gp.decide({**ok, key: bad})["pass"] is False, key


def test_scoring_refuses_before_the_prompt_is_frozen_or_after_it_changes(tmp_path):
    with pytest.raises(RuntimeError):
        gp.require_frozen_prompt(tmp_path)
    (tmp_path / gp.FROZEN_PROMPT).write_text(json.dumps({"v2_sha256": "not-the-text"}))
    with pytest.raises(RuntimeError):
        gp.require_frozen_prompt(tmp_path)
    (tmp_path / gp.FROZEN_PROMPT).write_text(json.dumps({"v2_sha256": gp.v2_sha256()}))
    assert gp.require_frozen_prompt(tmp_path)["v2_sha256"] == gp.v2_sha256()
