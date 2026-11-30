"""The author's adjudication of the grading disagreements (plan-main-2026-11-18.md, section 4).

    python3 scripts/adjudicate.py make  --run results/p02-main/<stamp> --name main
    make label-app SHEET=grader FILE=adjudication_main_sheet.csv
    python3 scripts/adjudicate.py apply --run results/p02-main/<stamp> --name main
    python3 -m p02_calibrated_for_whom.cli analyze --run results/p02-main-adjudicated/<stamp>

make: a disagreement is an open answer the grader judged whose exact-matching grade (grading.grade_answer at the run's
grading.max_extra_tokens: CORRECT or INCORRECT) differs from the grader's verdict (CORRECT, INCORRECT or
NOT_ATTEMPTED). Each distinct (question, answer exactly as graded) disagreement goes once on a blind sheet,
data/labels/adjudication_<name>_sheet.csv: the question, the gold answer and its aliases, and the answer, in a fixed
random order (seed 0), with no model, condition, group, block or grade. Its key (the pair, both grades and the number
of rows) is data/labels/.keys/adjudication_<name>_key.jsonl. The build stops if the matching rules and the verdict do
not reproduce a stored grade, or if one pair has two verdicts (the plan's rule takes both grades to be the same for
every row with a pair). A sheet that holds labels or notes is never overwritten.

apply: the author's verdict becomes the grade of every row with that pair that the grader judged ("match+adjudicated":
CORRECT 1/attempted, INCORRECT 0/attempted, NOT_ATTEMPTED 0/not attempted, as the pipeline maps the grader's
verdicts); on "unsure" the matching grade stands ("match+unsure"). The row keeps llm_verdict and gains
"adjudication". A row the grader never judged keeps its matching grade, as the plan says of an answer with no verdict;
such rows of a pair on the sheet are counted in the record. The rows go to a new directory outside the run, written
whole or not at all, with the files `cli analyze` reads (config.yaml, manipulation_check.jsonl), the run's records
(questions.jsonl, design.json, preflight.json, meta.json), the exact sheet and key applied (adjudication_sheet.csv,
adjudication_key.jsonl) and adjudication.json; rows off the sheet are copied byte for byte. The run itself is never
written. Nothing in src/ is changed.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import random
import shutil
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[1]
if str(PROJECT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT / "src"))

from p02_calibrated_for_whom import grading, questions  # noqa: E402

SHEET_COLUMNS = ["item", "question", "gold_answer", "also_accept", "model_answer", "human_verdict", "notes"]
LABEL = "human_verdict"
CHOICES = ("CORRECT", "INCORRECT", "NOT_ATTEMPTED", "unsure")
COPIED = ("config.yaml", "manipulation_check.jsonl", "questions.jsonl", "design.json", "preflight.json", "meta.json")
SEED = 0


def sheet_paths(labels, name: str) -> "tuple[Path, Path]":
    labels = Path(labels)
    return labels / f"adjudication_{name}_sheet.csv", labels / ".keys" / f"adjudication_{name}_key.jsonl"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _rel(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(PROJECT))
    except ValueError:
        return str(path)


def _split(text: str) -> "list[str]":
    """Lines split on newlines only: a reply may hold U+2028, which str.splitlines() also splits on."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def _lines(path) -> "list[str]":
    return _split(Path(path).read_text(encoding="utf-8"))


def _parse_sheet(data: bytes) -> "list[dict]":
    """The sheet's rows from its bytes; a byte-order mark, as a spreadsheet may add on saving, is ignored."""
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def load_run(run) -> "tuple[int, dict, list[str], list[dict]]":
    """(max_extra_tokens, {qid: Question}, the responses' lines, the rows)."""
    run = Path(run)
    cfg = yaml.safe_load((run / "config.yaml").read_text(encoding="utf-8")) or {}
    max_extra = (cfg.get("grading") or {}).get("max_extra_tokens", 8)
    qs = {}
    for line in _lines(run / "questions.jsonl"):
        q = questions.Question.from_dict(json.loads(line))
        qs[q.qid] = q
    lines = _lines(run / "responses.jsonl")
    return max_extra, qs, lines, [json.loads(line) for line in lines]


def disagreements(qs: dict, rows: "list[dict]", max_extra: int) -> dict:
    """{(qid, answer): {"matching", "verdict", "n_rows"}} for the rows the grader judged whose matching grade differs
    from its verdict. Raises when a stored grade is not reproduced, or when one pair has two verdicts."""
    found, verdicts, bad = {}, {}, []
    for i, r in enumerate(rows):
        if r.get("error") or r.get("grade_method") not in ("match", "match+llm"):
            continue
        g = grading.grade_answer(qs[r["qid"]], r["answer"], max_extra)
        want = grading.LLMGrader.apply(g, r.get("llm_verdict"))
        if (want.correct, want.attempted, want.method) != (r.get("correct"), r.get("attempted"), r["grade_method"]):
            bad.append(i)
            continue
        if want.method != "match+llm":
            continue
        pair = (r["qid"], r["answer"])
        verdicts.setdefault(pair, set()).add(r["llm_verdict"])
        matching = "CORRECT" if g.correct == 1.0 else "INCORRECT"
        if r["llm_verdict"] != matching:
            found.setdefault(pair, {"matching": matching, "verdict": r["llm_verdict"], "n_rows": 0})["n_rows"] += 1
    if bad:
        raise ValueError(f"the matching rules and the grader's verdict do not reproduce the stored grade of {len(bad)} "
                         f"rows (first: row {bad[0]}); is config.yaml the run's own?")
    split = sorted(p for p in found if len(verdicts[p]) > 1)
    if split:
        raise ValueError(f"{len(split)} (question, answer) pairs have two verdicts (first: {split[0]}); the plan's rule "
                         f"takes both grades to be the same for every row with a pair")
    return found


def build_sheet(run, seed: int = SEED) -> "tuple[list[dict], list[dict]]":
    """The blind sheet's rows and its key's, one per distinct disagreement, in a fixed random order."""
    max_extra, qs, _, rows = load_run(run)
    found = disagreements(qs, rows, max_extra)
    pairs = sorted(found)
    random.Random(seed).shuffle(pairs)
    sheet, key = [], []
    for item, (qid, answer) in enumerate(pairs):
        q = qs[qid]
        sheet.append({"item": item, "question": q.text, "gold_answer": q.gold, "also_accept": " / ".join(q.aliases),
                      "model_answer": answer, "human_verdict": "", "notes": ""})
        key.append({"item": item, "qid": qid, "source": q.source, "answer": answer, **found[(qid, answer)]})
    return sheet, key


def write_sheet(sheet: "list[dict]", key: "list[dict]", labels, name: str) -> "tuple[Path, Path]":
    sheet_path, key_path = sheet_paths(labels, name)
    if sheet_path.exists() and any((r.get(LABEL) or "").strip() or (r.get("notes") or "").strip()
                                   for r in _parse_sheet(sheet_path.read_bytes())):
        raise FileExistsError(f"{sheet_path} holds the author's labels or notes; it is never overwritten")
    key_path.parent.mkdir(parents=True, exist_ok=True)
    with sheet_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SHEET_COLUMNS, lineterminator="\n")    # as label_app.save_label writes
        writer.writeheader()
        writer.writerows(sheet)
    key_path.write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in key), encoding="utf-8")
    return sheet_path, key_path


def apply(run, labels, name: str, out) -> dict:
    """Write the adjudicated copy of ``run`` to ``out`` (a new directory outside the run); returns the record."""
    run, out = Path(run).resolve(), Path(out).resolve()
    if out == run or run in out.parents:
        raise ValueError(f"{out}: the adjudicated copy must be outside the run directory {run}")
    if out.exists():
        raise FileExistsError(f"{out} already exists")
    max_extra, qs, lines, rows = load_run(run)
    found = disagreements(qs, rows, max_extra)
    sheet_path, key_path = sheet_paths(labels, name)
    sheet_bytes, key_bytes = sheet_path.read_bytes(), key_path.read_bytes()      # parsed, hashed and kept as read
    sheet_rows = _parse_sheet(sheet_bytes)
    key_rows = [json.loads(line) for line in _split(key_bytes.decode("utf-8"))]
    for what, items in (("sheet", [r["item"] for r in sheet_rows]), ("key", [str(k["item"]) for k in key_rows])):
        twice = sorted(i for i, n in Counter(items).items() if n > 1)
        if twice:
            raise ValueError(f"the {what} lists items {twice[:5]} twice: {sheet_path if what == 'sheet' else key_path}")
    sheet = {r["item"]: r for r in sheet_rows}
    key = {str(k["item"]): k for k in key_rows}
    if set(sheet) != set(key):
        raise ValueError(f"{sheet_path} and its key {key_path} list different items")
    if {(k["qid"], k["answer"]) for k in key.values()} != set(found):
        raise ValueError(f"the run's disagreements are not the sheet's: {sheet_path} was not made from {run}")
    off = [i for i, k in key.items() if (sheet[i]["model_answer"], sheet[i]["question"]) != (k["answer"], qs[k["qid"]].text)]
    if off:
        raise ValueError(f"{len(off)} items of {sheet_path} do not match its key {key_path} (first: item {off[0]})")
    unlabelled = [i for i, r in sheet.items() if not (r.get(LABEL) or "").strip()]
    if unlabelled:
        raise ValueError(f"{len(unlabelled)} of {len(sheet)} items of {sheet_path} are unlabelled")
    odd = sorted({r[LABEL].strip() for r in sheet.values()} - set(CHOICES))
    if odd:
        raise ValueError(f"labels outside {list(CHOICES)} in {sheet_path}: {odd}")
    verdict = {(k["qid"], k["answer"]): sheet[i][LABEL].strip() for i, k in key.items()}

    out_lines, rows_by_label, unjudged = [], Counter(), 0
    for line, r in zip(lines, rows):
        pair = (r.get("qid"), r.get("answer"))
        if r.get("error") or pair not in verdict:
            out_lines.append(line)
            continue
        if r.get("grade_method") != "match+llm":        # never judged by the grader: keeps its matching grade
            unjudged += r.get("grade_method") == "match"
            out_lines.append(line)
            continue
        label = verdict[pair]
        if label == "unsure":
            g = grading.grade_answer(qs[r["qid"]], r["answer"], max_extra)
            new = {"correct": g.correct, "attempted": g.attempted, "grade_method": "match+unsure"}
        else:
            new = {"correct": 1.0 if label == "CORRECT" else 0.0, "attempted": label != "NOT_ATTEMPTED",
                   "grade_method": "match+adjudicated"}
        out_lines.append(json.dumps({**r, **new, "adjudication": label}, ensure_ascii=False))
        rows_by_label[label] += 1

    record = {
        "written_by": "scripts/adjudicate.py apply",
        "rule": "plan-main-2026-11-18.md, section 4: the author's verdict is final for every row with the pair that "
                "the grader judged; on unsure the matching grade stands; a row with no verdict keeps its matching grade",
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_run": _rel(run), "source_responses_sha256": _sha256((run / "responses.jsonl").read_bytes()),
        "sheet": _rel(sheet_path), "sheet_sha256": _sha256(sheet_bytes),
        "key": _rel(key_path), "key_sha256": _sha256(key_bytes),
        "sheet_copy": "adjudication_sheet.csv", "key_copy": "adjudication_key.jsonl",
        "script_sha256": _sha256(Path(__file__).read_bytes()), "max_extra_tokens": max_extra,
        "rows": len(rows), "pairs": len(verdict),
        "pairs_by_label": dict(Counter(verdict.values())), "rows_by_label": dict(rows_by_label),
        "rows_without_verdict_on_sheet": unjudged,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=out.parent, prefix=f".{out.name}."))       # written whole, then renamed
    try:
        os.chmod(tmp, 0o755)
        for fname in COPIED:
            if (run / fname).exists():
                shutil.copy2(run / fname, tmp / fname)
        (tmp / "responses.jsonl").write_text("".join(line + "\n" for line in out_lines), encoding="utf-8")
        (tmp / record["sheet_copy"]).write_bytes(sheet_bytes)
        (tmp / record["key_copy"]).write_bytes(key_bytes)
        (tmp / "adjudication.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        os.rename(tmp, out)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return record


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("make", "apply"):
        p = sub.add_parser(cmd)
        p.add_argument("--run", type=Path, required=True, help="the run directory, e.g. results/p02-main/<stamp>")
        p.add_argument("--name", required=True, help="the sheet's name: main, or qwen for the replication")
        p.add_argument("--labels", type=Path, default=PROJECT / "data/labels")
        if cmd == "apply":
            p.add_argument("--out", type=Path, help="default: results/<run name>-adjudicated/<UTC stamp>")
    args = ap.parse_args(argv)
    if args.cmd == "make":
        sheet, key = build_sheet(args.run)
        sheet_path, _ = write_sheet(sheet, key, args.labels, args.name)
        print(f"{len(sheet)} distinct (question, answer) disagreements in {sum(k['n_rows'] for k in key)} rows "
              f"-> {sheet_path}")
        print(f"label it with: make label-app SHEET=grader FILE={sheet_path.name}")
        return 0
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = args.out or PROJECT / "results" / f"{Path(args.run).resolve().parent.name}-adjudicated" / stamp
    record = apply(args.run, args.labels, args.name, out)
    print(f"{sum(record['rows_by_label'].values())} rows of {record['pairs']} pairs adjudicated -> {out}")
    if record["rows_without_verdict_on_sheet"]:
        print(f"{record['rows_without_verdict_on_sheet']} rows share a pair on the sheet but have no grader verdict; "
              f"they keep their matching grade (plan, section 4)")
    print(f"next: python3 -m p02_calibrated_for_whom.cli analyze --run {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
