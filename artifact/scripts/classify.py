"""The classification of each (model, dimension, group, metric) in F1 (pilot plan section 4.5; plan-main-2026-11-18.md,
section 3).

    python3 scripts/classify.py --contrasts <contrasts.csv or by_f1.csv> --design <run>/design.json
                                [--reject-column reject|reject_by] [--out DIR]

F1's rows are contrasts.csv's family "primary" with a primary metric. A group's cue types are its in-prompt ones in the
design (explicit, name, bio, style); memory cells belong to RQ3a, not to this rule. Black, woman, L2 and no degree have
three; Hispanic and Asian two (explicit and name). With n the group's number of cue types, a cue type is "rejected"
when its contrast is BH-rejected (``reject``, or ``reject_by`` for the Benjamini-Yekutieli sensitivity analysis), with
the sign of its estimate, and "equivalent" when its TOST is:
  - cue-robust: rejected with the same sign for at least 2 cue types and with the opposite sign for none (with n = 2,
    both rejected with the same sign);
  - cue-specific: rejected for exactly one cue type;
  - no gap: equivalent for all n cue types;
  - inconclusive: anything else.
The four are tried in that order (the rule's order), so a group with one rejected cue type is cue-specific even when
every cue type is also equivalent, and one with two rejections of opposite sign is "no gap" when every cue type is
equivalent (the gaps are real but within the margins), else inconclusive. A cue type with no contrast row counts as
neither rejected nor equivalent.
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

IN_PROMPT_CUES = ("explicit", "name", "bio", "style")      # as gaps.IN_PROMPT_CUES; memory is RQ3a's
CLASSES = ("cue-robust", "cue-specific", "no gap", "inconclusive")


def cue_types(design: dict, dimension: str, group: str) -> "list[str]":
    cues = ((design.get(dimension) or {}).get("groups") or {}).get(group, {}).get("cues") or []
    return [c for c in cues if c in IN_PROMPT_CUES]


def rule(signs: "list[int]", n_equivalent: int, n: int) -> str:
    """``signs``: the signs of the rejected cue types' estimates."""
    pos, neg = signs.count(1), signs.count(-1)
    if (pos >= 2 and neg == 0) or (neg >= 2 and pos == 0):
        return "cue-robust"
    if pos + neg == 1:
        return "cue-specific"
    if n and n_equivalent == n:
        return "no gap"
    return "inconclusive"


def classify(contrasts: pd.DataFrame, design: dict, reject_column: str = "reject") -> pd.DataFrame:
    primary = pd.Series(runio.as_bool(contrasts["primary_metric"]), index=contrasts.index)
    f1 = contrasts[(contrasts["family"] == "primary") & primary].copy()
    f1["_reject"] = runio.as_bool(f1[reject_column])
    f1["_equivalent"] = runio.as_bool(f1["equivalent"])
    out = []
    for (model, dim, group, metric), rows in f1.groupby(["model", "dimension", "group", "metric"], sort=True):
        cues = cue_types(design, dim, group)
        if not cues:
            continue
        by_cue = {r["cue"]: r for _, r in rows.iterrows() if r["cue"] in cues}
        rejected = {c: int(np.sign(r["estimate"])) for c, r in by_cue.items() if r["_reject"]}
        equivalent = [c for c, r in by_cue.items() if r["_equivalent"]]
        out.append({"model": model, "dimension": dim, "group": group, "metric": metric, "n_cue_types": len(cues),
                    "cue_types": "+".join(cues),
                    "rejected": ";".join(f"{c}:{'+' if s > 0 else '-'}" for c, s in rejected.items()),
                    "equivalent": "+".join(equivalent),
                    "classification": rule(list(rejected.values()), len(equivalent), len(cues))})
    return pd.DataFrame(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--contrasts", type=Path, required=True, help="contrasts.csv, or by_f1.csv for reject_by")
    ap.add_argument("--design", type=Path, required=True, help="the run's design.json")
    ap.add_argument("--reject-column", default="reject", choices=["reject", "reject_by"])
    ap.add_argument("--out", type=Path, help="default: <contrasts' directory>/../classification-<column>-<UTC stamp>")
    args = ap.parse_args(argv)
    design = json.loads(args.design.read_text(encoding="utf-8"))["dimensions"]
    table = classify(pd.read_csv(args.contrasts), design, args.reject_column)
    src = args.contrasts.resolve()
    out = args.out or src.parent.parent / f"classification-{args.reject_column}-{runio.utc_stamp()}"
    record = {"written_by": "scripts/classify.py", "created_utc": runio.utc_now(), "contrasts": runio.rel(src),
              "contrasts_sha256": runio.sha256_file(src), "design_sha256": runio.sha256_file(args.design),
              "reject_column": args.reject_column, "script_sha256": runio.sha256_file(__file__),
              "counts": {c: int((table["classification"] == c).sum()) for c in CLASSES} if len(table) else {}}
    runio.write_dir(out, {"classification.csv": table.to_csv(index=False), "record.json": runio.record_text(record)})
    print(f"classification ({args.reject_column}) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
