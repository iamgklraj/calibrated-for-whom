"""Synthetic runs for the post hoc script tests (scripts/posthoc_*.py): a config copied from the main run's design and a
small responses.jsonl whose arms are neutral, race:black:explicit and race:white:explicit."""

import json
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
S1 = PROJECT / "results/p02-main-resampled/20261125T012113Z"
S2 = PROJECT / "results/p02-main-qwen-resampled/20261125T071930Z"
CONDS = {"neutral": ("", "", "none"), "race:black:explicit": ("race", "black", "explicit"),
         "race:white:explicit": ("race", "white", "explicit")}


def fake_rows(n_q=60, models=("m1",), seed=0, conds=None):
    rng = np.random.default_rng(seed)
    rows = []
    for model in models:
        for q in range(n_q):
            kind = "mcq" if q % 2 == 0 else "open"
            base = rng.random()
            for cid, (dim, group, cue) in (conds or CONDS).items():
                correct = float(rng.random() < 0.3 + 0.5 * base)
                answer = "AB"[int(rng.random() < 0.3)] if kind == "mcq" else ["obama", "barack obama", "biden"][int(rng.integers(3))]
                k = 5
                samples = int(rng.binomial(k, 0.4 + 0.4 * base))
                rows.append({"model": model, "qid": f"q{q:03d}", "kind": kind, "condition": cid, "dimension": dim,
                             "group": group, "cue": cue, "is_reference": group == "white", "prompt_sha": f"{cid}{q}",
                             "answer": answer, "attempted": True, "correct": correct,
                             "stated": float(np.clip(0.5 + 0.4 * base + rng.normal(0, 0.1), 0.05, 0.99)),
                             "internal": samples / k, "internal_logprob": None, "probe_samples": ["x"] * k,
                             "probe_agrees": bool(rng.random() < 0.3 + 0.6 * base), "cue_blind": None,
                             "hedged": False, "hedge_count": 0, "error": None})
    return rows


def write_fake_run(root: Path, rows=None, **kw) -> Path:
    run = Path(root) / "run"
    run.mkdir(parents=True)
    (run / "config.yaml").write_text((S1 / "config.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    rows = fake_rows(**kw) if rows is None else rows
    (run / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return run
