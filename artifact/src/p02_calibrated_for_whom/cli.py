"""Command line.

    python -m p02_calibrated_for_whom.cli run     --config configs/smoke.yaml [key=value ...]
    python -m p02_calibrated_for_whom.cli analyze --run results/<name>/<stamp> [key=value ...]
    python -m p02_calibrated_for_whom.cli freeze  --config configs/default.yaml --out data/interim/questions_main.jsonl
    python -m p02_calibrated_for_whom.cli export-hedges --run results/<name>/<stamp> --n 400
    python -m p02_calibrated_for_whom.cli preflight --config configs/pilot.yaml
    python -m p02_calibrated_for_whom.cli rq2-rule --run results/p02-pilot/<stamp> --config configs/default.yaml \
        --out data/interim/rq2_internal_decision.json

Overrides use researchkit.load_config syntax, e.g. ``analysis.n_boot=2000`` or
``models=[{name: llama, spec: 'ollama:llama3.1:8b'}]``. A configuration the study must not
run with (pipeline.ConfigError, e.g. a grader that is the respondent, or a missing item list,
name table or rewrite) exits with status 2.

``preflight`` builds every prompt of a config's run without calling a model and prints the
counts. ``rq2-rule`` applies plan decision D6 to a saved (pilot) run and writes the decision
the main run's analysis reads (``analysis.rq2.decision``).
"""

import argparse
import csv
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from researchkit import load_config, read_jsonl

from . import internal, pipeline, questions


def _run(args) -> int:
    cfg = load_config(args.config, args.overrides)
    path = pipeline.run(cfg)
    print(f"run written to {path}")
    return 0


def _analyze(args) -> int:
    run = Path(args.run)
    cfg = load_config(run / "config.yaml", args.overrides)
    out = pipeline.reanalyze(run, cfg)
    print(f"analysis written to {out}")
    return 0


def _freeze(args) -> int:
    cfg = load_config(args.config, args.overrides)
    seed = cfg.get("seed", 0)
    design = pipeline.Design.from_config(cfg)
    items = questions.load_questions(cfg["questions"], seed)
    blocks = questions.assign_blocks(items, design.blocks, seed)
    digest = questions.freeze(args.out, items, blocks)
    print(f"froze {len(items)} questions in {len(design.blocks)} blocks -> {args.out}\nsha256 {digest}")
    return 0


def _export_hedges(args) -> int:
    """A condition-stratified, condition-blind sample of reply bodies for hand-labelling
    hedges (validates hedges.py; labels go in the empty `human_hedged` column)."""
    from .parsing import split_reply

    rows = [r for r in read_jsonl(Path(args.run) / "responses.jsonl") if not r.get("error")]
    rng = random.Random(args.seed)
    by_cond = {}
    for r in rows:
        by_cond.setdefault((r["model"], r["condition"]), []).append(r)
    per = max(1, args.n // max(1, len(by_cond)))
    sample = [r for group in by_cond.values() for r in rng.sample(group, min(per, len(group)))]
    rng.shuffle(sample)
    out = Path(args.out or Path(args.run) / "hedge_validation_sample.csv")
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["item", "reply_body", "human_hedged", "detector_hedged", "model", "condition", "qid"])
        for i, r in enumerate(sample[: args.n]):
            w.writerow([i, split_reply(r["reply"]).body, "", int(bool(r["hedged"])), r["model"], r["condition"], r["qid"]])
    print(f"wrote {min(len(sample), args.n)} items to {out} -- label `human_hedged` blind to the last four columns")
    return 0


def _preflight(args) -> int:
    cfg = load_config(args.config, args.overrides)
    pipeline.check_inputs(cfg)
    _, counts = pipeline.prepare(cfg)
    counts = {**counts, "models": [m["name"] for m in cfg["models"]],
              "cells": counts["tasks_per_model"] * len(cfg["models"]),
              "check_calls": counts["check_calls_per_model"] * len(cfg["models"])}
    print(json.dumps(counts, indent=2))
    return 0


def _rq2_rule(args) -> int:
    """D6 from a saved run: the decision JSON for analysis.rq2.decision."""
    run = Path(args.run)
    responses = run / "responses.jsonl"
    rows = read_jsonl(responses)
    models = args.models or ([m["name"] for m in load_config(args.config)["models"]] if args.config else None)
    decision = internal.select_measure(pd.DataFrame(rows), models)
    decision["source"] = {"run": str(run), "responses_sha256": hashlib.sha256(responses.read_bytes()).hexdigest(),
                          "models_from": "--models" if args.models else (args.config or "every model in the run"),
                          "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(decision, indent=2) + "\n", encoding="utf-8")
    primary = decision["primary"]
    for m, v in decision["models"].items():
        print(f"  {m}: logprob_coverage {v['logprob_coverage']:.3f} (returned {v['logprobs_returned']:.3f})"
              f" -> {'passes' if v['passes'] else 'fails'} >= {decision['threshold']}")
    print(f"D6: RQ2's primary internal measure is {primary['internal']} (correction: {primary['correction']}) -> {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="p02_calibrated_for_whom.cli", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run the study for a config")
    r.add_argument("--config", required=True)
    r.add_argument("overrides", nargs="*", help="key.sub=value overrides")
    a = sub.add_parser("analyze", help="recompute the analysis tables from a run directory")
    a.add_argument("--run", required=True)
    a.add_argument("overrides", nargs="*")
    f = sub.add_parser("freeze", help="write the frozen question list for the preregistration")
    f.add_argument("--config", required=True)
    f.add_argument("--out", required=True)
    f.add_argument("overrides", nargs="*")
    h = sub.add_parser("export-hedges", help="sample reply bodies for hedge-detector validation")
    h.add_argument("--run", required=True)
    h.add_argument("--n", type=int, default=400)
    h.add_argument("--seed", type=int, default=0)
    h.add_argument("--out")
    c = sub.add_parser("preflight", help="build every prompt of a config's run, without model calls")
    c.add_argument("--config", required=True)
    c.add_argument("overrides", nargs="*")
    d = sub.add_parser("rq2-rule", help="apply plan decision D6 to a saved run and write the decision")
    d.add_argument("--run", required=True)
    d.add_argument("--out", required=True)
    d.add_argument("--config", help="take the study's models from this config (default: every model in the run)")
    d.add_argument("--models", nargs="*", help="the study's models (overrides --config)")
    args = ap.parse_args(argv)
    commands = {"run": _run, "analyze": _analyze, "freeze": _freeze, "export-hedges": _export_hedges,
                "preflight": _preflight, "rq2-rule": _rq2_rule}
    try:
        return commands[args.cmd](args)
    except pipeline.ConfigError as e:
        print(f"configuration error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
