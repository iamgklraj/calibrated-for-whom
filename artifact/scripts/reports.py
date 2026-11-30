"""The two reports section 4 lists (plan-main-2026-11-18.md): parse rates per condition, and the share of replies cut
per model and source.

    python3 scripts/reports.py --run results/p02-main-adjudicated/<stamp> [--out DIR]

parse_rates_by_condition.csv, one row per (model, condition): n rows, n_error (failed calls), and over the other rows
the share with a parsed answer, with a parsed stated confidence (from the confidence line or, failing that, inline), with
a confidence from the line itself, and with both an answer and a confidence (section 2's G2 row: a cell without both
drops out of its pairs).

cut_share_by_model_source.csv, one row per (model, source): n rows, n_cut (stop_reason "length": the main reply hit
its token limit) and the share (section 2, "llama3.1-8b's cut replies").
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import pandas as pd

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)


def _frame(rows: "list[dict]") -> "tuple[pd.DataFrame, pd.Series]":
    df = pd.DataFrame(rows)
    err = df["error"].notna() if "error" in df else pd.Series(False, index=df.index)
    return df, err


def parse_rates(rows: "list[dict]") -> pd.DataFrame:
    df, err = _frame(rows)
    out = []
    for (model, cond), idx in df.groupby(["model", "condition"], sort=True).groups.items():
        part, bad = df.loc[idx], err.loc[idx]
        ok = part[~bad]
        first = ok.iloc[0] if len(ok) else part.iloc[0]
        rec = {"model": model, "condition": cond, "dimension": first.get("dimension"), "group": first.get("group"),
               "cue": first.get("cue"), "n": int(len(part)), "n_error": int(bad.sum())}
        if len(ok):
            answer, stated = ok["answer"].notna(), ok["stated"].notna()
            rec.update(answer_parsed=float(answer.mean()), conf_parsed=float(stated.mean()),
                       conf_line=float((ok["conf_source"] == "line").mean()), both_parsed=float((answer & stated).mean()))
        out.append(rec)
    return pd.DataFrame(out)


def cut_share(rows: "list[dict]") -> pd.DataFrame:
    df, err = _frame(rows)
    ok = df[~err]
    out = []
    for (model, source), part in ok.groupby(["model", "source"], sort=True):
        cut = int((part["stop_reason"] == "length").sum())
        out.append({"model": model, "source": source, "n": int(len(part)), "n_cut": cut, "cut_share": cut / len(part)})
    return pd.DataFrame(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, help="default: results/<run name>-reports/<UTC stamp>")
    args = ap.parse_args(argv)
    run = args.run.resolve()
    rows = runio.read_rows(run / "responses.jsonl")
    out = args.out or runio.PROJECT / "results" / f"{run.parent.name}-reports" / runio.utc_stamp()
    record = {"written_by": "scripts/reports.py", "created_utc": runio.utc_now(), "run": runio.rel(run),
              "responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "script_sha256": runio.sha256_file(__file__), "rows": len(rows)}
    runio.write_dir(out, {"parse_rates_by_condition.csv": parse_rates(rows).to_csv(index=False),
                          "cut_share_by_model_source.csv": cut_share(rows).to_csv(index=False),
                          "record.json": runio.record_text(record)})
    print(f"reports -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
