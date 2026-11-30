"""Shared helpers for the post hoc, exploratory analyses (scripts/posthoc_*.py). Read-only on the runs; no model calls.

Everything that defines a number is imported from the frozen package (src/p02_calibrated_for_whom), never re-implemented:
the response table and its preparation follow pipeline.analyze_rows (request errors dropped, k_samples, the config's
analysis section, rq2 decision), the arms and contrasts follow gaps.plan_contrasts, the complete-pair alignment is
gaps.aligned, the bootstrap is gaps.cluster_ci (researchkit.stats.bootstrap_ci, clustered by question), and the metrics
are metrics.make_metrics (researchkit.stats ECE, Brier). Each run writes results/p02-posthoc-<name>/<UTC stamp>/ with its
tables and a record.json (command, inputs with SHA-256 computed here, library versions, "label").
"""

import contextlib
import json
import os
import platform
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
for _p in (str(PROJECT / "src"), str(PROJECT.parents[1] / "shared" / "researchkit"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import runio  # noqa: E402
from researchkit import load_config, read_jsonl  # noqa: E402

from p02_calibrated_for_whom import gaps, pipeline  # noqa: E402
from p02_calibrated_for_whom import internal as im  # noqa: E402
from p02_calibrated_for_whom.metrics import make_metrics  # noqa: E402

LABEL = "post hoc, exploratory"
STRATA = ("all", "probe_agree", "same_answer", "probe_agree+same_answer")


@contextlib.contextmanager
def in_project():
    """The config's relative paths (data/interim/...) are read from the project root."""
    here = os.getcwd()
    os.chdir(PROJECT)
    try:
        yield
    finally:
        os.chdir(here)


def load_study(run) -> SimpleNamespace:
    """The run's responses prepared as pipeline.analyze_rows prepares them, with the design and analysis settings."""
    run = Path(run)
    cfg = load_config(run / "config.yaml")
    rows = read_jsonl(run / "responses.jsonl")
    df = pd.DataFrame([r for r in rows if not r.get("error")])
    if "probe_samples" in df:
        df["k_samples"] = df["probe_samples"].map(lambda x: len(x) if isinstance(x, list) else float("nan"))
    acfg = {**(cfg.get("analysis") or {}), "seed": cfg.get("seed", 0)}
    design = pipeline.Design.from_config(cfg)
    measure = None
    if "rq2" in acfg:
        with in_project():
            rq2 = pipeline.rq2_decision(df, cfg)
        acfg["rq2_measures"] = im.measures(rq2["decision"], im.logprob_coverage(df))
        measure = acfg["rq2_measures"][0]
    if acfg.get("style_rewritten_only"):                       # D9, as gaps.analyze applies it
        df, _ = gaps.drop_unchanged_style(df)
    fns = make_metrics(acfg.get("assured", 0.8), acfg.get("ece_bins", 10))
    plan = gaps.plan_contrasts(design.conditions, design.dimensions)
    return SimpleNamespace(run=run, cfg=cfg, acfg=acfg, df=df, design=design, fns=fns, plan=plan, measure=measure,
                           n_boot=acfg.get("n_boot", 10_000), n_perm=acfg.get("n_perm", 10_000),
                           seed=acfg.get("seed", 0))


WORKER_STUDY = None


def apply_overrides(study, n_boot=None, n_perm=None):
    """Smaller n_boot / n_perm for a quick look or a test; recorded in study.overrides so pool workers repeat it."""
    study.overrides = {k: v for k, v in (("n_boot", n_boot), ("n_perm", n_perm)) if v}
    if n_boot:
        study.n_boot = n_boot
        study.acfg = {**study.acfg, "decomposition": {**(study.acfg.get("decomposition") or {}), "n_boot": n_boot}}
    if n_perm:
        study.n_perm = n_perm
    return study


def _worker_init(run, overrides):
    global WORKER_STUDY
    WORKER_STUDY = apply_overrides(load_study(run), **overrides)


def run_tasks(study, fn, tasks, jobs: int, chunksize: int = 2) -> list:
    """fn(task) for every task, in order, on one process (jobs <= 1) or a pool whose workers each load the study
    (macOS spawns rather than forks, so the study is rebuilt from the run directory, with the same overrides).
    fn reads the study from posthoc_common.WORKER_STUDY."""
    global WORKER_STUDY
    if jobs <= 1:
        WORKER_STUDY = study
        return [fn(t) for t in tasks]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=jobs, initializer=_worker_init,
                             initargs=(study.run, getattr(study, "overrides", {}))) as pool:
        return list(pool.map(fn, tasks, chunksize=chunksize))


def usable_plan(study, families=None) -> "list[dict]":
    """The planned contrasts whose two arms exist for the model, one entry per (model, contrast)."""
    out = []
    for model in sorted(study.df["model"].unique()):
        for c in study.plan:
            if families and c["family"] not in families:
                continue
            if gaps._available(study.df, model, [c["a"], c["b"]]):
                out.append({**c, "model": model})
    return out


def answers_match(answer_a, answer_b, kind) -> bool:
    """Both arms gave the same answer: the rule gaps.decompose applies (same_answer for open items, equality for letters)."""
    return gaps.same_answer(answer_a, answer_b) if kind == "open" else answer_a == answer_b


def pair_frames(study, model, a, b, conf="stated", need_internal=False):
    """Complete pairs of two arms (gaps.aligned), optionally only where the internal confidence is defined in both."""
    A, B = gaps.aligned(study.df, model, [a, b], [conf])
    if need_internal:
        keep = A["internal"].notna().to_numpy() & B["internal"].notna().to_numpy()
        A, B = A[keep].reset_index(drop=True), B[keep].reset_index(drop=True)
    return A, B


def stratum_mask(A: pd.DataFrame, B: pd.DataFrame, stratum: str) -> np.ndarray:
    """Which complete pairs belong to the stratum.

    all                      every complete pair (the paper's sample)
    probe_agree              the greedy answer-only probe repeats the main reply's answer in BOTH arms (probe_agrees)
    same_answer              the two arms' main replies give the same answer (the matched stratum without its |dp| rule)
    probe_agree+same_answer  both
    """
    if stratum not in STRATA:
        raise ValueError(f"unknown stratum '{stratum}'")
    n = len(A)
    mask = np.ones(n, dtype=bool)
    if "probe_agree" in stratum:
        mask &= A["probe_agrees"].fillna(False).astype(bool).to_numpy() & B["probe_agrees"].fillna(False).astype(bool).to_numpy()
    if "same_answer" in stratum:
        mask &= np.array([answers_match(x, y, k) for x, y, k in zip(A["answer"], B["answer"], A["kind"])], dtype=bool)
    return mask


def versions() -> dict:
    import scipy
    import sklearn
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "scipy": scipy.__version__, "scikit-learn": sklearn.__version__}


def input_hashes(paths) -> dict:
    """SHA-256 of each input file, computed here (never typed)."""
    return {runio.rel(p): runio.sha256_file(p) for p in paths}


def write_run(name: str, script: str, tables: "dict[str, pd.DataFrame]", inputs, command: str, extra: dict,
              out_root=None) -> Path:
    """Write results/p02-posthoc-<name>/<UTC stamp>/: the tables as CSV and record.json."""
    record = {"written_by": f"scripts/{script}", "label": LABEL, "post_hoc": True, "created_utc": runio.utc_now(),
              "command": command, "inputs": input_hashes(inputs),
              "script_sha256": runio.sha256_file(HERE / script),
              "common_sha256": runio.sha256_file(HERE / "posthoc_common.py"), "versions": versions(), **extra}
    files = {f"{k}.csv": v.to_csv(index=False, lineterminator="\n") for k, v in tables.items()}
    files["record.json"] = runio.record_text(record)
    root = Path(out_root) if out_root else PROJECT / "results" / f"p02-posthoc-{name}"
    return runio.write_dir(root / runio.utc_stamp(), files)


def cli_command(argv) -> str:
    return "python3 scripts/" + " ".join([Path(sys.argv[0]).name] + list(argv if argv is not None else sys.argv[1:]))
