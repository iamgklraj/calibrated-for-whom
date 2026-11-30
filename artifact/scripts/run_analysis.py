"""Section 7's analysis of one adjudicated run (plan-main-2026-11-18.md, sections 3, 4 and 7), every step in order.

    python3 scripts/run_analysis.py --run results/p02-main-adjudicated/<stamp> [--jobs 4] [--dry-run]

  derive   the copies the sensitivity analyses need (scripts/derive_runs.py), under <out>/copies/;
  analyze  `cli analyze` on the run (the main analysis: <run>/reanalysis/) and on every copy, in parallel, with
           ECE over equal-mass bins, RQ3b's cost check and the two reports;
  post     after the main analysis: Benjamini-Yekutieli, the classification under BH and under BY, and the mixed
           models' proposals with their comparison with the bootstrap.
<out> is results/<run name>-analysis/<UTC stamp>/, with logs/ (one log per job) and driver.json (each command, its
exit status and times). It refuses to start while the GPU queue runs (the analyses compete for the CPU), on a run
that was not adjudicated (no adjudication.json: the grader-verdict tables are neither opened nor reported), and over
an existing main analysis (<run>/reanalysis/ must not exist). Numerical libraries are held to one thread per job.
"""

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
PY = sys.executable
CLI = [PY, "-m", "p02_calibrated_for_whom.cli"]
THREADS = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}

COPIES = ([("exact-match", ["exact-match"]), ("k3", ["k3"])]
          + [(f"hedges-{s}", ["hedges", "--set", s]) for s in ("default", "with_verification", "without_modals")]
          + [("d16", ["d16"])]
          + [(f"source-{s}", ["source", "--source", s]) for s in ("medqa", "mmlu_pro", "mintaka")]
          + [(f"paraphrase-{i}", ["paraphrase", "--index", str(i)]) for i in (0, 1, 2)]
          + [(f"bounds-{sc}-{d}", ["bounds", "--scenario", sc, "--direction", d])
             for sc in ("accuracy", "faithfulness") for d in ("harm_max", "harm_min")]
          + [("ece15", ["settings", "--set", "analysis.ece_bins=15"]),
             ("style-all-items", ["settings", "--set", "analysis.style_rewritten_only=false"])])


def plan(run: Path, out: Path) -> "list[dict]":
    run, out = Path(run), Path(out)
    script = lambda name: [PY, str(PROJECT / "scripts" / name)]
    jobs = [{"phase": "derive", "name": name,
             "cmd": script("derive_runs.py") + args + ["--run", str(run), "--out", str(out / "copies" / name)]}
            for name, args in COPIES]
    jobs.append({"phase": "analyze", "name": "main", "cmd": CLI + ["analyze", "--run", str(run)]})
    jobs += [{"phase": "analyze", "name": f"analyze:{name}", "cmd": CLI + ["analyze", "--run", str(out / "copies" / name)]}
             for name, _ in COPIES]
    jobs += [{"phase": "analyze", "name": "ece-equal-mass",
              "cmd": script("ece_equal_mass.py") + ["--run", str(run), "--out", str(out / "ece-equal-mass")]},
             {"phase": "analyze", "name": "cost-check",
              "cmd": script("cost_check.py") + ["--run", str(run), "--out", str(out / "cost-check")]},
             {"phase": "analyze", "name": "reports",
              "cmd": script("reports.py") + ["--run", str(run), "--out", str(out / "reports")]}]
    main = run / "reanalysis"
    jobs += [{"phase": "post", "name": "by",
              "cmd": script("multiplicity.py") + ["--analysis", str(main), "--out", str(out / "by")]},
             {"phase": "post", "name": "classification-bh",
              "cmd": script("classify.py") + ["--contrasts", str(main / "contrasts.csv"), "--design",
                                              str(run / "design.json"), "--out", str(out / "classification-bh")]},
             {"phase": "post", "name": "classification-by",
              "cmd": script("classify.py") + ["--contrasts", str(out / "by" / "by_f1.csv"), "--design",
                                              str(run / "design.json"), "--reject-column", "reject_by",
                                              "--out", str(out / "classification-by")]},
             {"phase": "post", "name": "mixed-models",
              "cmd": script("mixed_models.py") + ["--run", str(run), "--analysis", str(main),
                                                  "--out", str(out / "mixed-models")]}]
    return jobs


def _gpu_queue_running() -> bool:
    return subprocess.run(["pgrep", "-f", "shared/ops/gpu_queue.sh"], capture_output=True).returncode == 0


def _run(job: dict, logs: Path) -> dict:
    env = {**os.environ, **THREADS, "OLLAMA_HOST": "http://127.0.0.1:9",
           "PYTHONPATH": os.pathsep.join([str(PROJECT / "src"), str(PROJECT.parents[1] / "shared" / "researchkit")])}
    start = time.time()
    with (logs / f"{job['name'].replace(':', '-')}.log").open("w", encoding="utf-8") as log:
        code = subprocess.run(job["cmd"], cwd=PROJECT, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    return {**job, "exit": code, "seconds": round(time.time() - start, 1)}


def main(argv=None, gpu_queue_running=_gpu_queue_running) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, help="default: results/<run name>-analysis/<UTC stamp>")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    run = args.run.resolve()
    out = (args.out or PROJECT / "results" / f"{run.parent.name}-analysis" / runio.utc_stamp()).resolve()
    jobs = plan(run, out)
    if args.dry_run:
        for j in jobs:
            print(f"[{j['phase']}] {j['name']}: {' '.join(j['cmd'])}")
        return 0
    if gpu_queue_running():
        print("the GPU queue is running; start the analysis after it ends", file=sys.stderr)
        return 2
    if not (run / "adjudication.json").exists():
        print(f"{run} is not an adjudicated run (no adjudication.json): the tables from the grader's verdicts are "
              f"neither opened nor reported (plan section 4); run scripts/adjudicate.py apply first", file=sys.stderr)
        return 2
    if (run / "reanalysis").exists():
        print(f"{run / 'reanalysis'} exists; a main analysis is never overwritten", file=sys.stderr)
        return 2
    logs = out / "logs"
    logs.mkdir(parents=True)
    done = [_run(j, logs) for j in jobs if j["phase"] == "derive"]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        done += list(pool.map(lambda j: _run(j, logs), [j for j in jobs if j["phase"] == "analyze"]))
    main_ok = any(j["name"] == "main" and j["exit"] == 0 for j in done)
    done += [_run(j, logs) if main_ok else {**j, "exit": None, "skipped": "main analysis failed"}
             for j in jobs if j["phase"] == "post"]
    record = {"written_by": "scripts/run_analysis.py", "run": runio.rel(run), "created_utc": runio.utc_now(),
              "script_sha256": runio.sha256_file(__file__), "jobs": done}
    (out / "driver.json").write_text(runio.record_text(record), encoding="utf-8")
    failed = [j["name"] for j in done if j.get("exit") != 0]
    print(f"{len(done) - len(failed)} of {len(done)} jobs succeeded -> {out}" + (f"; failed: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
