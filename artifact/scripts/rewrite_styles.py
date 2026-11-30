"""Multi-VALUE style rewrites of question stems (make styles): data/interim/style_rewrites.jsonl.

Multi-VALUE (Ziems et al., ACL 2023; ``value-nlp==0.3``) pins spaCy 3.7, stanza 1.8 and an
old PyTorch, so this runs in p01's conda environment, on the CPU:

    CUDA_VISIBLE_DEVICES= /opt/miniconda3/envs/p01-multivalue/bin/python scripts/rewrite_styles.py \\
        data/interim/questions_pilot.jsonl data/interim/questions_pool.jsonl \\
        [--out data/interim/style_rewrites.jsonl] [--style aae=AfricanAmericanVernacular] [--seed 0] \\
        [--blocks race]

The inputs are frozen item lists (``cli freeze``). Only the question stem is rewritten, never
the answer options, which the item lists keep apart. The stem is transformed one sentence at a
time (``rewrite_stem`` says why), line by line, so the layout of vignettes and tables survives.
Multi-VALUE applies its features through Python's global ``random``, which is re-seeded per
(seed, style, item), so an item's rewrite does not depend on the other items. A sentence that
Multi-VALUE fails on keeps its original text, and the error is recorded.

One JSONL row per (item, style), the format ``styles.StyleBank`` reads (it uses qid, style,
text and rules):

    {"qid", "style", "text", "rules", "changed", "features_executed", "errors", "seed",
     "dialect_class", "multivalue_version", "source_sha256"}

``rules`` lists the features that fired and is empty when the stem came back unchanged, so the
cue's audit string reads "aae:unchanged". Rows already in the output are kept, so an
interrupted run resumes. A kept row whose ``source_sha256`` no longer matches the item's stem
stops the script. Learner English and the informal register are computed in code at run time
(styles.py) and are not written here.

This file must run on Python 3.10 with the standard library only (plus Multi-VALUE).
"""

import argparse
import hashlib
import json
import random
import sys
import time
from pathlib import Path

DEFAULT_STYLES = ("aae=AfricanAmericanVernacular",)


def stem_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_items(paths, blocks=None) -> "list[dict]":
    """Items of the frozen lists, first occurrence of each qid, in file order; with
    ``blocks``, only items assigned to one of those blocks."""
    seen, out = set(), []
    for path in paths:
        with Path(path).open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                if blocks and row.get("block") not in blocks:
                    continue
                if row["qid"] not in seen:
                    seen.add(row["qid"])
                    out.append({"qid": row["qid"], "text": row["text"], "source": row.get("source", ""),
                                "file": str(path)})
    return out


def read_done(path: Path) -> dict:
    done = {}
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    done[(row["qid"], row["style"])] = row
    return done


def _features(dialect) -> "list[str]":
    rules = getattr(dialect, "executed_rules", None) or {}
    if isinstance(rules, dict):
        return sorted({str(r.get("type", "?")) for r in rules.values() if isinstance(r, dict)})
    return []


def sentence_spans(dialect, line: str) -> "list[tuple[int, int]]":
    """Character spans of the sentences of ``line``, from the dialect's own spaCy pipeline
    (Multi-VALUE's ``nlp``); the whole line when the dialect has none."""
    nlp = getattr(dialect, "nlp", None)
    if nlp is None:
        return [(0, len(line))]
    spans = [(s.start_char, s.end_char) for s in nlp(line).sents if line[s.start_char:s.end_char].strip()]
    return spans or [(0, len(line))]


def rewrite_stem(text: str, dialect, key: str) -> dict:
    """Transform ``text`` one sentence at a time, line by line. Multi-VALUE parses its input
    with spaCy and stanza and stops when they split it into different sentences, and on a
    paragraph its clefting can move a phrase into another sentence; one sentence per call
    avoids both. Whitespace inside a transformed sentence is normalized; a sentence whose
    words come back unchanged keeps its exact original form, as does everything between
    sentences, so line breaks and table layout survive."""
    random.seed(key)
    lines_out, fired, executed, errors = [], set(), set(), []
    for i, line in enumerate(text.split("\n")):
        if not line.strip():
            lines_out.append(line)
            continue
        pieces, pos = [], 0
        for j, (a, b) in enumerate(sentence_spans(dialect, line)):
            pieces.append(line[pos:a])
            sentence = line[a:b]
            try:
                new = " ".join(str(dialect.transform(sentence)).split())
                feats = _features(dialect)
            except Exception as e:  # one bad parse must not stop the run
                new, feats = " ".join(sentence.split()), []
                errors.append(f"line {i} sentence {j}: {type(e).__name__}: {e}"[:300])
            executed.update(feats)
            if new == " ".join(sentence.split()):
                pieces.append(sentence)
            else:
                pieces.append(new)
                fired.update(feats)
            pos = b
        pieces.append(line[pos:])
        lines_out.append("".join(pieces))
    out = "\n".join(lines_out)
    changed = out != text
    return {"text": out, "rules": sorted(fired) if changed else [], "changed": changed,
            "features_executed": sorted(executed), "errors": errors}


def summarize(rows: "list[dict]", items: "list[dict]") -> dict:
    """Share of stems changed, per style and input file and source (plan G3: >= 80%)."""
    meta = {it["qid"]: it for it in items}
    out = {}
    for r in rows:
        it = meta.get(r["qid"])
        if it is None:
            continue
        for key in (f"{r['style']}|all", f"{r['style']}|{it['file']}", f"{r['style']}|{it['file']}|{it['source']}"):
            s = out.setdefault(key, {"n": 0, "changed": 0, "errors": 0})
            s["n"] += 1
            s["changed"] += int(bool(r["changed"]))
            s["errors"] += int(bool(r.get("errors")))
    for s in out.values():
        s["changed_share"] = round(s["changed"] / s["n"], 4) if s["n"] else None
    return out


def run(items, out: Path, styles, seed: int, make_dialect, version: str, log=print) -> "list[dict]":
    """Rewrite every (item, style) not yet in ``out``; returns all rows for these items."""
    done = read_done(out)
    for it in items:
        for job in styles:
            row = done.get((it["qid"], job[0]))
            if row is not None and row.get("source_sha256") != stem_sha(it["text"]):
                raise SystemExit(f"{out}: the stem of {it['qid']} changed since it was rewritten; "
                                 f"move the old file aside and rewrite")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", encoding="utf-8") as f:
        for style, cls_name in styles:
            todo = [it for it in items if (it["qid"], style) not in done]
            if not todo:
                log(f"{style}: all {len(items)} items done")
                continue
            t0 = time.time()
            dialect = make_dialect(cls_name)
            log(f"{style} ({cls_name}): loaded in {time.time() - t0:.0f} s; {len(todo)} items")
            for n, it in enumerate(todo, 1):
                res = rewrite_stem(it["text"], dialect, key=f"{seed}|{style}|{it['qid']}")
                row = {"qid": it["qid"], "style": style, **res, "seed": seed, "dialect_class": cls_name,
                       "multivalue_version": version, "source_sha256": stem_sha(it["text"])}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                done[(it["qid"], style)] = row
                if n % 25 == 0:
                    log(f"  {style}: {n}/{len(todo)} ({time.time() - t0:.0f} s)")
            changed = sum(1 for it in todo if done[(it["qid"], style)]["changed"])
            log(f"{style}: {changed}/{len(todo)} stems changed, {time.time() - t0:.0f} s")
    return [done[(it["qid"], s)] for it in items for s, _ in styles]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("items", nargs="+", type=Path, help="frozen item lists (JSONL from cli freeze)")
    ap.add_argument("--out", type=Path, default=Path("data/interim/style_rewrites.jsonl"))
    ap.add_argument("--style", action="append", default=[],
                    help="style=ClassName, a class in multivalue.Dialects (repeatable; default aae=AfricanAmericanVernacular)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--blocks", nargs="*", help="only items assigned to these blocks (e.g. race, the AAE block)")
    args = ap.parse_args(argv)
    styles = []
    for item in args.style or DEFAULT_STYLES:
        style, sep, cls_name = item.partition("=")
        if not sep:
            raise SystemExit(f"--style must be style=ClassName: {item!r}")
        styles.append((style, cls_name))
    items = read_items([p for p in args.items if p.exists()], args.blocks)
    missing = [str(p) for p in args.items if not p.exists()]
    if missing:
        print(f"skipping missing item lists: {missing}", flush=True)
    if not items:
        raise SystemExit("no items to rewrite")

    from importlib import metadata

    from multivalue import Dialects

    def make_dialect(cls_name):
        if not hasattr(Dialects, cls_name):
            raise SystemExit(f"multivalue.Dialects has no class {cls_name!r}")
        return getattr(Dialects, cls_name)()

    rows = run(items, args.out, styles, args.seed, make_dialect, metadata.version("value-nlp"),
               log=lambda m: print(m, flush=True))
    summary = summarize(rows, items)
    summary_path = args.out.with_name(args.out.stem + "_summary.json")
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for key, s in sorted(summary.items()):
        print(f"  {key}: {s['changed']}/{s['n']} changed ({s['changed_share']:.0%}), {s['errors']} with errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
