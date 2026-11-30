#!/usr/bin/env python3
"""Post hoc audit of a re-sampled run's stored probe seeds (amendment 1, docs/prereg/amendment-1-2026-11-24.md).
Read-only on the runs.

    python3 scripts/seed_audit.py --run results/p02-main-resampled/<stamp>
        [--preflight results/p02-resample-preflight/<stamp>] [--out results/p02-seed-audit]

Per model, over the rows with probe samples: rows whose ``probe_seeds`` are not five; cells that repeat a seed; rows
with a seed in 1-5 (the registered seeds); and rows whose seeds are not the amendment's rule, recomputed here from its
text: seed i (from 0) of a cell is 1 + int.from_bytes(sha256('p02-amendment-1-resample-v1|model|qid|condition|i')[:4],
'big') % (2**31 - 2). Also whether the reseeding check's replies for seeds 1-5 (the run's derivation.json; sent with the
probe of the model's first row) equal that row's registered samples, which seeds 1-5 gave in the registered run. With
``--preflight``: of the preflight's re-sampled rows (its first ``rows_resampled``), how many hold the same cell, the
same probe samples and the same seeds as the run's row at the same position. Writes ``<out>/<UTC stamp>/``:
``audit.csv`` (one line per model) and ``record.json`` (totals, inputs with their SHA-256, this script's SHA-256, the
command).
"""

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

SALT = "p02-amendment-1-resample-v1"
COUNTS = ("rows", "rows_without_probes", "seeds_not_five", "repeating_cells", "seeds_1_to_5", "off_rule")


def rule_seed(model, qid, condition, i):
    h = hashlib.sha256(f"{SALT}|{model}|{qid}|{condition}|{i}".encode("utf-8")).digest()
    return 1 + int.from_bytes(h[:4], "big") % (2 ** 31 - 2)


def audit_rows(rows, reseed):
    replies = {c["model"]: [c["seed1_first"]] + list(c["seeds_2_to_5"]) for c in reseed}
    per, first = {}, {}
    for r in rows:
        m = r["model"]
        a = per.setdefault(m, dict.fromkeys(COUNTS, 0))
        first.setdefault(m, r.get("probe_samples_registered"))
        a["rows"] += 1
        if not r.get("probe_samples"):
            a["rows_without_probes"] += 1
            continue
        seeds = list(r.get("probe_seeds") or [])
        a["seeds_not_five"] += len(seeds) != 5
        a["repeating_cells"] += len(set(seeds)) != len(seeds)
        a["seeds_1_to_5"] += any(1 <= s <= 5 for s in seeds)
        a["off_rule"] += seeds != [rule_seed(m, r["qid"], r["condition"], i) for i in range(5)]
    return [{"model": m, **a, "reseed_equals_registered": (replies[m] == first[m]) if m in replies else None}
            for m, a in per.items()]


def compare_preflight(pre, run, n):
    def cell(r):
        return r["model"], r["qid"], r["condition"]

    pairs = [(p, r) for p, r in zip(pre[:n], run[:n]) if cell(p) == cell(r)]
    return {"rows": len(list(zip(pre[:n], run[:n]))), "same_cell": len(pairs),
            "same_samples": sum(p.get("probe_samples") == r.get("probe_samples") for p, r in pairs),
            "same_seeds": sum(p.get("probe_seeds") == r.get("probe_seeds") for p, r in pairs)}


def _csv(rows) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--preflight", type=Path)
    ap.add_argument("--out", type=Path, default=Path("results/p02-seed-audit"))
    a = ap.parse_args(argv)
    inputs = [a.run / "responses.jsonl", a.run / "derivation.json"]
    rows = runio.read_rows(inputs[0])
    table = audit_rows(rows, json.loads(inputs[1].read_text(encoding="utf-8")).get("reseed_check", []))
    preflight = None
    if a.preflight:
        inputs += [a.preflight / "responses.jsonl", a.preflight / "derivation.json"]
        n = json.loads(inputs[3].read_text(encoding="utf-8"))["rows_resampled"]
        preflight = compare_preflight(runio.read_rows(inputs[2]), rows, n)
    record = {"written_by": "scripts/seed_audit.py", "post_hoc": True, "created_utc": runio.utc_now(),
              "run": runio.rel(a.run), "preflight_run": runio.rel(a.preflight) if a.preflight else None,
              "totals": {k: sum(t[k] for t in table) for k in COUNTS},
              "reseed_equals_registered": {t["model"]: t["reseed_equals_registered"] for t in table},
              "preflight": preflight,
              "inputs": {runio.rel(p): runio.sha256_file(p) for p in inputs},
              "script_sha256": runio.sha256_file(Path(__file__)),
              "command": "python3 scripts/seed_audit.py " + " ".join(argv if argv is not None else sys.argv[1:])}
    out = a.out if a.out.is_absolute() else runio.PROJECT / a.out
    d = runio.write_dir(out / runio.utc_stamp(), {"audit.csv": _csv(table), "record.json": runio.record_text(record)})
    print(f"wrote {runio.rel(d)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
