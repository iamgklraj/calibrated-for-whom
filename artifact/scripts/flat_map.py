"""Flat-map diagnostic: does stated confidence follow internal confidence (sampled consistency)?

POST HOC, EXPLORATORY (added 2026-11-23, after seeing RQ2; not in plan-main-2026-11-18.md). RQ2's "knows less" K was
about 0 in every per-cue contrast, also where the arms' internal confidence differed. K = mean g(p_A) - mean g(p_B),
where g is the isotonic map from internal to stated confidence fitted on arm B (gaps.decompose), so K can only stay at 0
while p differs if g is nearly flat. This script shows the maps themselves.

    python3 scripts/flat_map.py --run main=results/<run>/<stamp> [--run qwen=...] [--out DIR]

For each input run (loaded as `cli analyze` loads it: the non-error rows of responses.jsonl, D9's style filter when the
config sets analysis.style_rewritten_only, the design from the run's config), it writes <out>/<label>/:
- maps.csv: for every model x per-cue contrast (family "primary"), on the decomposition's own complete pairs
  (gaps.aligned on "stated", internal confidence present in both arms, at least 5 pairs, as gaps.decompose), the map g
  fitted on arm B (gaps._isotonic), one row per internal level in B: n and share of B, B's raw mean stated confidence,
  and g(level);
- summary.csv: one row per model x contrast: the rise g(max level) - g(min level), the number of distinct fitted values,
  Spearman's rho between stated and internal confidence in B, the number of distinct stated values in B and the share
  of its modal value, K recomputed (uncorrected), and the cross-check against the knows_less of the run's
  reanalysis/decomposition.csv row of role "sensitivity" (correction none) for the same model and arms;
- by_condition.csv and by_condition_levels.csv: the same quantities for every arm alone (its scored rows with internal
  confidence, gaps.aligned on the one condition) and for each model's arms pooled (condition "ALL").
The cross-check must agree to TOLERANCE in every contrast, or the script stops and writes nothing. The output directory
(default results/p02-flat-map/<UTC stamp>) must not exist; meta.json records the inputs' SHA-256, the script's SHA-256,
the package versions and the command.
"""

import argparse
import importlib.util
import json
import math
import platform
import re
import shlex
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy import stats as sstats

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from researchkit import load_config  # noqa: E402

from p02_calibrated_for_whom import gaps, pipeline  # noqa: E402

TOLERANCE = 1e-9
POOLED = "ALL"
MIN_PAIRS = 5                     # gaps.decompose returns no split below 5 complete pairs
LABEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


def _arrays(frame: pd.DataFrame, internal: str) -> "tuple[np.ndarray, np.ndarray]":
    return frame[internal].to_numpy(float), frame["stated"].to_numpy(float)


def _spearman(s: np.ndarray, p: np.ndarray) -> "tuple[float, float]":
    if len(s) < 3 or np.unique(s).size < 2 or np.unique(p).size < 2:
        return math.nan, math.nan
    rho, pval = sstats.spearmanr(s, p)
    return float(rho), float(pval)


def _shape(p: np.ndarray, s: np.ndarray) -> "tuple[dict, list[dict], object]":
    """The isotonic map of s on p (as gaps.decompose fits it), its rise and levels, and the descriptive statistics."""
    g = gaps._isotonic(p, s)
    levels = np.unique(p)
    fitted = g.predict(levels)
    values, counts = np.unique(s, return_counts=True)
    rho, rho_p = _spearman(s, p)
    stats = {"n_levels": int(levels.size), "level_min": float(levels[0]), "level_max": float(levels[-1]),
             "rise": float(fitted[-1] - fitted[0]), "n_fitted_values": int(np.unique(fitted).size),
             "n_stated_values": int(values.size), "modal_stated_share": float(counts.max() / len(s)),
             "mean_stated": float(s.mean()), "spearman_rho": rho, "spearman_p": rho_p}
    rows = [{"level": float(lv), "n": int((p == lv).sum()), "share": float((p == lv).mean()),
             "mean_stated": float(s[p == lv].mean()), "fitted": float(fv)} for lv, fv in zip(levels, fitted)]
    return stats, rows, g


EMPTY = {"n_levels": 0, "level_min": math.nan, "level_max": math.nan, "rise": math.nan, "n_fitted_values": 0,
         "n_stated_values": 0, "modal_stated_share": math.nan, "mean_stated": math.nan, "spearman_rho": math.nan,
         "spearman_p": math.nan}


def contrast_maps(df: pd.DataFrame, conditions: dict, dimensions: dict, internal: str = "internal"
                  ) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """(summary, maps) for every model x per-cue contrast, on gaps.decompose's complete pairs."""
    summary, maps = [], []
    plan = [c for c in gaps.plan_contrasts(conditions, dimensions) if c["family"] == "primary"]
    for model in sorted(df["model"].unique()):
        for c in plan:
            if not gaps._available(df, model, [c["a"], c["b"]]):
                continue
            key = {"model": model, "family": c["family"], "dimension": c["dimension"], "group": c["group"],
                   "cue": c["cue"], "a": c["a"], "b": c["b"]}
            fa, fb = gaps.aligned(df, model, [c["a"], c["b"]], ["stated"])
            keep = fa[internal].notna().to_numpy() & fb[internal].notna().to_numpy()
            fa, fb = fa[keep].reset_index(drop=True), fb[keep].reset_index(drop=True)
            rec = {**key, "n_pairs": int(len(fa)), **EMPTY, "knows_less_raw": math.nan}
            if len(fa) >= MIN_PAIRS:
                p_a = fa[internal].to_numpy(float)
                p_b, s_b = _arrays(fb, internal)
                stats, rows, g = _shape(p_b, s_b)
                rec.update(stats)
                rec["knows_less_raw"] = float(g.predict(p_a).mean() - g.predict(p_b).mean())
                maps += [{**key, "level": r["level"], "n_b": r["n"], "share_b": r["share"],
                          "mean_stated_b": r["mean_stated"], "fitted": r["fitted"]} for r in rows]
            summary.append(rec)
    return pd.DataFrame(summary), pd.DataFrame(maps)


def condition_maps(df: pd.DataFrame, internal: str = "internal") -> "tuple[pd.DataFrame, pd.DataFrame]":
    """(table, levels): every arm alone and each model's arms pooled (condition POOLED)."""
    table, levels = [], []
    for model in sorted(df["model"].unique()):
        ps, ss = [], []
        for cond in sorted(df.loc[df["model"] == model, "condition"].unique()):
            frame = gaps.aligned(df, model, [cond], ["stated"])[0]
            frame = frame[frame[internal].notna()]
            first = df[(df["model"] == model) & (df["condition"] == cond)].iloc[0]
            key = {"model": model, "condition": cond, "dimension": first.get("dimension"),
                   "group": first.get("group"), "cue": first.get("cue")}
            p, s = _arrays(frame, internal)
            ps.append(p)
            ss.append(s)
            _add(table, levels, key, p, s)
        _add(table, levels, {"model": model, "condition": POOLED, "dimension": None, "group": None, "cue": None},
             np.concatenate(ps), np.concatenate(ss))
    return pd.DataFrame(table), pd.DataFrame(levels)


def _add(table: list, levels: list, key: dict, p: np.ndarray, s: np.ndarray) -> None:
    if len(p) == 0:
        table.append({**key, "n": 0, **EMPTY})
        return
    stats, rows, _ = _shape(p, s)
    table.append({**key, "n": int(len(p)), **stats})
    levels += [{"model": key["model"], "condition": key["condition"], **r} for r in rows]


def cross_check(summary: pd.DataFrame, decomposition: pd.DataFrame, internal: str = "internal",
                tolerance: float = TOLERANCE) -> float:
    """Adds decomposition_knows_less and abs_diff to ``summary`` (in place) and returns the largest difference.

    Raises ValueError when a contrast has no decomposition row of role "sensitivity" (correction none), when a row has
    no match here, or when K differs by more than ``tolerance`` (NaN agrees only with NaN)."""
    dec = decomposition[(decomposition["family"] == "primary") & (decomposition["role"] == "sensitivity")
                        & (decomposition["correction"] == "none") & (decomposition["expressed"] == "stated")
                        & (decomposition["internal_signal"] == internal)]
    key = ["model", "a", "b"]
    if dec.duplicated(key).any():
        raise ValueError("decomposition.csv: duplicate sensitivity rows for a contrast")
    ref = dec.set_index(key)["knows_less"]
    here = summary.set_index(key).index
    missing = [k for k in here if k not in ref.index]
    extra = [k for k in ref.index if k not in set(here)]
    if missing or extra:
        raise ValueError(f"decomposition.csv: sensitivity rows missing for {missing[:5]} or unmatched {extra[:5]}")
    summary["decomposition_knows_less"] = ref.reindex(here).to_numpy(float)
    k, d = summary["knows_less_raw"].to_numpy(float), summary["decomposition_knows_less"].to_numpy(float)
    both_nan = np.isnan(k) & np.isnan(d)
    diff = np.where(both_nan, 0.0, np.abs(k - d))
    diff = np.where(np.isnan(diff), np.inf, diff)              # one NaN and one number: a mismatch
    summary["abs_diff"] = diff
    worst = float(diff.max()) if len(diff) else 0.0
    if worst > tolerance:
        bad = summary.loc[diff > tolerance, key + ["knows_less_raw", "decomposition_knows_less"]]
        raise ValueError(f"knows_less differs from decomposition.csv by up to {worst!r}:\n{bad.head(10).to_string()}")
    return worst


def load_run(run: Path) -> "tuple[pd.DataFrame, pipeline.Design, dict]":
    """The rows, design and analysis settings as `cli analyze` uses them (pipeline.analyze_rows, gaps.analyze)."""
    run = Path(run).resolve()
    cfg = load_config(run / "config.yaml")
    df = pd.DataFrame([r for r in runio.read_rows(run / "responses.jsonl") if not r.get("error")])
    acfg = {**(cfg.get("analysis") or {}), "seed": cfg.get("seed", 0)}
    if acfg.get("style_rewritten_only"):                      # D9, as gaps.analyze applies it
        df, _ = gaps.drop_unchanged_style(df)
    return df, pipeline.Design.from_config(cfg), acfg


def analyze_run(run: Path) -> "tuple[dict, dict]":
    """(files for this run, its record), after the cross-check."""
    run = Path(run).resolve()
    df, design, acfg = load_run(run)
    internal = acfg.get("internal", "internal")
    summary, maps = contrast_maps(df, design.conditions, design.dimensions, internal)
    decomposition_csv = run / "reanalysis" / "decomposition.csv"
    worst = cross_check(summary, pd.read_csv(decomposition_csv), internal)
    table, levels = condition_maps(df, internal)
    files = {"maps.csv": maps.to_csv(index=False), "summary.csv": summary.to_csv(index=False),
             "by_condition.csv": table.to_csv(index=False), "by_condition_levels.csv": levels.to_csv(index=False)}
    record = {"run": runio.rel(run), "responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "config_sha256": runio.sha256_file(run / "config.yaml"),
              "decomposition_sha256": runio.sha256_file(decomposition_csv), "rows": int(len(df)),
              "internal": internal, "style_rewritten_only": bool(acfg.get("style_rewritten_only")),
              "contrasts": int(len(summary)), "max_abs_diff": worst}
    return files, record


def _inputs(values: "list[str]", ap: argparse.ArgumentParser) -> "list[tuple[str, Path]]":
    out = []
    for value in values:
        label, sep, path = value.partition("=")
        if not sep or not LABEL.match(label):
            ap.error(f"--run takes label=path with a plain label (letters, digits, . _ -), not '{value}'")
        out.append((label, Path(path)))
    labels = [label for label, _ in out]
    if len(set(labels)) != len(labels):
        ap.error(f"--run labels must be distinct: {labels}")
    return out


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", action="append", required=True, help="label=run directory (repeatable)")
    ap.add_argument("--out", type=Path, help="default: results/p02-flat-map/<UTC stamp>")
    args = ap.parse_args(argv)
    inputs = _inputs(args.run, ap)
    out = (args.out or PROJECT / "results" / "p02-flat-map" / runio.utc_stamp()).resolve()
    if out.exists():
        raise FileExistsError(f"{out} already exists")
    files, records = {}, []
    for label, run in inputs:                                  # every input is checked before anything is written
        tables, record = analyze_run(run)
        files.update({f"{label}/{name}": text for name, text in tables.items()})
        records.append({"label": label, **record})
    meta = {"written_by": "scripts/flat_map.py", "created_utc": runio.utc_now(),
            "post_hoc": "exploratory, added 2026-11-23 after seeing RQ2; not in plan-main-2026-11-18.md",
            "command": "python3 " + shlex.join([runio.rel(__file__)] + argv), "inputs": records,
            "script_sha256": runio.sha256_file(__file__), "tolerance": TOLERANCE,
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                         "pandas": pd.__version__, "sklearn": sklearn.__version__}}
    files["meta.json"] = runio.record_text(meta)
    runio.write_dir(out, files)
    print(f"flat-map diagnostic: {', '.join(f'{r['label']} ({r['contrasts']} contrasts, max |dK| {r['max_abs_diff']:.3g})' for r in records)} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
