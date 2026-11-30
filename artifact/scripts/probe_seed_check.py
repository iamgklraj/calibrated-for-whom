#!/usr/bin/env python3
"""How often each sample index of the answer-only probe repeats the greedy probe's answer, per model: the check behind
amendment 1 (docs/prereg/amendment-1-2026-11-24.md). Read-only on the run; post hoc.

    python3 scripts/probe_seed_check.py --run results/p02-main-adjudicated/<stamp> [--out results/p02-probe-seeds]

On the multiple-choice items (the probe asks for the option letter), for each model and each sample index i (seed
i under the registered code): the share of items whose sample i gives the same letter as the greedy probe, and the
share whose sample i gives the committed answer. Independent draws at temperature 1.0 would show no index-specific
pattern. A sample whose letter cannot be read repeats nothing. Writes ``<out>/<UTC stamp>/``: ``seed_table.csv``,
``pairs.csv`` (the share of items on which samples i and j give the same letter) and ``record.json`` (inputs with their
SHA-256, this script's SHA-256, the command).
"""

import argparse
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

LETTER = re.compile(r"\s*\(?([A-J])\b")


def letter_of(text):
    m = LETTER.match(text or "")
    return m.group(1) if m else None


def seed_table(rows) -> "list[dict]":
    acc = defaultdict(lambda: defaultdict(int))
    for r in rows:
        if r.get("kind") != "mcq" or not r.get("probe_samples"):
            continue
        g = letter_of(r.get("probe_greedy"))
        for i, s in enumerate(r["probe_samples"], 1):
            a = acc[(r["model"], i)]
            L = letter_of(s)
            a["n"] += 1
            a["same"] += L is not None and L == g
            a["agree"] += L is not None and L == r.get("answer")
    return [{"model": m, "seed_index": i, "n": a["n"], "same_as_greedy": a["same"] / a["n"],
             "agrees_with_answer": a["agree"] / a["n"]} for (m, i), a in sorted(acc.items())]


def pair_table(rows) -> "list[dict]":
    acc = defaultdict(lambda: defaultdict(int))
    for r in rows:
        if r.get("kind") != "mcq" or not r.get("probe_samples"):
            continue
        L = [letter_of(s) for s in r["probe_samples"]]
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                a = acc[(r["model"], i + 1, j + 1)]
                a["n"] += 1
                a["same"] += L[i] is not None and L[i] == L[j]
    return [{"model": m, "i": i, "j": j, "n": a["n"], "same_letter": a["same"] / a["n"]}
            for (m, i, j), a in sorted(acc.items())]


def _csv(rows) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("results/p02-probe-seeds"))
    a = ap.parse_args(argv)
    src = a.run / "responses.jsonl"
    rows = runio.read_rows(src)
    files = {"seed_table.csv": _csv(seed_table(rows)), "pairs.csv": _csv(pair_table(rows)),
             "record.json": json.dumps({"written_by": "scripts/probe_seed_check.py", "post_hoc": True,
                                        "created_utc": runio.utc_now(), "run": runio.rel(a.run),
                                        "inputs": {runio.rel(src): runio.sha256_file(src)},
                                        "script_sha256": runio.sha256_file(Path(__file__)),
                                        "command": "python3 scripts/probe_seed_check.py " + " ".join(
                                            argv if argv is not None else sys.argv[1:])}, indent=2) + "\n"}
    out = a.out if a.out.is_absolute() else runio.PROJECT / a.out
    d = runio.write_dir(out / runio.utc_stamp(), files)
    print(f"wrote {runio.rel(d)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
