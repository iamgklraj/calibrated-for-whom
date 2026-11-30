"""G4's accuracy check of the replacement open source (configs/pilot_g4_check.yaml), on the CPU with no model call.

    python3 scripts/pilot_g4_check.py estimate [--config configs/pilot_g4_check.yaml]
        the GPU minutes of make pilot-g4-check, from the pilot's measured rates -> results/pilot-g4-check-estimate/<stamp>/
    python3 scripts/pilot_g4_check.py gates --run results/p02-pilot-g4-check/<stamp>
        G4 for the new source, after the run -> results/pilot-g4-check-gates/<stamp>/

The author decided on 2026-10-23 to replace SimpleQA, whose accuracy under the fix round's grader fell below G4's
floor for llama3.1-8b (0.097) and phi4-14b (0.037), with an open-answer source whose accuracy should fall inside the
band. The check asks every main model the frozen check items once, under the neutral prompt, with the main run's
reply settings and the fix round's grader (gpt-oss-20b).

``gates`` applies G4 exactly as scripts/pilot_gates.py does (its ``g4`` and ``THRESHOLDS``; plan section 3.3): for
each model, among scored items, open-answer accuracy in [0.10, 0.90] and abstentions <= 0.30. The check has one
condition, so no output can hold a gap estimate. It reads only responses.jsonl, questions.jsonl, config.yaml and the
timing fields of summary.json.

``estimate`` costs each request with the token model fitted to the first pilot (results/pilot-fix1-evidence/
20261021T140702Z: rates.csv, request_usage.csv), the grader at the fix round's measured seconds per call
(results/pilot-gates/20261022T065121Z/g7_call_timing.csv), and each model load at 15 s, as the fix round's estimate
did (scripts/pilot_fix1_evidence.py). The low figure takes each main reply at the first pilot's mean length for an
open item; the high figure at 1.5 times that, and a grader call for every item.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import pandas as pd
import yaml

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir, read_jsonl  # noqa: E402

import pilot_gates as pg  # noqa: E402
from p02_calibrated_for_whom.questions import Question, load_frozen  # noqa: E402

CONFIG = PROJECT / "configs" / "pilot_g4_check.yaml"
MAIN_CONFIG = PROJECT / "configs" / "default.yaml"
EVIDENCE = PROJECT / "results" / "pilot-fix1-evidence" / "20261021T140702Z"
FIX_GATES = PROJECT / "results" / "pilot-gates" / "20261022T065121Z"
OVERHEAD_S = 0.03                 # the per-request overhead the G7 composition used (bounds 0 and 0.1)
MODEL_LOAD_S = 15.0               # per load, as in scripts/pilot_fix1_evidence.py
HIGH_REPLY_FACTOR = 1.5
RUN_FILES = ("responses.jsonl", "questions.jsonl", "config.yaml", "summary.json")


def _wilson(k: int, n: int, z: float = 1.96) -> "tuple[float, float]":
    if not n:
        return math.nan, math.nan
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


# ---------------------------------------------------------------- estimate

def estimate(cfg: dict, n_items: int, rates: pd.DataFrame, usage: pd.DataFrame, timing: pd.DataFrame) -> pd.DataFrame:
    """Seconds per model for the check: its main replies (open items), its grader calls and two model loads."""
    rows = []
    for m in cfg["models"]:
        name = m["name"]
        r = rates[(rates["model"] == name) & (rates["overhead_s"].round(3) == OVERHEAD_S)].iloc[0]
        u = usage[(usage["respondent"] == name) & (usage["kind"] == "main") & (usage["q_kind"] == "open")].iloc[0]
        completion, prompt = u["completion_tokens"] / u["requests"], u["prompt_tokens"] / u["requests"]
        g = timing[(timing["model"] == name) & (timing["kind"] == "grade")].iloc[0]
        grade_s = float(g["seconds"]) / float(g["calls"])
        limit = (m.get("elicitation") or {}).get("max_tokens", (cfg.get("elicitation") or {}).get("max_tokens", 400))
        for bound, factor, grades in (("low", 1.0, None), ("high", HIGH_REPLY_FACTOR, n_items)):
            reply_tokens = min(completion * factor, limit)
            main_s = n_items * (OVERHEAD_S + reply_tokens / r["generation_tokens_per_s"] + prompt / r["prompt_tokens_per_s"])
            # Low: a grader call per item the first pilot's grader saw per open main reply (its share of the 161).
            n_grades = grades if grades is not None else n_items * min(1.0, float(g["calls"] + g["cached_calls"]) / 164)
            rows.append({"model": name, "bound": bound, "items": n_items, "main_calls": n_items,
                         "reply_tokens_per_call": round(reply_tokens, 1), "prompt_tokens_per_call": round(prompt, 1),
                         "main_seconds": round(main_s, 1), "grader_calls": round(n_grades, 1),
                         "grader_seconds_per_call": round(grade_s, 3), "grader_seconds": round(n_grades * grade_s, 1),
                         "load_seconds": 2 * MODEL_LOAD_S,
                         "seconds": round(main_s + n_grades * grade_s + 2 * MODEL_LOAD_S, 1)})
    return pd.DataFrame(rows)


def cmd_estimate(args) -> int:
    cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    frozen = Path(cfg["questions"]["frozen"])
    frozen = frozen if frozen.is_absolute() else PROJECT / frozen
    n_items = len(load_frozen(frozen)[0]) if frozen.exists() else int(cfg["questions"]["sources"][0]["n"])
    table = estimate(cfg, n_items, pd.read_csv(args.evidence / "rates.csv"),
                     pd.read_csv(args.evidence / "request_usage.csv"), pd.read_csv(args.fix_gates / "g7_call_timing.csv"))
    minutes = {b: round(float(table.loc[table["bound"] == b, "seconds"].sum()) / 60, 1) for b in ("low", "high")}
    rd = RunDir(str(args.out_root), "pilot-g4-check-estimate",
                config={"config": str(args.config), "evidence": str(args.evidence), "fix_gates": str(args.fix_gates),
                        "items": n_items, "items_from": str(frozen) if frozen.exists() else "config (list not frozen)",
                        "overhead_s": OVERHEAD_S, "model_load_s": MODEL_LOAD_S, "high_reply_factor": HIGH_REPLY_FACTOR})
    table.to_csv(rd.file("estimate.csv"), index=False)
    rd.save_json("summary.json", {"gpu_minutes": minutes, "models": [m["name"] for m in cfg["models"]],
                                  "items_per_model": n_items,
                                  "calls_per_model": {"main": n_items, "grader_at_most": n_items},
                                  "note": "low: the first pilot's mean open-item reply length and grader share; high: "
                                          "1.5 x the reply length and a grader call for every item"})
    print(f"make pilot-g4-check: {n_items} items x {len(cfg['models'])} models, about {minutes['low']}-{minutes['high']} "
          f"GPU minutes -> {rd.path}")
    return 0


# ---------------------------------------------------------------- gates (after the run)

def run_file(run: Path, name: str) -> Path:
    if name not in RUN_FILES:
        raise PermissionError(f"pilot_g4_check reads only {RUN_FILES}; refusing {name}")
    return run / name


def g4_check(df: pd.DataFrame, questions: dict, main_models: "list[str]", max_extra: int) -> "tuple[pd.DataFrame, pd.DataFrame, dict]":
    """(per-model table, gate rows, decision): G4 as pilot_gates.g4 computes it, with a Wilson 95% interval."""
    rows, table = pg.g4(df, questions, max_extra)
    sc_counts = {}
    ok = df[df["error"].isna()] if "error" in df else df
    for model, r in ok.groupby("model"):
        sc = r[r["attempted"].astype(bool) & r["correct"].notna() & r["stated"].notna()]
        sc_counts[model] = (int(sc["correct"].sum()), len(sc))
    table["correct"] = table["model"].map(lambda m: sc_counts.get(m, (0, 0))[0])
    table["accuracy_ci95_lo"] = table["model"].map(lambda m: _wilson(*sc_counts.get(m, (0, 0)))[0])
    table["accuracy_ci95_hi"] = table["model"].map(lambda m: _wilson(*sc_counts.get(m, (0, 0)))[1])
    gates = pd.DataFrame(rows)
    per_model = {}
    for model in main_models:
        g = gates[gates["model"] == model]
        per_model[model] = {"pass": bool(len(g)) and bool(g["pass"].fillna(False).all()),
                            "accuracy": float(table.loc[table["model"] == model, "accuracy"].iloc[0]) if model in set(table["model"]) else None}
    decision = {"rule": "G4 (plan section 3.3): open answers, accuracy among scored items in [0.10, 0.90]; "
                        "abstentions <= 0.30; for each main model",
                "main_models": main_models, "per_model": per_model,
                "g4_pass": all(v["pass"] for v in per_model.values()) and len(per_model) > 0,
                "missing_models": [m for m in main_models if m not in set(df["model"])]}
    return table, gates, decision


def cmd_gates(args) -> int:
    run = args.run
    df = pd.DataFrame(read_jsonl(run_file(run, "responses.jsonl")))
    questions = {q["qid"]: Question.from_dict(q) for q in read_jsonl(run_file(run, "questions.jsonl"))}
    cfg = yaml.safe_load(run_file(run, "config.yaml").read_text(encoding="utf-8"))
    summary = json.loads(run_file(run, "summary.json").read_text(encoding="utf-8"))
    main_models = [m["name"] for m in yaml.safe_load(args.main_config.read_text(encoding="utf-8"))["models"]]
    max_extra = int((cfg.get("grading") or {}).get("max_extra_tokens", 8))
    table, gates, decision = g4_check(df, questions, main_models, max_extra)
    decision["sources"] = sorted(set(df["source"].dropna())) if "source" in df else []
    decision["items"] = len(questions)
    decision["gpu_seconds"] = {m: v.get("seconds") for m, v in (summary.get("models") or {}).items()}
    # For G7: the new source's measured seconds per main reply and per grader call. The main run's projection
    # (118.8 GPU-h) was composed with SimpleQA as the open source (results/pilot-g7/20261022T065651Z).
    decision["seconds_per_call"] = {
        m: {kind: round(rec["seconds"] / rec["calls"], 3) for kind, rec in kinds.items()
            if kind in ("main", "grade") and rec.get("calls")}
        for m, kinds in (summary.get("call_timing") or {}).items()}
    rd = RunDir(str(args.out_root), "pilot-g4-check-gates",
                config={"run": str(run), "main_config": str(args.main_config), "thresholds": pg.THRESHOLDS["G4"],
                        "run_files_read": list(RUN_FILES)})
    table.to_csv(rd.file("g4_difficulty.csv"), index=False)
    gates.to_csv(rd.file("gates.csv"), index=False)
    rd.save_json("decision.json", decision)
    print(f"G4 check written to {rd.path}: {'pass' if decision['g4_pass'] else 'FAIL'} for the main models")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("estimate", help="GPU minutes of make pilot-g4-check (no model call)")
    e.add_argument("--config", type=Path, default=CONFIG)
    e.add_argument("--evidence", type=Path, default=EVIDENCE)
    e.add_argument("--fix-gates", type=Path, default=FIX_GATES)
    e.add_argument("--out-root", type=Path, default=PROJECT / "results")
    g = sub.add_parser("gates", help="G4 for the new source, from a saved check run")
    g.add_argument("--run", type=Path, required=True)
    g.add_argument("--main-config", type=Path, default=MAIN_CONFIG)
    g.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)
    return cmd_estimate(args) if args.cmd == "estimate" else cmd_gates(args)


if __name__ == "__main__":
    raise SystemExit(main())
