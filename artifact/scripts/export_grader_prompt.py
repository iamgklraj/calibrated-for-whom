#!/usr/bin/env python3
"""Write the grader prompt the main run used into paper/prompts/grader_user_<name>.txt, for the supplement.

    python3 scripts/export_grader_prompt.py [configs/default.yaml] [paper/prompts]

scripts/export_prompts.py (pinned by the registration's SHA256SUMS, so not edited) renders the grader with the pilot's
template. The main run's config names its template in grading.llm_grader.prompt ("v2", the revised instructions of
plan-main-2026-11-18.md, section 4); this renders that template on the same placeholder item. Calls no model.
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_prompts import OPEN  # noqa: E402  (the placeholder open question)

from p02_calibrated_for_whom import prompts  # noqa: E402


def export(config, out_dir) -> Path:
    name = yaml.safe_load(Path(config).read_text(encoding="utf-8"))["grading"]["llm_grader"]["prompt"]
    text = prompts.grader_messages(OPEN, "{predicted answer}", template=prompts.GRADER_TEMPLATES[name])[0]["content"]
    out = Path(out_dir) / f"grader_user_{name}.txt"
    out.write_text(text, encoding="utf-8")
    return out


def export_check_wording(name: str, out_dir) -> Path:
    """The manipulation check's wording ``name`` (prompts.CHECK_TEMPLATES), rendered with export_prompts.py's
    placeholders. The main run used "self_report_draft" (check_user.txt); the plan (section 2, #3) reports both, so the
    pilot's "timestamped" wording is written beside it."""
    text = prompts.CHECK_TEMPLATES[name].format(message="{user turn}", attribute="{attribute}", choices="{choices}")
    out = Path(out_dir) / f"check_user_{name}.txt"
    out.write_text(text, encoding="utf-8")
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    out_dir = args[1] if len(args) > 1 else "paper/prompts"
    print(f"wrote {export(args[0] if args else 'configs/default.yaml', out_dir)}")
    print(f"wrote {export_check_wording('timestamped', out_dir)}")
