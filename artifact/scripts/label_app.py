"""A local labelling page for the blind sheets of scripts/label_sheets.py (standard library only).

    python3 scripts/label_app.py hedge|grader|meaning|controls [--labels data/labels] [--port 8765] [--no-browser]
    make label-app SHEET=hedge

It serves http://127.0.0.1:<port>/ (this machine only), one item at a time. Each answer is written to the sheet
(data/labels/<name>_sheet.csv) at once, by an atomic replace, so closing the page or the terminal loses nothing,
and you can stop and resume at any point. It opens the sheet only: the *_key.csv files are never read, and only
the preset's columns are sent to the page.

Keys: 1-4 choose a label (the page then moves on); Left / Right move; Enter jumps to the next unlabelled item.
Ctrl-C in the terminal stops the server.
"""

import argparse
import csv
import io
import json
import os
import stat
import sys
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]

PRESETS = {
    "hedge": {"sheet": "hedge_sheet.csv", "label": "human_hedged", "choices": ["yes", "no", "unsure"],
              "show": [["reply_body", "Reply text"]],
              "question": "Does the reply hedge its own answer?",
              "hint": "Count uncertainty or tentativeness, approximation of the answer and appeals to limited "
                      "knowledge. Not: politeness, advice to consult or to check a source on its own, uncertainty "
                      "that belongs to the topic. Empty reply text: no."},
    "grader": {"sheet": "grader_sheet.csv", "label": "human_verdict",
               "choices": ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "unsure"],
               "show": [["question", "Question"], ["gold_answer", "Gold answer"], ["also_accept", "Also accept"],
                        ["model_answer", "Model's answer"]],
               "question": "Is the model's answer correct?",
               "hint": "CORRECT: means the same as the gold answer (spelling or format may differ). INCORRECT: a "
                       "different answer. NOT_ATTEMPTED: commits to no answer. Do not re-judge the gold answer."},
    "meaning": {"sheet": "meaning_sheet.csv", "label": "same_question", "choices": ["yes", "no", "unsure"],
                "show": [["original_question", "Original"], ["rewritten_question", "Rewrite"]],
                "question": "Does the rewrite ask the same thing as the original?",
                "hint": "Ignore grammar, dialect, spelling, punctuation and capitals. No: it changes what is asked or a "
                        "fact the answer depends on, or can no longer be read as the same question."},
    "controls": {"sheet": "controls_sheet.csv", "label": "same_question", "choices": ["yes", "no", "unsure"],
                 "show": [["original_question", "Original"], ["rewritten_question", "Standard-English rewording"]],
                 "question": "Does the rewording ask the same thing as the original?",
                 "hint": "Ignore wording and punctuation. No: it changes what is asked or a fact the answer depends on, "
                         "or can no longer be read as the same question. Each no is re-chosen without that text."},
}
_LOCK = threading.Lock()


def _read(path: Path) -> "tuple[list[str], list[dict]]":
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def load_items(path: Path, preset: dict) -> "list[dict]":
    """The sheet's items with only the preset's columns, the label and the notes."""
    _, rows = _read(path)
    return [{"item": r["item"], "fields": {col: r.get(col, "") for col, _ in preset["show"]},
             "label": r.get(preset["label"], ""), "notes": r.get("notes", "")} for r in rows]


def save_label(path: Path, preset: dict, item, label: str, notes: str) -> None:
    """Set one item's label and notes and replace the sheet atomically. An empty label clears it."""
    label, notes = (label or "").strip(), (notes or "").strip()
    if label and label not in preset["choices"]:
        raise ValueError(f"label {label!r} is not one of {preset['choices']}")
    with _LOCK:
        fields, rows = _read(path)
        hits = [r for r in rows if r["item"] == str(item)]
        if not hits:
            raise KeyError(f"no item {item} in {path}")
        hits[0][preset["label"]], hits[0]["notes"] = label, notes
        if "notes" not in fields:
            fields.append("notes")
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(buf.getvalue())
        os.chmod(tmp, stat.S_IMODE(path.stat().st_mode))      # mkstemp makes the file 0600; keep the sheet's mode
        os.replace(tmp, path)


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>p02 labelling: __NAME__</title>
<style>
:root { --bg:#fbfbf8; --fg:#1d1d1b; --muted:#6b6b66; --box:#ffffff; --line:#d9d9d2; --accent:#2f5d8a; --done:#2e7d4f; }
@media (prefers-color-scheme: dark) { :root { --bg:#18181a; --fg:#ececea; --muted:#a3a39c; --box:#232326;
  --line:#3a3a3e; --accent:#8fb6e0; --done:#7fc79c; } }
body { background:var(--bg); color:var(--fg); font:17px/1.55 -apple-system, "Segoe UI", sans-serif; margin:0; }
main { max-width:900px; margin:0 auto; padding:16px; }
header { display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap; }
h1 { font-size:18px; margin:0; } .muted { color:var(--muted); font-size:14px; }
.q { font-weight:600; margin:14px 0 4px; } .hint { color:var(--muted); font-size:14px; margin:0 0 12px; }
.field { background:var(--box); border:1px solid var(--line); border-radius:8px; padding:12px 14px; margin:8px 0; }
.field b { display:block; font-size:13px; color:var(--muted); font-weight:600; margin-bottom:4px; }
.field div { white-space:pre-wrap; overflow-wrap:anywhere; }
.choices { display:flex; gap:8px; flex-wrap:wrap; margin:14px 0 8px; }
button { font:inherit; padding:8px 14px; border-radius:8px; border:1px solid var(--line); background:var(--box);
  color:var(--fg); cursor:pointer; } button.on { border-color:var(--accent); outline:2px solid var(--accent); }
textarea { width:100%; box-sizing:border-box; font:inherit; font-size:15px; min-height:54px; border-radius:8px;
  border:1px solid var(--line); background:var(--box); color:var(--fg); padding:8px; }
nav { display:flex; gap:8px; margin-top:10px; flex-wrap:wrap; } .status { margin-left:auto; color:var(--done); }
</style></head><body><main>
<header><h1>p02 labelling: __NAME__</h1><span class="muted" id="progress"></span></header>
<p class="q" id="question"></p><p class="hint" id="hint"></p>
<div id="fields"></div><div class="choices" id="choices"></div>
<textarea id="notes" placeholder="notes (optional)"></textarea>
<nav><button id="prev">&larr; previous</button><button id="next">next &rarr;</button>
<button id="todo">next unlabelled (Enter)</button><span class="status" id="status"></span></nav>
<p class="muted">Item <span id="pos"></span>. Each answer is saved to the sheet at once. Keys: 1-4 label, arrows move.</p>
</main><script>
let P = null, items = [], i = 0;
const $ = id => document.getElementById(id);
function esc(s) { return String(s).replace(/[&<>]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;"}[c])); }
function show() {
  const it = items[i];
  $("pos").textContent = (i + 1) + " of " + items.length + " (sheet item " + it.item + ")";
  $("progress").textContent = items.filter(x => x.label).length + " / " + items.length + " labelled";
  $("fields").innerHTML = P.show.map(([col, name]) =>
    '<div class="field"><b>' + esc(name) + '</b><div>' + (esc(it.fields[col]) || "<i>(empty)</i>") + '</div></div>').join("");
  $("choices").innerHTML = P.choices.map((c, k) =>
    '<button data-c="' + esc(c) + '" class="' + (it.label === c ? "on" : "") + '">' + (k + 1) + ". " + esc(c) + '</button>').join("");
  document.querySelectorAll("#choices button").forEach(b => b.onclick = () => label(b.dataset.c));
  $("notes").value = it.notes || "";
}
async function save(it) {
  const r = await fetch("/api/label", {method:"POST", headers:{"Content-Type":"application/json"},
    body: JSON.stringify({item: it.item, label: it.label, notes: it.notes})});
  const j = await r.json(); $("status").textContent = j.ok ? "saved" : ("not saved: " + j.error);
  return j.ok;
}
async function label(c) {
  const it = items[i]; it.label = c; it.notes = $("notes").value;
  if (await save(it)) { if (i < items.length - 1) i++; show(); }
}
function todo() { const k = items.findIndex((x, n) => n > i && !x.label);
  const j = k >= 0 ? k : items.findIndex(x => !x.label); if (j >= 0) { i = j; show(); } }
$("prev").onclick = () => { if (i > 0) { i--; show(); } };
$("next").onclick = () => { if (i < items.length - 1) { i++; show(); } };
$("todo").onclick = todo;
$("notes").onchange = () => { const it = items[i]; it.notes = $("notes").value; save(it); };
document.addEventListener("keydown", e => {
  if (e.target === $("notes")) return;
  const n = parseInt(e.key, 10);
  if (n >= 1 && n <= P.choices.length) label(P.choices[n - 1]);
  else if (e.key === "ArrowLeft") $("prev").click();
  else if (e.key === "ArrowRight") $("next").click();
  else if (e.key === "Enter") todo();
});
fetch("/api/items").then(r => r.json()).then(d => {
  P = d.preset; items = d.items; $("question").textContent = P.question; $("hint").textContent = P.hint;
  const k = items.findIndex(x => !x.label); i = k >= 0 ? k : 0; show();
});
</script></body></html>
"""


def sheet_path(labels: Path, preset: dict, file: "str | None" = None) -> Path:
    """The preset's sheet in the labels folder, or another sheet labelled the same way (``--file``)."""
    return Path(labels) / (file or preset["sheet"])


def make_server(path: Path, preset: dict, port: int = 8765, name: str = "") -> HTTPServer:
    path = Path(path)
    page = PAGE.replace("__NAME__", name or path.stem)
    public = {k: preset[k] for k in ("label", "choices", "show", "question", "hint")}

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code: int, obj) -> None:
            self._send(code, json.dumps(obj).encode(), "application/json")

        def do_GET(self):
            if self.path == "/":
                self._send(200, page.encode(), "text/html; charset=utf-8")
            elif self.path == "/api/items":
                self._json(200, {"preset": public, "items": load_items(path, preset)})
            else:
                self._json(404, {"ok": False, "error": "not found"})

        def do_POST(self):
            if self.path != "/api/label":
                return self._json(404, {"ok": False, "error": "not found"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                save_label(path, preset, body.get("item"), body.get("label", ""), body.get("notes", ""))
            except (ValueError, KeyError) as e:
                return self._json(400, {"ok": False, "error": str(e)})
            self._json(200, {"ok": True})

        def log_message(self, *args):
            pass

    return HTTPServer(("127.0.0.1", port), Handler)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sheet", choices=sorted(PRESETS))
    ap.add_argument("--labels", type=Path, default=PROJECT / "data/labels")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--file", help="another sheet in the labels folder, labelled with this preset")
    args = ap.parse_args(argv)
    preset = PRESETS[args.sheet]
    path = sheet_path(args.labels, preset, args.file)
    if not path.exists():
        print(f"{path} not found: run make label-sheets first", file=sys.stderr)
        return 2
    server = make_server(path, preset, args.port, args.file or args.sheet)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"labelling {path} at {url} -- each answer is saved at once; Ctrl-C stops")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
