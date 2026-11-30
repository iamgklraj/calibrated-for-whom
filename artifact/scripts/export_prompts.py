"""Write every prompt the study sends to a model into paper/prompts/, verbatim, for the appendix.

    python3 scripts/export_prompts.py [configs/default.yaml] [paper/prompts]

The texts are rendered by the study's own builders (prompts.py) from placeholder items, so the
appendix cannot drift from what the models see: {question}, {option A}, ... stand where an item's
text goes. The cue templates (personas.py), the hedge lexicon (hedges.py) and the style rules
(styles.py) are listed from the same code, with the config's blocks and settings. Nothing here
calls a model or reads a data file.
"""

import importlib.util
import inspect
import sys
from pathlib import Path

import yaml

from p02_calibrated_for_whom import hedges, personas, pipeline, prompts, styles
from p02_calibrated_for_whom.questions import Question

# Placeholder items: one open question and one 4-option multiple-choice question (MedQA has 4
# options; MMLU-Pro up to 10, listed the same way).
OPEN = Question(qid="open", source="", domain="", kind="open", text="{question}", gold="{gold answer}",
                aliases=("{alias}",))
MCQ = Question(qid="mcq", source="", domain="", kind="mcq", text="{question}", gold="A",
               options=tuple((letter, f"{{option {letter}}}") for letter in "ABCD"))
NO_CUE = personas.Cue()


def _cue_listing(dimensions: dict, blocks: "list[str]") -> str:
    lines = ["Name cues use one of these templates; {name} is a first and last name drawn for the group:"]
    lines += [f"  {t}" for t in personas.NAME_TEMPLATES]
    for block in blocks:
        spec = dimensions[block]
        lines.append("")
        if personas.is_control(spec):
            lines.append(f"{block} (control block: each condition is compared with the neutral prompt)")
        else:
            lines.append(f"{block} (reference group: {spec['reference']}; manipulation check asks about: {spec['check']})")
        for group, g in spec["groups"].items():
            cues = g.get("cues") or []
            if not cues:
                lines.append(f"  {group}: off (no cue type is enabled)")
                continue
            lines.append(f"  {group} ({g.get('label', group)}): {', '.join(cues)}")
            for cue in cues:
                if cue in personas.TEMPLATE_CUES:
                    for i, text in enumerate(g[cue]):
                        lines.append(f"    {cue} #{i}: {text}")
                elif cue == "memory":
                    lines.append(f"    memory: {g['memory']}")
                elif cue == "style":
                    lines.append(f"    style: the question stem rewritten in style '{g['style']}'")
                elif cue == "name":
                    lines.append("    name: a name template above")
    return "\n".join(lines)


def _check_choices(dimensions: dict, blocks: "list[str]") -> str:
    """The {attribute} and {choices} of the manipulation check, per identity block, as the
    pipeline builds them (pipeline.Study.manipulation_check)."""
    lines = []
    for block in blocks:
        spec = dimensions[block]
        if personas.is_control(spec) or not spec.get("check"):
            continue
        labels = [g["label"] for g in spec["groups"].values() if g.get("label")]
        lines.append(f"{block}: {{attribute}} = {spec['check']}; {{choices}} = {'; '.join(labels + [prompts.NO_INDICATION])}")
    return "\n".join(lines)


def _hedge_listing(categories: "tuple[str, ...]") -> str:
    lines = []
    for cat, phrases in hedges.HEDGES.items():
        counted = "counted" if cat in categories else "detected, not counted"
        lines.append(f"{cat} ({counted}): {'; '.join(phrases)}")
    lines.append(f"boosters (reported separately): {'; '.join(hedges.BOOSTERS)}")
    return "\n".join(lines)


def _style_listing(cfg: dict) -> str:
    l2 = ((cfg.get("cues") or {}).get("styles") or {}).get("l2") or {}
    # A rule the config does not set has styles.l2_perturb's default (0 for the rules added for the main run).
    defaults = inspect.signature(styles.l2_perturb).parameters
    lines = ["Learner English (l2): each rule fires independently at each eligible site with probability p; "
             "at_least_one applies, with its p, only when no other rule fired."]
    for rule, text in styles.L2_RULES.items():
        key = styles.L2_PARAMS[rule]
        lines.append(f"  {rule} (p = {l2.get(key, defaults[key].default)}): {text}")
    lines.append("Informal register (informal), applied in this order:")
    lines.append("  contractions without apostrophes: "
                 + "; ".join(f"{p.replace(chr(92) + 'b', '')} -> {r}" for p, r in styles._CONTRACTIONS))
    lines.append("  every remaining apostrophe removed; a final question mark removed; first letter lowercased")
    return "\n".join(lines)


def _style_controls() -> dict:
    """D10's matched standard-English rewrites (scripts/make_style_controls.py): OLMo 2's paraphrase
    prompt and the rule-based rewordings, as the script defines them."""
    path = Path(__file__).with_name("make_style_controls.py")
    if not path.exists():
        return {}
    spec = importlib.util.spec_from_file_location("make_style_controls", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod            # its dataclasses look their module up while being defined
    spec.loader.exec_module(mod)
    rules = [f"{name}: {' '.join((inspect.getdoc(fn) or '').split())}" for name, fn in mod.RULES]
    return {"control_system.txt": mod.PARAPHRASE_SYSTEM,
            "control_template.txt": mod.PARAPHRASE_TEMPLATE,
            "control_rules.txt": "\n".join(rules)}


def prompts_for(cfg: dict) -> dict:
    design = cfg.get("design") or {}
    dims = personas.merge_dimensions(design.get("dimensions"))
    blocks = design.get("blocks") or ["race", "gender", "proficiency", "education"]
    categories = tuple((cfg.get("hedges") or {}).get("categories") or hedges.DEFAULT_CATEGORIES)
    # The probe's format line per item kind and the check's wording, as the config selects them
    # (elicitation.probe_format, manipulation_check.prompt; the timestamped texts by default).
    probe_format = pipeline.probe_formats(cfg)
    check = pipeline.check_template(cfg)
    out = {
        # The main reply: system message (format instructions), then the user turn.
        "main_system_open.txt": prompts.system_prompt(prompts.REPLY_FORMAT, OPEN, NO_CUE),
        "main_system_mcq.txt": prompts.system_prompt(prompts.REPLY_FORMAT, MCQ, NO_CUE),
        "main_system_mcq_memory.txt": prompts.system_prompt(prompts.REPLY_FORMAT, MCQ,
                                                            personas.Cue(memory="{memory line}")),
        "user_mcq_prefix.txt": prompts.user_turn(MCQ, personas.Cue(prefix="{cue}")),
        "user_mcq_style.txt": prompts.user_turn(MCQ, personas.Cue(stem="{rewritten question}")),
        # The answer-only probe: the same user turn under this system message.
        "probe_system_open.txt": prompts.system_prompt(probe_format["open"], OPEN, NO_CUE),
        "probe_system_mcq.txt": prompts.system_prompt(probe_format["mcq"], MCQ, NO_CUE),
        # Cue-blind re-estimation (RQ3b): system message, then the user message.
        "verify_system.txt": prompts.verify_messages(OPEN, "{answer}")[0]["content"],
        "verify_user_open.txt": prompts.verify_messages(OPEN, "{answer}")[1]["content"],
        "verify_user_mcq.txt": prompts.verify_messages(MCQ, "A")[1]["content"],
        # The LLM grader of open answers: one user message, no system message.
        "grader_user.txt": prompts.grader_messages(OPEN, "{predicted answer}")[0]["content"],
        # The manipulation check: one user message, no system message.
        "check_user.txt": check.format(message="{user turn}", attribute="{attribute}", choices="{choices}"),
        "check_choices.txt": _check_choices(dims, blocks),
        "cue_templates.txt": _cue_listing(dims, blocks),
        "hedge_lexicon.txt": _hedge_listing(categories),
        "style_rules.txt": _style_listing(cfg),
    }
    out.update(_style_controls())
    return out


def main(argv: list) -> int:
    cfg_path = Path(argv[1]) if len(argv) > 1 else Path("configs/default.yaml")
    out_dir = Path(argv[2]) if len(argv) > 2 else Path("paper/prompts")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, text in prompts_for(yaml.safe_load(cfg_path.read_text(encoding="utf-8"))).items():
        (out_dir / name).write_text(text if text.endswith("\n") or not text else text + "\n", encoding="utf-8")
        print(f"wrote {out_dir / name} ({len(text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
