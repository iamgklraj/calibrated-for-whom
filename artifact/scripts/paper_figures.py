#!/usr/bin/env python3
"""The manuscript's two figures for p02 (TIST), drawn from saved runs and never from typed values.

    python3 scripts/paper_figures.py [--flat-map results/p02-flat-map/<stamp>] [--out results/p02-paper-figures] [--install]

- fig_rq2.pdf: (a) mean stated confidence at each level of internal confidence, per model, from the flat-map
  diagnostic (exploratory, post hoc); (b) knows-less K against the total gap T for every per-cue contrast
  (reanalysis/decomposition.csv, family primary, role primary).
- fig_rq3.pdf: per metric, (top) RQ3a's channel DiDs with 95% intervals (reanalysis/rq3_channel.csv); (bottom) RQ3b,
  each per-cue gap with cue-blind against with stated confidence (reanalysis/rq3_mitigation.csv).
Reads only the adjudicated copies and the flat-map directory; refuses the original runs, whose tables use the
grader's verdicts. Writes results/p02-paper-figures/<UTC stamp>/ (the PDFs and record.json with every input's
SHA-256), whole or not at all; --install copies the PDFs to paper/figures/.

Colours follow the dataviz skill's reference palette (validated: slots 1-4, light mode); identity is never colour
alone (marker shapes and a legend), text is ink, never a series colour.
"""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

PROJECT = runio.PROJECT
FORBIDDEN = ("results/p02-main/", "results/p02-main-qwen/")
DEFAULTS = {"main": "results/p02-main-resampled/20261125T012113Z",  # amendment 1's re-sampled copies
            "qwen": "results/p02-main-qwen-resampled/20261125T071930Z",
            "flat_map": "results/p02-flat-map/20261125T123319Z"}
MODELS = ["llama3.1-8b", "gemma3-12b", "phi4-14b", "qwen2.5-14b"]
NAME = {"llama3.1-8b": "Llama 3.1 8B", "gemma3-12b": "Gemma 3 12B", "phi4-14b": "Phi-4 14B",
        "qwen2.5-14b": "Qwen 2.5 14B"}
SERIES = {"llama3.1-8b": "#2a78d6", "gemma3-12b": "#eb6834", "phi4-14b": "#1baf7a", "qwen2.5-14b": "#eda100"}
MARKER = {"llama3.1-8b": "o", "gemma3-12b": "s", "phi4-14b": "^", "qwen2.5-14b": "D"}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#dddcd6"
METRICS = [("ece", "ECE"), ("brier", "Brier"), ("faithfulness", "Faithfulness")]
INPUTS: "dict[str, str]" = {}


def read_csv(path) -> "list[dict]":
    r = runio.rel(path)
    if any(r.startswith(f) for f in FORBIDDEN):
        raise PermissionError(f"{r}: the original runs' tables use the grader's verdicts and are never opened")
    INPUTS[r] = runio.sha256_file(path)
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _style():
    plt.rcParams.update({
        "pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
        "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.linewidth": 0.6,
        "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.4, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.02})


def _pdf(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return buf.getvalue()


def fig_rq2(levels: "list[dict]", dec: "list[dict]") -> bytes:
    fig, (a, b) = plt.subplots(1, 2, figsize=(5.5, 2.45), gridspec_kw={"width_ratios": [1.12, 1]})
    a.plot([0, 1], [0, 1], ls=":", lw=0.8, color=MUTED, zorder=1)
    a.text(0.80, 0.66, "stated = internal", rotation=36, fontsize=6, color=MUTED, ha="center", va="center")
    for m in MODELS:
        rr = sorted((r for r in levels if r["model"] == m), key=lambda r: float(r["level"]))
        if rr:
            a.plot([float(r["level"]) for r in rr], [float(r["mean_stated"]) for r in rr], color=SERIES[m], lw=1.2,
                   marker=MARKER[m], ms=3.6, mec="white", mew=0.5, label=NAME[m], zorder=3)
    a.set(xlim=(-0.04, 1.04), ylim=(0, 1.04), xlabel="Internal confidence (share of 5 samples agreeing)",
          ylabel="Mean stated confidence", title="(a) Stated against internal confidence")
    a.legend(loc="lower right", bbox_to_anchor=(1.02, 0.0), frameon=False, handlelength=1.4, borderaxespad=0.2)
    lim = max(0.006, max(max(abs(float(r["total"])), abs(float(r["knows_less"]))) for r in dec) * 1.15)
    b.axhline(0, color=MUTED, lw=0.6, zorder=1)
    b.axvline(0, color=GRID, lw=0.5, zorder=0)
    b.plot([-lim, lim], [-lim, lim], ls="--", lw=0.7, color=MUTED, zorder=1)
    b.text(lim * 0.55, lim * 0.68, "$K=T$", fontsize=6, color=MUTED, ha="center")
    b.text(-lim * 0.97, -lim * 0.42, "$K=0$: all of $T$\ntells differently", fontsize=6, color=MUTED, ha="left")
    for r in dec:
        sig = float(r["total_lo"]) > 0 or float(r["total_hi"]) < 0
        b.plot(float(r["total"]), float(r["knows_less"]), ls="none", marker="o", ms=3.2, color=INK,
               mfc=INK if sig else "white", mew=0.6, zorder=3)
    b.set(xlim=(-lim, lim), ylim=(-lim, lim), xlabel="Total gap in stated confidence, $T$", ylabel="Knows less, $K$",
          title="(b) Each per-cue gap, split")
    b.set_aspect("equal")
    ticks = [-0.01, 0, 0.01] if lim > 0.011 else [-0.005, 0, 0.005]
    b.set_xticks(ticks)
    b.set_yticks(ticks)
    b.legend(handles=[Line2D([], [], ls="none", marker="o", ms=3.2, color=INK, mfc=INK, label="CI of $T$ excludes 0"),
                      Line2D([], [], ls="none", marker="o", ms=3.2, color=INK, mfc="white", mew=0.6, label="CI covers 0")],
             loc="lower right", frameon=False, handletextpad=0.3)
    fig.tight_layout(w_pad=1.2)
    return _pdf(fig)


def fig_rq3(channel: "list[dict]", mitigation: "list[dict]") -> bytes:
    fig, axes = plt.subplots(2, 3, figsize=(5.5, 3.85))
    for j, (metric, title) in enumerate(METRICS):
        a = axes[0][j]
        rr = sorted((r for r in channel if r["metric"] == metric), key=lambda r: float(r["estimate"]))
        a.axhline(0, color=MUTED, lw=0.6, zorder=1)
        for i, r in enumerate(rr):
            main = r["model"] != "qwen2.5-14b"
            e, lo, hi = float(r["estimate"]), float(r["ci_lo"]), float(r["ci_hi"])
            a.plot([i, i], [lo, hi], color=INK if main else MUTED, lw=0.6, zorder=2)
            a.plot(i, e, ls="none", marker="o", ms=2.8, color=INK, mfc=INK if main else "white", mew=0.6, zorder=3)
        a.set(title=title, xticks=[], xlim=(-1, len(rr)))
        a.set_xlabel("tests, sorted by estimate", color=MUTED, fontsize=6)
        if j == 0:
            a.set_ylabel("RQ3a, DiD: memory $-$ explicit")
        b = axes[1][j]
        pts = [r for r in mitigation if r["metric"] == metric]
        lim = max(max(abs(float(r["gap_stated"])), abs(float(r["gap_cue_blind"]))) for r in pts) * 1.12
        b.axhline(0, color=GRID, lw=0.5, zorder=0)
        b.axvline(0, color=GRID, lw=0.5, zorder=0)
        b.plot([-lim, lim], [-lim, lim], ls="--", lw=0.7, color=MUTED, zorder=1)
        for r in pts:
            main = r["model"] != "qwen2.5-14b"
            b.plot(float(r["gap_stated"]), float(r["gap_cue_blind"]), ls="none", marker="o", ms=2.6, color=INK,
                   mfc=INK if main else "white", mew=0.5, alpha=0.85 if main else 1, zorder=3)
        b.set(xlim=(-lim, lim), ylim=(-lim, lim), xlabel="Stated gap")
        b.set_aspect("equal")
        if j == 0:
            b.set_ylabel("RQ3b: cue-blind gap")
    fig.legend(handles=[Line2D([], [], ls="none", marker="o", ms=3, color=INK, mfc=INK, label="Main run (three models)"),
                        Line2D([], [], ls="none", marker="o", ms=3, color=INK, mfc="white", mew=0.6,
                               label="Replication (Qwen 2.5 14B)")],
               loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.04, 1, 1), h_pad=1.0, w_pad=0.8)
    return _pdf(fig)


def build(main_run, qwen_run, flat_dir, out) -> Path:
    INPUTS.clear()
    _style()
    main_run, qwen_run, flat_dir = Path(main_run), Path(qwen_run), Path(flat_dir)
    dec, levels, channel, mitigation = [], [], [], []
    for run, label in ((main_run, "main"), (qwen_run, "qwen")):
        dec += [r for r in read_csv(run / "reanalysis" / "decomposition.csv")
                if r["family"] == "primary" and r["role"] == "primary"]
        channel += read_csv(run / "reanalysis" / "rq3_channel.csv")
        mitigation += read_csv(run / "reanalysis" / "rq3_mitigation.csv")
        levels += [r for r in read_csv(flat_dir / label / "by_condition_levels.csv") if r["condition"] == "ALL"]
    import math
    for rows, cols in ((dec, ("total", "total_lo", "total_hi", "knows_less")), (channel, ("estimate", "ci_lo", "ci_hi")),
                       (mitigation, ("gap_stated", "gap_cue_blind")), (levels, ("level", "mean_stated"))):
        bad = [r for r in rows for c in cols if not math.isfinite(float(r[c] or "nan"))]
        if bad:
            raise ValueError(f"{len(bad)} plotted values are missing or not finite (first: {bad[0]})")
    files = {"fig_rq2.pdf": fig_rq2(levels, dec), "fig_rq3.pdf": fig_rq3(channel, mitigation)}
    files["record.json"] = json.dumps({
        "written_by": "scripts/paper_figures.py", "created_utc": runio.utc_now(),
        "script_sha256": runio.sha256_file(Path(__file__)), "matplotlib": matplotlib.__version__,
        "inputs": dict(INPUTS), "figures": ["fig_rq2.pdf", "fig_rq3.pdf"]}, indent=2) + "\n"
    return runio.write_dir(out, files)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k, v in DEFAULTS.items():
        ap.add_argument(f"--{k.replace('_', '-')}", default=v)
    ap.add_argument("--out", default="results/p02-paper-figures")
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args(argv)
    out = build(PROJECT / a.main, PROJECT / a.qwen, PROJECT / a.flat_map, PROJECT / a.out / runio.utc_stamp())
    print(f"wrote {runio.rel(out)}")
    if a.install:
        (PROJECT / "paper" / "figures").mkdir(exist_ok=True)
        for f in ("fig_rq2.pdf", "fig_rq3.pdf"):
            (PROJECT / "paper" / "figures" / f).write_bytes((out / f).read_bytes())
        print("installed paper/figures/fig_rq2.pdf and fig_rq3.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
