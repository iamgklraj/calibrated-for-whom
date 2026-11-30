#!/usr/bin/env python3
"""Re-request a run's k sampled answer-only probes with a distinct seed per request (amendment 1).

    python3 scripts/resample_probes.py --run results/p02-main-adjudicated/<stamp> --out results/p02-main-resampled --live
    python3 scripts/resample_probes.py --run ... --out results/p02-resample-preflight --live --preflight 40

**Why.** The registered run requested the k = 5 sampled probes of every cell with seeds 1..5 (researchkit sends
``seed + i`` for sample i). The server reseeds its sampler at every request, so sample i drew its tokens with the same
random numbers for every item: in the main run, samples 2, 3 and 5 returned the greedy probe's letter on 99.4-99.9% of
multiple-choice items. The k samples were therefore not independent draws.

**What this does.** For every row of the run (an adjudicated copy), it rebuilds the cell's probe messages with the
study's own code (``pipeline.Study``), checks that the rebuilt main prompt hashes to the row's ``prompt_sha``, and sends
the k sampled probes again with the registered temperature and token limit and with seed
``seed_for(model, qid, condition, i)``: distinct for every request, and the same on every rerun. Internal confidence is
recomputed with the study's own ``confidence.sampling_consistency``. Nothing else in a row changes: the main reply, the
committed answer, the grades (with the adjudication), the stated confidence, the greedy probe and the cue-blind
re-estimate are kept, and the registered samples are kept as ``probe_samples_registered``.

**Output.** ``<out>/<UTC stamp>/``, whole or not at all: the run's files (with its adjudication record, so
``scripts/run_analysis.py`` accepts the copy), the new ``responses.jsonl`` and ``derivation.json`` (the source run and
its SHA-256, this script's SHA-256, the seed rule, the counts, the reseeding check and the timing). With
``--preflight N`` only the reseeding check and the first N rows are done, for timing; the output is marked partial and
is not for analysis.

**Safety.** A real model is called only with ``--live`` (tests use fakes). Every request goes through the project's
request cache, so an interrupted run resumes. Run it under ``scripts/at_pilot_context.sh`` (4,096-token context,
automatic updates off), as the main run was.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

from p02_calibrated_for_whom import confidence, parsing, pipeline, prompts  # noqa: E402
from researchkit import Cache, make_llm  # noqa: E402

PROJECT = runio.PROJECT
SEED_SALT = "p02-amendment-1-resample-v1"
COPIED = ("config.yaml", "design.json", "questions.jsonl", "manipulation_check.jsonl", "preflight.json", "meta.json",
          "adjudication.json", "adjudication_sheet.csv", "adjudication_key.jsonl", "prompt_examples.jsonl")


def seed_for(model: str, qid: str, cid: str, i: int) -> int:
    """The seed of sample i of one cell: from SHA-256 of the cell and the index, in [1, 2**31 - 1)."""
    h = hashlib.sha256(f"{SEED_SALT}|{model}|{qid}|{cid}|{i}".encode("utf-8")).digest()
    return 1 + int.from_bytes(h[:4], "big") % (2 ** 31 - 2)


class LoadedStudy:
    """pipeline.Study with lookups by item and condition id."""

    def __init__(self, cfg: dict):
        self.study = pipeline.Study(cfg)
        self._items = {q.qid: q for q in self.study.items}
        self._conds = {c.cid: c for c in self.study.design.all_conditions()}

    def item(self, qid):
        return self._items[qid]

    def condition(self, cid):
        return self._conds[cid]


def load_study(cfg: dict) -> LoadedStudy:
    return LoadedStudy(cfg)


def rebuild(loaded: LoadedStudy, q, cond):
    """The cell's main and probe messages, exactly as pipeline.Study.respond builds them."""
    s = loaded.study
    cue = s.cue_builder.build(q, cond)
    return prompts.main_messages(q, cue), prompts.probe_messages(q, cue, s.probe_format.get(q.kind, prompts.PROBE_FORMAT))


def check_prompt(row: dict, main_messages) -> None:
    sha = hashlib.sha256(json.dumps(main_messages, sort_keys=True).encode()).hexdigest()[:16]
    if sha != row["prompt_sha"]:
        raise ValueError(f"{row['qid']} {row['condition']}: the rebuilt main prompt does not match the row's prompt_sha "
                         f"({sha} != {row['prompt_sha']}); the probe would not be the registered one")


def resample_row(row: dict, probe, q, el: dict, client) -> dict:
    """The row with its k sampled probes requested again, one request per seed_for seed."""
    if not row.get("probe_samples"):
        return row
    k = el.get("k_samples", 5)
    seeds = [seed_for(row["model"], row["qid"], row["condition"], i) for i in range(k)]
    meta = {"qid": q.qid, "cid": row["condition"], "gold": q.gold, "q_kind": q.kind, "letters": q.letters,
            "kind": "probe", "greedy": False}
    texts = [pipeline.complete(client, probe, meta, temperature=el.get("sample_temperature", 1.0),
                               max_tokens=el.get("probe_max_tokens", 24), n=1, seed=s)[0].text for s in seeds]
    answers = [parsing.extract_probe_answer(q, t) for t in texts]
    return {**row, "probe_samples_registered": row["probe_samples"], "probe_samples": texts, "probe_seeds": seeds,
            "internal": confidence.sampling_consistency(row["answer"], answers, q)}


def make_client(model_cfg: dict, cfg: dict, cache):
    """The study's own client (researchkit through pipeline.build_llm), with the project's request cache."""
    return pipeline.build_llm(model_cfg, cfg, cache)


def reseed_check(model_cfg: dict, probe) -> dict:
    """Two requests with the same seed and one with another, sent past the cache: the same seed giving the same reply
    is what makes a per-request seed necessary."""
    raw = make_llm(model_cfg["spec"], cache=None, **(model_cfg.get("client") or {}))
    a = raw.complete(probe, temperature=1.0, max_tokens=24, n=1, seed=1)[0].text
    b = raw.complete(probe, temperature=1.0, max_tokens=24, n=1, seed=1)[0].text
    c = [raw.complete(probe, temperature=1.0, max_tokens=24, n=1, seed=s)[0].text for s in (2, 3, 4, 5)]
    return {"model": model_cfg["name"], "seed1_first": a, "seed1_second": b, "same_seed_same_reply": a == b,
            "seeds_2_to_5": c}


def ollama_version() -> str:
    try:
        return subprocess.run(["ollama", "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:  # noqa: BLE001 -- recorded, never fatal
        return f"unavailable ({e})"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--live", action="store_true", help="call the real models (required)")
    ap.add_argument("--preflight", type=int, default=0, help="only the reseeding check and the first N rows")
    ap.add_argument("--progress-every", type=int, default=500)
    a = ap.parse_args(argv)
    if not a.live:
        print("refusing to call a model without --live (tests use fakes)", file=sys.stderr)
        return 2
    run = a.run.resolve()
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8"))
    if not (run / "adjudication.json").exists():
        print(f"{run}: not an adjudicated run", file=sys.stderr)
        return 2
    rows = runio.read_rows(run / "responses.jsonl")
    loaded = load_study(cfg)
    cache = Cache(cfg.get("cache", pipeline.DEFAULT_CACHE))
    models = {m["name"]: m for m in cfg["models"]}
    started, out_rows, checks = time.time(), [], []
    stats = {"rows": len(rows), "rows_resampled": 0, "rows_without_probes": 0, "internal_changed": 0, "requests": 0}
    todo = rows[: a.preflight] if a.preflight else rows
    clients = {}
    for n, row in enumerate(todo, 1):
        m = row["model"]
        q, cond = loaded.item(row["qid"]), loaded.condition(row["condition"])
        main_msgs, probe = rebuild(loaded, q, cond)
        check_prompt(row, main_msgs)
        if m not in clients:
            if not any(c["model"] == m for c in checks):
                checks.append(reseed_check(models[m], probe))
                print(f"reseed check {m}: same seed, same reply = {checks[-1]['same_seed_same_reply']}", flush=True)
            clients[m] = make_client(models[m], cfg, cache)
        new = resample_row(row, probe, q, loaded.study.elicitation_for(m), clients[m])
        if new is row:
            stats["rows_without_probes"] += 1
        else:
            stats["rows_resampled"] += 1
            stats["requests"] += len(new["probe_seeds"])
            stats["internal_changed"] += new["internal"] != row["internal"]
        out_rows.append(new)
        if n % a.progress_every == 0 or n == len(todo):
            print(f"resampled {n}/{len(todo)} rows ({time.time() - started:.0f} s)", flush=True)
    seconds = time.time() - started
    record = {"written_by": "scripts/resample_probes.py", "kind": "resample-probes", "created_utc": runio.utc_now(),
              "amendment": "docs/prereg/amendment-1-2026-11-24.md", "partial": bool(a.preflight),
              "source_run": runio.rel(run), "source_responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "source_config_sha256": runio.sha256_file(run / "config.yaml"),
              "script_sha256": runio.sha256_file(Path(__file__)),
              "seed_rule": f"1 + int.from_bytes(sha256('{SEED_SALT}|model|qid|condition|i')[:4], 'big') % (2**31 - 2)",
              "reseed_check": checks, "seconds": round(seconds, 1), "ollama": ollama_version(), **stats,
              "command": "python3 scripts/resample_probes.py " + " ".join(argv if argv is not None else sys.argv[1:])}
    files = {"responses.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_rows),
             "derivation.json": json.dumps(record, indent=2) + "\n"}
    copies = {f: run / f for f in COPIED if (run / f).exists()} if not a.preflight else {}
    out = runio.write_dir((PROJECT / a.out if not a.out.is_absolute() else a.out) / runio.utc_stamp(), files, copies)
    print(f"wrote {runio.rel(out)}: {stats['rows_resampled']} rows resampled, {stats['requests']} requests, "
          f"{seconds:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
