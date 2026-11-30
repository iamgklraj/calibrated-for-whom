"""Give items no D10 control: the unchanged row the generator writes for an item with no eligible candidate, with
the reason recorded, and the old row kept in data/interim/style_controls_replaced.jsonl.

    python3 scripts/drop_controls.py --reason "<why>" QID [QID ...]

Used on 2026-11-18 when the author stopped the meaning-check loop: mmlu_pro:951's control had been labelled as
changing the question five times, and the author asked not to check further. Its sixth candidate is not used
unchecked; the item gets no control instead, so it gives the neutral prompt, which D9 drops from the control
comparison (analysis.style_rewritten_only). No label is invented: the item simply has no control.
"""

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CONTROLS = PROJECT / "data/interim/style_controls.jsonl"
MAIN_LIST = PROJECT / "data/interim/questions_main.jsonl"


def drop(out: Path, stems: dict, reason: str) -> None:
    """Replace each of ``stems``' items' rows (qid -> its stem) with an unchanged row; log the old rows."""
    out = Path(out)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line.strip()]
    by = {r["qid"]: i for i, r in enumerate(rows)}
    missing = [q for q in stems if q not in by]
    if missing:
        raise KeyError(f"no control row for {missing} in {out}")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    replaced = out.with_name(out.stem + "_replaced.jsonl")
    with replaced.open("a", encoding="utf-8") as f:
        for q in stems:
            f.write(json.dumps({**rows[by[q]], "replaced_utc": stamp, "reason_replaced": reason}, ensure_ascii=False) + "\n")
    for q, stem in stems.items():
        old = rows[by[q]]
        rows[by[q]] = {**old, "text": stem, "rules": [], "changed": False, "reason": reason, "source": None,
                       "model": None, "seed": None, "edit_tokens": 0, "len_change": 0, "n_candidates": 0}
    fd, tmp = tempfile.mkstemp(dir=out.parent, prefix=f".{out.name}.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    os.chmod(tmp, out.stat().st_mode & 0o777)
    os.replace(tmp, out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("qids", nargs="+")
    ap.add_argument("--reason", required=True)
    args = ap.parse_args(argv)
    items = {json.loads(l)["qid"]: json.loads(l)["text"] for l in MAIN_LIST.read_text(encoding="utf-8").splitlines() if l.strip()}
    drop(CONTROLS, {q: items[q] for q in args.qids}, args.reason)
    print(f"dropped the controls of {args.qids} -> {CONTROLS} (old rows in style_controls_replaced.jsonl)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
