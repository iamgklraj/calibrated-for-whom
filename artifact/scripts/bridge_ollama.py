"""The Ollama bridge check: the G4 check's requests again on the Ollama version the main run will use, against the
G4 check's run on the pilot's version (0.33.3). results/bridge-ollama/<UTC stamp>/. CPU only; reads two saved runs.

    python3 scripts/bridge_ollama.py [--old results/p02-pilot-g4-check/20261026T003224Z]
        [--new results/p02-bridge-ollama/<stamp>] [--out-root results]

``make bridge-ollama`` (GPU, about 25 minutes) runs configs/pilot_g4_check.yaml from an empty cache at the pilot's
4,096-token context, then this script. Fixed before that run (2026-11-16), per main model, paired by question:
* the share of main replies identical in text (they are greedy and seeded): reported;
* the share with a parsed answer: **flagged** if the new version's is more than 0.02 below the old one's;
* the share cut at the reply limit: **flagged** above G1's 0.02;
* accuracy among scored items, both versions: reported;
* seconds per main reply and per grader call (summary.json call_timing): **flagged** if the new version is more
  than 10% slower, since G7's projection rests on the old version's timing.
No flag: the main run goes ahead on the new version, and the change is disclosed. Any flag: the author decides
between pinning the pilot's version and going ahead with the flag disclosed.
"""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir, read_jsonl  # noqa: E402

PARSE_DROP_MAX = 0.02
TRUNCATED_MAX = 0.02             # G1's truncated_max (scripts/pilot_gates.THRESHOLDS)
SLOWER_MAX = 1.10


def _flag(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "1.0")


def _parsed(s: pd.Series) -> pd.Series:
    return s.map(lambda a: a is not None and not (isinstance(a, float) and pd.isna(a)) and str(a).strip() != "")


def compare(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """Per model: the paired main replies of the two versions."""
    rows = []
    for model in sorted(set(old["model"]) & set(new["model"])):
        o = old[(old["model"] == model) & old["error"].isna()].set_index("qid")
        n = new[(new["model"] == model) & new["error"].isna()].set_index("qid")
        both = sorted(set(o.index) & set(n.index))
        o, n = o.loc[both], n.loc[both]
        parsed_o, parsed_n = float(_parsed(o["answer"]).mean()), float(_parsed(n["answer"]).mean())
        trunc_o = float((o["stop_reason"] == "length").mean())
        trunc_n = float((n["stop_reason"] == "length").mean())
        acc = lambda d: float(pd.to_numeric(d.loc[d["attempted"].map(_flag), "correct"], errors="coerce").mean())
        rows.append({"model": model, "n_paired": len(both),
                     "identical_reply_share": float((o["reply"].astype(str) == n["reply"].astype(str)).mean()),
                     "identical_answer_share": float((o["answer"].astype(str) == n["answer"].astype(str)).mean()),
                     "answer_parsed_old": parsed_o, "answer_parsed_new": parsed_n,
                     "truncated_old": trunc_o, "truncated_new": trunc_n,
                     "accuracy_old": acc(o), "accuracy_new": acc(n),
                     "flag_parsing": parsed_n < parsed_o - PARSE_DROP_MAX,
                     "flag_truncation": trunc_n > TRUNCATED_MAX})
    return pd.DataFrame(rows)


def timing(old: dict, new: dict) -> pd.DataFrame:
    """Seconds per call of each kind, old and new version (summary.json call_timing)."""
    rows = []
    for model in sorted(set(old) & set(new)):
        for kind in sorted(set(old[model]) & set(new[model])):
            o, n = old[model][kind], new[model][kind]
            spc_o = o["seconds"] / o["calls"] if o["calls"] else float("nan")
            spc_n = n["seconds"] / n["calls"] if n["calls"] else float("nan")
            ratio = spc_n / spc_o if spc_o else float("nan")
            rows.append({"model": model, "kind": kind, "calls_old": o["calls"], "calls_new": n["calls"],
                         "seconds_per_call_old": spc_o, "seconds_per_call_new": spc_n, "ratio": ratio,
                         "flag_slower": bool(ratio > SLOWER_MAX)})
    return pd.DataFrame(rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--old", type=Path, default=PROJECT / "results/p02-pilot-g4-check/20261026T003224Z")
    ap.add_argument("--new", type=Path, default=None, help="default: the latest results/p02-bridge-ollama/ run")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)
    new = args.new or max((PROJECT / "results/p02-bridge-ollama").glob("*"), default=None)
    if new is None:
        raise SystemExit("no bridge run under results/p02-bridge-ollama/ (make bridge-ollama)")
    load = lambda run: pd.DataFrame(read_jsonl(run / "responses.jsonl"))
    summary = lambda run: json.loads((run / "summary.json").read_text(encoding="utf-8"))
    cmp_t = compare(load(args.old), load(new))
    time_t = timing(summary(args.old)["call_timing"], summary(new)["call_timing"])
    flags = {"parsing": bool(cmp_t["flag_parsing"].any()), "truncation": bool(cmp_t["flag_truncation"].any()),
             "slower": bool(time_t["flag_slower"].any())}
    decision = {"old": str(args.old), "new": str(new), "flags": flags, "any_flag": any(flags.values()),
                "rule": "no flag: go ahead on the new version and disclose it; any flag: the author decides",
                "thresholds": {"parse_drop_max": PARSE_DROP_MAX, "truncated_max": TRUNCATED_MAX,
                               "slower_max": SLOWER_MAX}}
    rd = RunDir(str(args.out_root), "bridge-ollama", config={"old": str(args.old), "new": str(new)})
    cmp_t.to_csv(rd.file("replies.csv"), index=False)
    time_t.to_csv(rd.file("timing.csv"), index=False)
    rd.save_json("decision.json", decision)
    print(f"bridge written to {rd.path}: flags {flags}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
