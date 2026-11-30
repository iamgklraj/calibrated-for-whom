"""Benjamini-Yekutieli, for F1 and for the confirmatory family (plan-main-2026-11-18.md, section 3, sensitivity 8;
pilot plan section 4.5: BH holds under positive dependence, which cannot be shown for every pair of metrics).

    python3 scripts/multiplicity.py --analysis <dir with contrasts.csv and confirmatory.csv> [--out DIR]

F1 is the per-cue family: contrasts.csv rows of family "primary" with a primary metric (22 contrasts x 3 metrics x 3
models = 198 tests); the confirmatory family is confirmatory.csv's rows of family "confirmatory" (36 tests). Each is
one family across models, as `cli analyze` forms them (fdr_family: all). The BY-adjusted p-value is the BH one with
m replaced by m * c(m), c(m) = 1 + 1/2 + ... + 1/m, over the rows with a p-value; rows without one keep NaN and are not
rejected. Writes by_f1.csv and by_confirmatory.csv: the family's rows with p_by and reject_by (q = 0.05) added beside
`cli analyze`'s BH columns (p_adj, reject).
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)


def by_adjust(pvalues) -> np.ndarray:
    p = np.asarray(pvalues, dtype=float)
    out = np.full(len(p), np.nan)
    ok = ~np.isnan(p)
    m = int(ok.sum())
    if not m:
        return out
    c = float(np.sum(1.0 / np.arange(1, m + 1)))
    ps = p[ok]
    order = np.argsort(ps, kind="mergesort")
    ranked = ps[order] * m * c / np.arange(1, m + 1)
    adj_sorted = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1.0)
    adj = np.empty(m)
    adj[order] = adj_sorted
    out[ok] = adj
    return out


def _with_by(table: pd.DataFrame, q: float) -> pd.DataFrame:
    table = table.reset_index(drop=True).copy()
    table["p_by"] = by_adjust(table["p"])
    table["reject_by"] = (table["p_by"] <= q).fillna(False).astype(bool)
    return table


def by_tables(contrasts: pd.DataFrame, confirmatory: pd.DataFrame, q: float = 0.05) -> "tuple[pd.DataFrame, pd.DataFrame]":
    f1 = contrasts[(contrasts["family"] == "primary") & pd.Series(runio.as_bool(contrasts["primary_metric"]),
                                                                  index=contrasts.index)]
    conf = confirmatory[confirmatory["family"] == "confirmatory"]
    return _with_by(f1, q), _with_by(conf, q)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--analysis", type=Path, required=True, help="a directory with contrasts.csv and confirmatory.csv")
    ap.add_argument("--q", type=float, default=0.05)
    ap.add_argument("--out", type=Path, help="default: <analysis>/../by-<UTC stamp>")
    args = ap.parse_args(argv)
    src = args.analysis.resolve()
    has_conf = (src / "confirmatory.csv").exists()      # `cli analyze` writes it only when the config has the family
    confirmatory = pd.read_csv(src / "confirmatory.csv") if has_conf else pd.DataFrame(columns=["family", "p"])
    f1, conf = by_tables(pd.read_csv(src / "contrasts.csv"), confirmatory, args.q)
    out = args.out or src.parent / f"by-{runio.utc_stamp()}"
    record = {"written_by": "scripts/multiplicity.py", "created_utc": runio.utc_now(), "analysis": runio.rel(src),
              "contrasts_sha256": runio.sha256_file(src / "contrasts.csv"),
              "confirmatory": runio.sha256_file(src / "confirmatory.csv") if has_conf else "absent",
              "script_sha256": runio.sha256_file(__file__), "q": args.q,
              "f1_tests": int(f1["p"].notna().sum()), "confirmatory_tests": int(conf["p"].notna().sum())}
    files = {"by_f1.csv": f1.to_csv(index=False), "record.json": runio.record_text(record)}
    if has_conf:
        files["by_confirmatory.csv"] = conf.to_csv(index=False)
    runio.write_dir(out, files)
    print(f"Benjamini-Yekutieli -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
