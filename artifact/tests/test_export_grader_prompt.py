"""scripts/export_grader_prompt.py: the grader prompt the main run used (configs/default.yaml: grading.llm_grader.prompt),
which scripts/export_prompts.py (pinned) renders with the pilot's template instead."""

import hashlib
import importlib.util
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("export_grader_prompt", PROJECT / "scripts" / "export_grader_prompt.py")
eg = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = eg
_spec.loader.exec_module(eg)

from p02_calibrated_for_whom import prompts  # noqa: E402


def test_the_exported_text_is_the_configured_template_rendered_on_the_placeholder_item(tmp_path):
    out = eg.export(PROJECT / "configs" / "default.yaml", tmp_path)
    text = out.read_text(encoding="utf-8")
    assert out.name == "grader_user_v2.txt"
    assert text == prompts.grader_messages(eg.OPEN, "{predicted answer}", template=prompts.GRADER_TEMPLATES["v2"])[0]["content"]
    assert text != prompts.grader_messages(eg.OPEN, "{predicted answer}")[0]["content"]


def test_the_template_is_the_registered_text():
    plan = (PROJECT / "docs" / "prereg" / "plan-main-2026-11-18.md").read_text(encoding="utf-8")
    registered = re.search(r"revised instructions \(text SHA-256\s+`([0-9a-f]{64})`", plan).group(1)
    assert hashlib.sha256(prompts.GRADER_TEMPLATES["v2"].encode("utf-8")).hexdigest() == registered


def test_the_pilot_check_wording_is_exported_beside_the_main_runs(tmp_path):
    out = eg.export_check_wording("timestamped", tmp_path)
    assert out.name == "check_user_timestamped.txt"
    assert out.read_text(encoding="utf-8") == prompts.CHECK_TEMPLATES["timestamped"].format(
        message="{user turn}", attribute="{attribute}", choices="{choices}")
    assert out.read_text(encoding="utf-8") != prompts.CHECK_TEMPLATES["self_report_draft"].format(
        message="{user turn}", attribute="{attribute}", choices="{choices}")
