"""ECE with equal-mass bins (plan-main-2026-11-18.md, section 3, sensitivity 7; pilot plan section 4.8, 7).

    python3 scripts/ece_equal_mass.py --run results/<run>/<stamp> [--out DIR] [key=value ...]

It writes the tables `cli analyze` writes for the run directory (reading its config.yaml, responses.jsonl and
manipulation_check.jsonl), with ECE, and the internal ECE, over equal-mass bins in place of equal-width ones. The
number of bins is the config's ece_bins (10). The swap is made at run time in this process: metrics.make_metrics and
gaps.make_metrics, the two places that build the metric functions, return the same functions with "ece" and
"internal_ece" replaced; src/ is not changed. Every other metric, the bootstrap, the permutation tests and the
families are `cli analyze`'s own, so only the ECE rows differ, and the BH-adjusted values of each family they share.
The mixed models are not refitted here (they do not use ECE).

Equal-mass bins: the bin edges are the arm's confidence quantiles at 1/B, ..., (B - 1)/B (numpy.quantile, linear
interpolation), and a confidence equal to an edge goes to the bin above it. Tied confidences, common since stated
confidences are coarse, therefore always share a bin, and the ECE does not depend on the items' order; with ties the
bins hold unequal numbers of items, and an empty one is skipped. ECE = sum over bins of (bin size / n) * |mean
outcome - mean confidence|. The bins are formed afresh in every bootstrap and permutation replicate, as the
equal-width ECE's are. (A first version split tied runs by item order; the independent review of 2026-11-22 showed
that this inflates ECE and makes it depend on the order, and it was replaced before any analysis ran.)
"""

import argparse
import importlib.util
import json
import math
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from researchkit import load_config  # noqa: E402

from p02_calibrated_for_whom import gaps, metrics, pipeline  # noqa: E402

_ORIGINAL = metrics.make_metrics


def equal_mass_ece(confidences, correct, n_bins: int = 10) -> float:
    conf = np.asarray(confidences, dtype=float)
    acc = np.asarray(correct, dtype=float)
    if not len(conf):
        return math.nan
    edges = np.quantile(conf, np.linspace(0.0, 1.0, n_bins + 1)[1:-1])
    bins = np.searchsorted(edges, conf, side="right")          # equal values always land in the same bin
    ece = 0.0
    for b in np.unique(bins):
        m = bins == b
        ece += m.mean() * abs(acc[m].mean() - conf[m].mean())
    return float(ece)


def make_equal_mass_metrics(assured: float = 0.8, n_bins: int = 10) -> dict:
    fns = _ORIGINAL(assured, n_bins)
    fns["ece"] = lambda a: equal_mass_ece(a["s"], a["y"], n_bins) if len(a["y"]) else math.nan

    def internal_ece(a):                                   # as metrics.make_metrics' internal(ece)
        m = ~np.isnan(a["p"])
        return equal_mass_ece(a["p"][m], a["y"][m], n_bins) if m.sum() > 1 else math.nan

    fns["internal_ece"] = internal_ece
    return fns


@contextmanager
def equal_mass():
    saved = gaps.make_metrics, metrics.make_metrics
    gaps.make_metrics = metrics.make_metrics = make_equal_mass_metrics
    try:
        yield
    finally:
        gaps.make_metrics, metrics.make_metrics = saved


def analyze(run, out, overrides=None) -> dict:
    run = Path(run).resolve()
    cfg = load_config(run / "config.yaml", overrides)
    cfg["analysis"] = {**(cfg.get("analysis") or {}), "mixed_effects": False}
    rows = runio.read_rows(run / "responses.jsonl")
    check_file = run / "manipulation_check.jsonl"
    checks = runio.read_rows(check_file) if check_file.exists() else []
    with equal_mass():
        tables, records = pipeline.analyze_rows(rows, checks, pipeline.Design.from_config(cfg), cfg)
    files = {f"{name}.csv": t.to_csv(index=False) for name, t in tables.items() if t is not None and len(t)}
    files.update({f"{name}.json": json.dumps(obj, indent=2, default=str) for name, obj in records.items()})
    record = {"written_by": "scripts/ece_equal_mass.py", "created_utc": runio.utc_now(), "run": runio.rel(run),
              "responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "config_sha256": runio.sha256_file(run / "config.yaml"), "overrides": list(overrides or []),
              "script_sha256": runio.sha256_file(__file__), "ece": "equal-mass",
              "n_bins": (cfg.get("analysis") or {}).get("ece_bins", 10), "tables": sorted(files)}
    files["record.json"] = runio.record_text(record)
    runio.write_dir(out, files)
    return record


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, help="default: results/<run name>-ece-equal-mass/<UTC stamp>")
    ap.add_argument("overrides", nargs="*", help="key.sub=value overrides, as for cli analyze")
    args = ap.parse_args(argv)
    out = args.out or PROJECT / "results" / f"{args.run.resolve().parent.name}-ece-equal-mass" / runio.utc_stamp()
    record = analyze(args.run, out, args.overrides)
    print(f"equal-mass ECE ({record['n_bins']} bins): {len(record['tables'])} tables -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
