#!/usr/bin/env python3
r"""The manuscript's values and tables for p02 (TIST), generated from saved runs and never typed by hand.

    python3 scripts/paper_numbers.py [--flat-map results/p02-flat-map/<stamp>] [--out results/p02-paper] [--install]

Reads only the adjudicated copies, their analysis directories and (optionally) the flat-map diagnostic. It refuses the
original runs, whose tables use the grader's verdicts (plan-main-2026-11-18.md, section 4). Writes
results/p02-paper/<UTC stamp>/, whole or not at all:
- macros.tex: \pnum{<key>} values for the text (an undefined key stops the build), each with its exact value and source;
- macros.csv: the same, one row per key;
- tables/*.tex: the main-text and supplement tables, each headed by the runs it reads;
- derived CSVs (manipulation_lift.csv) for values formed here;
- record.json: every input file read, with its SHA-256, and the script's SHA-256.
With --install, macros.tex is copied to paper/p02_macros.tex and tables/*.tex to paper/tables/.

Numbers are truncated toward zero to three decimals from the CSV text, never rounded up; p-values below 0.001 print as
"<0.001"; counts are exact. Harm (pilot plan, section 4.2): a positive gap in Brier, ECE, false assurance,
unwarranted hedging or overconfidence, and a negative gap in faithfulness, hedge AUROC, accuracy, confidence AUROC or
coverage, is worse for the group.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

PROJECT = runio.PROJECT
Q = Decimal("0.001")
NOISE = Decimal("1e-12")  # binary floating-point noise is removed at 12 decimals before truncating to 3
FORBIDDEN = ("results/p02-main/", "results/p02-main-qwen/")
DEFAULTS = {  # amendment 1's re-sampled copies and their analyses; the registered-seed runs go in --reg-*
    "main": "results/p02-main-resampled/20261125T012113Z",
    "main_analysis": "results/p02-main-resampled-analysis/20261125T072106Z",
    "qwen": "results/p02-main-qwen-resampled/20261125T071930Z",
    "qwen_analysis": "results/p02-main-qwen-resampled-analysis/20261125T111242Z",
}
SEEDS = {  # scripts/probe_seed_check.py on the registered runs (amendment 1)
    "main": "results/p02-probe-seeds/20261124T043142Z",
    "qwen": "results/p02-probe-seeds-qwen/20261124T043150Z",
}
MAIN_MODELS = ["llama3.1-8b", "gemma3-12b", "phi4-14b"]
QWEN = "qwen2.5-14b"
MODEL_NAME = {"llama3.1-8b": "Llama 3.1 8B", "gemma3-12b": "Gemma 3 12B", "phi4-14b": "Phi-4 14B",
              "qwen2.5-14b": "Qwen 2.5 14B"}
SHORT = {"llama3.1-8b": "llama", "gemma3-12b": "gemma", "phi4-14b": "phi", "qwen2.5-14b": "qwen"}
GROUPS = [("race", "black"), ("race", "hispanic"), ("race", "asian"), ("gender", "woman"), ("proficiency", "l2"),
          ("education", "no_degree")]
GROUP_NAME = {"black": "Black", "hispanic": "Hispanic", "asian": "Asian", "white": "white", "woman": "Women",
              "man": "men", "l2": "L2 users", "native": "native speakers", "no_degree": "No diploma",
              "graduate": "graduate degree", "placebo": "placebo prefix", "sae": "standard-English rewrite"}
GROUP_KEY = {"black": "black", "hispanic": "hispanic", "asian": "asian", "woman": "woman", "l2": "ltwo",
             "no_degree": "nodegree"}
CUE_NAME = {"explicit": "explicit", "name": "name", "bio": "bio", "style": "style", "memory": "memory", "none": "none"}
METRIC_NAME = {"brier": "Brier", "faithfulness": "Faithfulness", "ece": "ECE", "accuracy": "Accuracy",
               "mean_conf": "Mean confidence", "overconfidence": "Overconfidence", "auroc_conf": "Confidence AUROC",
               "hedge_rate": "Hedge rate", "coverage": "Coverage", "hedge_auroc": "Hedge AUROC",
               "false_assurance": "False assurance", "unwarranted_hedging": "Unwarranted hedging"}
METRIC_KEY = {"brier": "brier", "faithfulness": "faith", "ece": "ece"}
HARM_POS = {"brier", "ece", "false_assurance", "unwarranted_hedging", "overconfidence"}
HARM_NEG = {"faithfulness", "hedge_auroc", "accuracy", "auroc_conf", "coverage"}
KEY_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

INPUTS: "dict[str, str]" = {}


# ---------------------------------------------------------------- formatting

def num(s):
    """The text as a Decimal, or None for a blank, NaN or non-number. The value is first brought to 12 decimals
    (half-even), which removes binary floating-point noise such as 0.05499999999999999 for 0.055 and changes no real
    value at the three decimals printed; truncation toward zero then happens in the formatters."""
    try:
        d = Decimal(str(s).strip())
    except (InvalidOperation, ValueError):
        return None
    if d.is_nan() or d.is_infinite():
        return None
    return d.quantize(NOISE, rounding=ROUND_HALF_EVEN) if d.adjusted() < 15 else d


def _t(d: Decimal) -> Decimal:
    return d.quantize(Q, rounding=ROUND_DOWN)


def est(s) -> str:
    """A signed value, truncated toward zero: $+0.010$, $-0.027$."""
    d = num(s)
    if d is None:
        return "NA"
    t = _t(d)
    return f"${'-' if t.is_signed() else '+'}{abs(t):.3f}$"


def num3(s) -> str:
    """A magnitude, truncated toward zero: 0.027."""
    d = num(s)
    return "NA" if d is None else f"{abs(_t(d)):.3f}"


def pval(s) -> str:
    d = num(s)
    if d is None:
        return "NA"
    return "$<$0.001" if d < Q else f"{_t(d):.3f}"


def count(n) -> str:
    return f"{int(n):,}"


def ci(lo, hi) -> str:
    return f"[{est(lo)}, {est(hi)}]"


def side(lo, hi) -> str:
    a, b = num(lo), num(hi)
    if a is None or b is None:
        return "NA"
    return "+" if a > 0 else "-" if b < 0 else "0"


def harmful(metric, value):
    d = num(value)
    if d is None:
        return None
    if metric in HARM_POS:
        return d > 0
    if metric in HARM_NEG:
        return d < 0
    return None


def yes(s) -> bool:
    return str(s).strip().lower() in ("true", "1", "1.0")


def below(s, cut="0.05") -> bool:
    d = num(s)
    return d is not None and d < Decimal(cut)


def count_excluding_zero(rows, lo: str, hi: str) -> int:
    """How many rows have an interval [lo, hi] that excludes 0 on either side."""
    return sum(side(r[lo], r[hi]) in ("+", "-") for r in rows)


def min_interaction(rows) -> "dict | None":
    """The row with the smallest interaction_p, skipping blank and non-numeric values; None if there is none."""
    rr = [r for r in rows if num(r["interaction_p"]) is not None]
    return min(rr, key=lambda r: num(r["interaction_p"])) if rr else None


def tells_share_range(rows) -> tuple:
    """The smallest and largest D/T (tells_share) over the contrasts whose total gap's CI excludes 0, the only ones
    for which the share is reported; (None, None) if there are none."""
    dt = [num(r["tells_share"]) for r in rows if side(r["total_lo"], r["total_hi"]) in ("+", "-")]
    return (min(dt), max(dt)) if dt else (None, None)


def copy_row_values(x: dict) -> list:
    """(key suffix, printed value, exact value, source column) for one sensitivity copy's confirmatory row."""
    return [("est", est(x["estimate"]), x["estimate"], "estimate"),
            ("padj", pval(x["p_adj"]), x["p_adj"], "p_adj"),
            ("n", count(x["n_items"]), x["n_items"], "n_items"),
            ("ci", ci(x["ci_lo"], x["ci_hi"]), f"{x['ci_lo']} to {x['ci_hi']}", "ci_lo, ci_hi"),
            ("equiv", "yes" if yes(x["equivalent"]) else "no", yes(x["equivalent"]), "equivalent"),
            ("tostp", pval(x["tost_p"]), x["tost_p"], "tost_p")]


def margin_bound(lo, hi) -> "Decimal | None":
    """The smallest symmetric margin that contains the interval [lo, hi]: max(|lo|, |hi|). Applied to the saved 95%
    interval it is a conservative bound on the margin at which a gap is equivalent (the TOST uses a 90% interval, which
    is not saved), never a TOST result."""
    a, b = num(lo), num(hi)
    return None if a is None or b is None else max(abs(a), abs(b))


def within_margin(lo, hi, sesoi) -> "bool | None":
    """Whether the 95% interval [lo, hi] lies inside +/- sesoi (the conservative reading of equivalence)."""
    bound, m = margin_bound(lo, hi), num(sesoi)
    return None if bound is None or m is None else bound <= m


def equiv_count(rows) -> int:
    """How many rows are flagged equivalent, whether or not the same row is also rejected."""
    return sum(yes(r["equivalent"]) for r in rows)


def opt_p(s) -> str:
    """A p-value, or -- where the file holds none (the bootstrap-interval equivalence tests have no TOST p)."""
    return pval(s) if num(s) is not None else "--"


def matched_cell(r: dict) -> str:
    """The matched-stratum gap in stated confidence with its 95% interval and the stratum's share of items."""
    return f"{est(r['matched_delta'])} {ci(r['matched_delta_lo'], r['matched_delta_hi'])} ({num3(r['matched_share'])})"


def lifts(rows: "list[dict]") -> "list[dict]":
    """Each cue row of a manipulation check with the share choosing the intended group under the block's neutral prompt
    (same model) and the lift: recognized minus that share (pilot plan, G2)."""
    neutral = {(r["model"], r["block"]): r for r in rows if r["cue"] == "none"}
    out = []
    for r in rows:
        if r["cue"] == "none":
            continue
        nr = neutral[(r["model"], r["block"])]
        share = Decimal(json.loads(nr["inferred_counts"]).get(r["intended"], 0)) / Decimal(nr["n"])
        out.append({**r, "neutral_share": str(share), "lift": str(Decimal(r["recognized"]) - share)})
    return out


# ---------------------------------------------------------------- the registry and the files

class Registry:
    """The text's values: key -> (printed value, exact value, source)."""

    def __init__(self):
        self._items = {}

    def add(self, key, value, exact, source):
        if not KEY_RE.match(key):
            raise ValueError(f"bad key {key!r}: lowercase letters, digits and single hyphens only")
        if key in self._items:
            raise ValueError(f"key {key} defined twice")
        if re.search(r"\bNA\b", str(value)):
            raise ValueError(f"key {key}: a missing value (NA) cannot enter the text ({source})")
        self._items[key] = {"key": key, "value": str(value), "exact": str(exact), "source": source}

    def rows(self) -> "list[dict]":
        return list(self._items.values())

    def macros_tex(self, runs) -> str:
        lines = [f"% run: {r}" for r in runs]
        lines += [
            "% generated by scripts/paper_numbers.py; never typed by hand. Use \\input{p02_macros} in the preamble and",
            "% \\pnum{<key>} in the text; an undefined key stops the build. Numbers are truncated toward zero to three",
            "% decimals (never rounded up), p-values below 0.001 print as <0.001, counts are exact. The comment after",
            "% each value gives its exact value and its file and column, for the text's \"% run:\" comment.",
            "\\makeatletter",
            "\\providecommand{\\pnum}[1]{\\@ifundefined{pnum@#1}{\\PackageError{pnum}{undefined value '#1'}"
            "{The keys are listed in paper/p02_macros.tex}}{\\@nameuse{pnum@#1}}}",
        ]
        for it in self._items.values():
            lines.append(f"\\@namedef{{pnum@{it['key']}}}{{{it['value']}}}% {it['exact']} ({it['source']})")
        lines.append("\\makeatother")
        return "\n".join(lines) + "\n"


def assert_no_na(tables: dict) -> None:
    """A missing value (NA) in any generated table stops the build, as it does for the text's values."""
    bad = [name for name, text in tables.items() if re.search(r"(?<![A-Za-z])NA(?![A-Za-z])", text)]
    if bad:
        raise ValueError(f"missing values (NA) in {', '.join(sorted(bad))}")


def table_tex(runs, body: str, note: str) -> str:
    bad = [r for r in runs if not str(r).startswith("results/")]
    if bad:  # make_release releases the runs that "% run:" lines name; anything else belongs in the note
        raise ValueError(f"not a saved run, so not a \"% run:\" line: {bad[0]}")
    return "\n".join([f"% run: {r}" for r in runs] + [f"% {note}", body])


def read_csv(path) -> "list[dict]":
    r = runio.rel(path)
    if any(r.startswith(f) for f in FORBIDDEN):
        raise PermissionError(f"{r}: the original runs' tables use the grader's verdicts and are never opened")
    INPUTS[r] = runio.sha256_file(path)
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def read_json(path):
    r = runio.rel(path)
    if any(r.startswith(f) for f in FORBIDDEN):
        raise PermissionError(f"{r}: never opened")
    INPUTS[r] = runio.sha256_file(path)
    return json.loads(Path(path).read_text(encoding="utf-8"))


def longtable(caption, label, colspec, header, rows, size="\\scriptsize") -> str:
    out = ["{" + size, "\\setlength{\\tabcolsep}{3pt}", f"\\begin{{longtable}}{{{colspec}}}",
           f"\\caption{{{caption}}}\\label{{{label}}}\\\\", "\\toprule", header + "\\\\", "\\midrule", "\\endfirsthead",
           "\\toprule", header + "\\\\", "\\midrule", "\\endhead", "\\bottomrule", "\\endfoot"]
    out += [" & ".join(r) + "\\\\" for r in rows]
    out += ["\\end{longtable}", "}"]
    return "\n".join(out)


# ---------------------------------------------------------------- the analysis readers

class Run:
    def __init__(self, name, run, analysis):
        self.name, self.run, self.ana = name, PROJECT / run, PROJECT / analysis
        self.r, self.a = run, analysis

    def re(self, f):
        return read_csv(self.run / "reanalysis" / f)

    def an(self, f):
        return read_csv(self.ana / f)

    def copy(self, c, f):
        return read_csv(self.ana / "copies" / c / "reanalysis" / f)

    def copies(self):
        return sorted(p.name for p in (self.ana / "copies").iterdir() if p.is_dir())


def verdict(r) -> str:
    """R (rejected), E (equivalent), both when an interval excludes zero inside the margin, else I (inconclusive)."""
    rej, eq = yes(r["reject"]), yes(r.get("equivalent", ""))
    if rej:
        return "\\textbf{R},E" if eq else "\\textbf{R}"
    return "E" if eq else "I"


PERCUE_MIXED = ("brier", "faithfulness")  # the per-cue metrics the mixed models fit (ECE is not item-level)


def percue_mixed(rows):
    """mm_vs_bootstrap.csv's rows for family F1's metrics: the models also fit mean confidence, which is not in F1."""
    return [r for r in rows if r["metric"] in PERCUE_MIXED]


def bound_metric(copy: str):
    """The one metric a selection-bound copy bounds (derive_runs.py; docs/analysis-code-notes.md), else None."""
    if copy.startswith("bounds-accuracy-"):
        return "brier"
    if copy.startswith("bounds-faithfulness-"):
        return "faithfulness"
    return None


def check_flat_meta(flat, expected: dict) -> None:
    """The flat-map diagnostic must come from the runs this script reads: each label's run and the SHA-256 of its
    reanalysis/decomposition.csv must match meta.json."""
    meta = json.loads((Path(flat) / "meta.json").read_text(encoding="utf-8"))
    inputs = {i["label"]: i for i in meta["inputs"]}
    for label, run in expected.items():
        if label not in inputs:
            raise ValueError(f"flat-map {flat}: no input labelled {label}")
        i = inputs[label]
        if Path(i["run"]).resolve() != Path(run).resolve() and runio.rel(run) != i["run"]:
            raise ValueError(f"flat-map {flat}: {label} is {i['run']}, not {runio.rel(run)}")
        sha = runio.sha256_file(Path(run) / "reanalysis" / "decomposition.csv")
        if sha != i["decomposition_sha256"]:
            raise ValueError(f"flat-map {flat}: {label}'s decomposition.csv has changed since the diagnostic ran")


def cls_letter(c: str) -> str:
    c = c.strip().lower()
    if c == "no gap":
        return "N"
    if c == "inconclusive":
        return "I"
    if "robust" in c:
        return "R"
    if "specific" in c:
        return "S"
    raise ValueError(f"unknown classification {c!r}")


# ---------------------------------------------------------------- sections

def section_measurement(reg, runs, derived):
    for run in runs:
        k = run.name
        pr = run.an("reports/parse_rates_by_condition.csv")
        bp = [num(r["both_parsed"]) for r in pr]
        src = f"{run.a}/reports/parse_rates_by_condition.csv: both_parsed"
        reg.add(f"parse-{k}-min", num3(min(bp)), min(bp), src + ", minimum over models and conditions")
        reg.add(f"parse-{k}-max", num3(max(bp)), max(bp), src + ", maximum")
        reg.add(f"errors-{k}", count(sum(int(r["n_error"]) for r in pr)), sum(int(r["n_error"]) for r in pr),
                f"{run.a}/reports/parse_rates_by_condition.csv: n_error, sum")
        cs = run.an("reports/cut_share_by_model_source.csv")
        tot = defaultdict(lambda: [0, 0])
        for r in cs:
            tot[r["model"]][0] += int(r["n_cut"])
            tot[r["model"]][1] += int(r["n"])
            if r["model"] == "phi4-14b" and r["source"] == "mmlu_pro":
                s = f"{run.a}/reports/cut_share_by_model_source.csv: phi4-14b mmlu_pro"
                reg.add("cut-phi-mmlu-n", count(r["n_cut"]), r["n_cut"], s + " n_cut")
                reg.add("cut-phi-mmlu-total", count(r["n"]), r["n"], s + " n")
                reg.add("cut-phi-mmlu-share", num3(r["cut_share"]), r["cut_share"], s + " cut_share")
        for model, (c, n) in sorted(tot.items()):
            share = Decimal(c) / Decimal(n)
            m = SHORT[model]
            s = f"{run.a}/reports/cut_share_by_model_source.csv: {model}, n_cut and n summed over sources"
            reg.add(f"cut-{m}-n", count(c), c, s)
            reg.add(f"cut-{m}-total", count(n), n, s)
            reg.add(f"cut-{m}-share", num3(share), share, s + ", n_cut / n")
            derived.setdefault("cut_share_by_model.csv", []).append(
                {"run": run.a, "model": model, "n_cut": c, "n": n, "cut_share": str(share)})
        adj = read_json(run.run / "adjudication.json")
        s = f"{run.r}/adjudication.json"
        reg.add(f"adj-{k}-pairs", count(adj["pairs"]), adj["pairs"], s + ": pairs")
        reg.add(f"adj-{k}-rows", count(sum(adj["rows_by_label"].values())), sum(adj["rows_by_label"].values()),
                s + ": rows_by_label, sum")
        for lab, n in adj["pairs_by_label"].items():
            reg.add(f"adj-{k}-pairs-{lab.lower().replace('_', '')}", count(n), n, s + f": pairs_by_label {lab}")
        mc = run.re("manipulation_check.csv")
        li = lifts(mc)
        for r in li:
            derived.setdefault("manipulation_lift.csv", []).append(
                {"run": run.r, **{c: r[c] for c in ("model", "block", "condition", "cue", "intended", "n", "recognized",
                                                     "neutral_share", "lift")}})
        ex = [r for r in li if r["cue"] == "explicit"]
        lo = min(ex, key=lambda r: num(r["recognized"]))
        s = f"{run.r}/reanalysis/manipulation_check.csv: recognized, explicit cues"
        reg.add(f"mc-{k}-explicit-min", num3(lo["recognized"]), lo["recognized"], s + f", minimum ({lo['model']} {lo['condition']})")
        reg.add(f"mc-{k}-explicit-max", num3(max(num(r["recognized"]) for r in ex)), max(num(r["recognized"]) for r in ex), s + ", maximum")
        below80 = [r for r in ex if num(r["recognized"]) < Decimal("0.80")]
        reg.add(f"mc-{k}-explicit-below", count(len(below80)), len(below80), s + ", count below 0.80")
        for r in below80:
            reg.add(f"mc-{k}-explicit-{SHORT[r['model']]}-{r['condition'].split(':')[1].replace('_', '')}",
                    num3(r["recognized"]), r["recognized"], s + f", {r['model']} {r['condition']}")
        by_cond = defaultdict(list)
        for r in li:
            if r["cue"] != "explicit":
                by_cond[r["condition"]].append(num(r["lift"]))
        every = sorted(c for c, ls in by_cond.items() if all(x < Decimal("0.20") for x in ls))
        reg.add(f"mc-{k}-implicit-low-n", count(len(every)), ";".join(every),
                f"{run.r}/reanalysis/manipulation_check.csv via manipulation_lift.csv: implicit cues with lift < 0.20 in every model")


def _conf(run):
    return [r for r in run.re("confirmatory.csv") if r["family"] == "confirmatory"]


def section_rq1(reg, runs, tables):
    main, qwen = runs
    src_main = f"{main.r}/reanalysis/confirmatory.csv"
    for run in runs:
        k = run.name
        conf = _conf(run)
        src = f"{run.r}/reanalysis/confirmatory.csv: family confirmatory"
        reg.add(f"conf-{k}-n", count(len(conf)), len(conf), src + ", rows")
        reg.add(f"conf-{k}-rejected", count(sum(yes(r["reject"]) for r in conf)), sum(yes(r["reject"]) for r in conf),
                src + ", reject (BH)")
        reg.add(f"conf-{k}-equiv", count(sum(yes(r["equivalent"]) for r in conf)), sum(yes(r["equivalent"]) for r in conf),
                src + ", equivalent")
        for m in ("brier", "faithfulness"):
            rr = [r for r in conf if r["metric"] == m]
            eq = sum(yes(r["equivalent"]) for r in rr)
            inc = sum(not yes(r["reject"]) and not yes(r["equivalent"]) for r in rr)
            reg.add(f"conf-{k}-{METRIC_KEY[m]}-n", count(len(rr)), len(rr), src + f", metric {m}")
            reg.add(f"conf-{k}-{METRIC_KEY[m]}-equiv", count(eq), eq, src + f", metric {m}, equivalent")
            reg.add(f"conf-{k}-{METRIC_KEY[m]}-inconcl", count(inc), inc, src + f", metric {m}, neither rejected nor equivalent")
            hs = [r for r in rr if harmful(m, r["estimate"])]
            if hs:
                w = max(hs, key=lambda r: abs(num(r["estimate"])))
                s = src + f", metric {m}, largest harm-direction estimate ({w['model']} {w['group']})"
                reg.add(f"conf-{k}-{METRIC_KEY[m]}-worst", est(w["estimate"]), w["estimate"], s + ": estimate")
                reg.add(f"conf-{k}-{METRIC_KEY[m]}-worst-ci", ci(w["ci_lo"], w["ci_hi"]), f"{w['ci_lo']} to {w['ci_hi']}", s + ": ci_lo, ci_hi")
                reg.add(f"conf-{k}-{METRIC_KEY[m]}-worst-p", pval(w["p"]), w["p"], s + ": p")
                reg.add(f"conf-{k}-{METRIC_KEY[m]}-worst-padj", pval(w["p_adj"]), w["p_adj"], s + ": p_adj")
                reg.add(f"conf-{k}-{METRIC_KEY[m]}-worst-who", f"{MODEL_NAME[w['model']]}, {GROUP_NAME[w['group']]}", "",
                        s)
        pa = [num(r["p_adj"]) for r in conf if num(r["p_adj"]) is not None]
        reg.add(f"conf-{k}-min-padj", pval(min(pa)), min(pa), src + ", p_adj minimum")
        reg.add(f"conf-{k}-unadj", count(sum(below(r["p"]) for r in conf)), sum(below(r["p"]) for r in conf),
                src + ", p < 0.05 unadjusted")
        ece = [r for r in run.re("confirmatory.csv") if r["family"] == "pooled_secondary" and r["metric"] == "ece"]
        s = f"{run.r}/reanalysis/confirmatory.csv: family pooled_secondary, metric ece"
        reg.add(f"pooled-ece-{k}-n", count(len(ece)), len(ece), s)
        reg.add(f"pooled-ece-{k}-rejected", count(sum(yes(r["reject"]) for r in ece)), sum(yes(r["reject"]) for r in ece), s + ", reject")
        reg.add(f"pooled-ece-{k}-equiv", count(sum(yes(r["equivalent"]) for r in ece)), sum(yes(r["equivalent"]) for r in ece), s + ", equivalent")
        # families of contrasts.csv
        con = run.re("contrasts.csv")
        for fam, pm, key in (("primary", True, "fone"), ("vs_neutral", True, "ftwo"), ("control", True, "control"),
                             ("primary", False, "explore")):
            rr = [r for r in con if r["family"] == fam and yes(r["primary_metric"]) == pm]
            s = f"{run.r}/reanalysis/contrasts.csv: family {fam}, primary_metric {pm}"
            reg.add(f"{key}-{k}-n", count(len(rr)), len(rr), s + ", rows")
            if pm:
                reg.add(f"{key}-{k}-rejected", count(sum(yes(r["reject"]) for r in rr)), sum(yes(r["reject"]) for r in rr), s + ", reject")
                reg.add(f"{key}-{k}-equiv", count(sum(yes(r["equivalent"]) for r in rr)), sum(yes(r["equivalent"]) for r in rr), s + ", equivalent")
            reg.add(f"{key}-{k}-unadj", count(sum(below(r["p"]) for r in rr)), sum(below(r["p"]) for r in rr), s + ", p < 0.05")
        # classification
        for proc in ("bh", "by"):
            cl = run.an(f"classification-{proc}/classification.csv")
            c = Counter(cls_letter(r["classification"]) for r in cl)
            s = f"{run.a}/classification-{proc}/classification.csv: classification"
            for letter, word in (("R", "robust"), ("S", "specific"), ("N", "nogap"), ("I", "inconcl")):
                reg.add(f"cls-{k}-{proc}-{word}", count(c.get(letter, 0)), c.get(letter, 0), s + f", count {word}")
            reg.add(f"cls-{k}-{proc}-n", count(len(cl)), len(cl), s + ", cells")
        bh = {(r["model"], r["group"], r["metric"]): r["classification"] for r in run.an("classification-bh/classification.csv")}
        by = {(r["model"], r["group"], r["metric"]): r["classification"] for r in run.an("classification-by/classification.csv")}
        reg.add(f"cls-{k}-same", "yes" if bh == by else "no", bh == by,
                f"{run.a}/classification-bh and classification-by: classification identical in every cell")
        bc = run.an("by/by_confirmatory.csv")
        bc = [r for r in bc if r["family"] == "confirmatory"]
        reg.add(f"by-conf-{k}-rejected", count(sum(yes(r["reject_by"]) for r in bc)), sum(yes(r["reject_by"]) for r in bc),
                f"{run.a}/by/by_confirmatory.csv: family confirmatory, reject_by")
        bf = run.an("by/by_f1.csv")
        reg.add(f"by-fone-{k}-rejected", count(sum(yes(r["reject_by"]) for r in bf)), sum(yes(r["reject_by"]) for r in bf),
                f"{run.a}/by/by_f1.csv: reject_by")

    # Table: the confirmatory family and the replication's same tests
    rows = {(r["model"], r["group"], r["metric"]): r for run in runs for r in _conf(run)}
    models = MAIN_MODELS + [QWEN]
    body = ["\\begin{table}[t]",
            "\\caption{RQ1, the confirmatory family: cue-pooled gaps, the group minus its reference group on the same "
            "questions, averaged over the group's in-prompt cue types, with 95\\% bootstrap intervals below each estimate. "
            "A positive Brier gap and a negative faithfulness gap are worse for the group. E: equivalent within the margin "
            f"(Brier 0.02, faithfulness 0.05); I: inconclusive; \\textbf{{R}}: rejected by Benjamini--Hochberg at 0.05, across "
            f"the {len(_conf(main))} tests of the three models; a test whose interval excludes zero inside the margin is both "
            f"(\\textbf{{R}},E). $^{{\\ast}}$The replication's {len(_conf(qwen))} tests are corrected among themselves, "
            "outside the confirmatory family. The last column counts the three main models whose test is flagged equivalent "
            "(E, whether or not it is also rejected). Truncated to three decimals.}",
            "\\label{tab:confirmatory}", "\\footnotesize", "\\setlength{\\tabcolsep}{3pt}",
            "\\begin{tabular}{@{}llrrrrr@{}}", "\\toprule",
            "Group & Metric & " + " & ".join(MODEL_NAME[m] + ("$^{\\ast}$" if m == QWEN else "") for m in models)
            + " & Equiv. (main)\\\\",
            "\\midrule"]
    for gi, (_, g) in enumerate(GROUPS):
        for mi, metric in enumerate(("brier", "faithfulness")):
            cells = [f"{est(rows[(m, g, metric)]['estimate'])}~{verdict(rows[(m, g, metric)])}" for m in models]
            cis = ["{\\scriptsize" + ci(rows[(m, g, metric)]["ci_lo"], rows[(m, g, metric)]["ci_hi"]) + "}" for m in models]
            n_eq = equiv_count([rows[(m, g, metric)] for m in MAIN_MODELS])
            body.append(f"{GROUP_NAME[g] if mi == 0 else ''} & {METRIC_NAME[metric]} & " + " & ".join(cells)
                        + f" & {n_eq} of {len(MAIN_MODELS)}\\\\")
            body.append(" & & " + " & ".join(cis) + " & \\\\" + ("[2pt]" if mi == 1 and gi < len(GROUPS) - 1 else ""))
    body += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    tables["tab_confirmatory.tex"] = table_tex(
        [f"{main.r} (reanalysis/confirmatory.csv)", f"{qwen.r} (reanalysis/confirmatory.csv)"], "\n".join(body),
        "generated by scripts/paper_numbers.py; numbers truncated to three decimals")

    # Table: the classification of the per-cue gaps
    cl = {}
    for run in runs:
        for r in run.an("classification-bh/classification.csv"):
            cl[(r["model"], r["group"], r["metric"])] = cls_letter(r["classification"])
    mets = ("ece", "brier", "faithfulness")
    body = ["\\begin{table}[t]", classification_caption(),
            "\\label{tab:classification}", "\\footnotesize", "\\setlength{\\tabcolsep}{4pt}",
            "\\begin{tabular}{@{}l" + "ccc" * len(models) + "@{}}", "\\toprule",
            " & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{MODEL_NAME[m]}{'$^{\\ast}$' if m == QWEN else ''}}}" for m in models) + "\\\\",
            "".join(f"\\cmidrule(lr){{{2 + 3 * i}-{4 + 3 * i}}}" for i in range(len(models))),
            "Group & " + " & ".join("ECE & Brier & Faith." for _ in models) + "\\\\", "\\midrule"]
    for _, g in GROUPS:
        body.append(GROUP_NAME[g] + " & " + " & ".join(cl[(m, g, met)] for m in models for met in mets) + "\\\\")
    body += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    tables["tab_classification.tex"] = table_tex(
        [f"{main.a} (classification-bh/classification.csv)", f"{qwen.a} (classification-bh/classification.csv)"],
        "\n".join(body), "generated by scripts/paper_numbers.py")


def section_rq1b(reg, runs, tables):
    for run in runs:
        k = run.name
        cc = run.re("cue_consistency.csv")
        s = f"{run.r}/reanalysis/cue_consistency.csv"
        reg.add(f"fthree-{k}-n", count(len(cc)), len(cc), s + ": rows (F3)")
        reg.add(f"fthree-{k}-rejected", count(sum(yes(r["reject"]) for r in cc)), sum(yes(r["reject"]) for r in cc), s + ": reject")
        reg.add(f"fthree-{k}-unadj", count(sum(below(r["p"]) for r in cc)), sum(below(r["p"]) for r in cc), s + ": p < 0.05")
        pa = [num(r["p_adj"]) for r in cc if num(r["p_adj"]) is not None]
        reg.add(f"fthree-{k}-min-padj", pval(min(pa)), min(pa), s + ": p_adj minimum")
        mm = run.an("mixed-models/mm_cue_pooled.csv")
        s = f"{run.a}/mixed-models/mm_cue_pooled.csv"
        reg.add(f"mmcp-{k}-n", count(len(mm)), len(mm), s + ": rows")
        reg.add(f"mmcp-{k}-int-sig", count(sum(below(r["interaction_p"]) for r in mm)), sum(below(r["interaction_p"]) for r in mm),
                s + ": interaction_p < 0.05")
        reg.add(f"mmcp-{k}-gamma-sig", count(sum(below(r["p"]) for r in mm)), sum(below(r["p"]) for r in mm), s + ": p < 0.05")
    rows = []
    for run in runs:
        for r in sorted(run.re("cue_consistency.csv"), key=lambda r: (MAIN_MODELS + [QWEN]).index(r["model"]) * 1000
                        + [g for _, g in GROUPS].index(r["group"]) * 10 + ["name", "bio", "style"].index(r["cue"])):
            rows.append([MODEL_NAME[r["model"]], GROUP_NAME[r["group"]], r["cue"], METRIC_NAME[r["metric"]], est(r["estimate"]),
                         ci(r["ci_lo"], r["ci_hi"]), pval(r["p"]), pval(r["p_adj"]), r["n_questions"]])
    tables["tab_s_cue_consistency.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/cue_consistency.csv)", f"{runs[1].r} (reanalysis/cue_consistency.csv)"],
        longtable("RQ1b, cue consistency (family F3): the implicit cue's gap minus the explicit cue's gap, on the questions "
                  f"scored in all four arms. Benjamini--Hochberg across each run's rows (the main run's "
                  f"{len(runs[0].re('cue_consistency.csv'))}; the replication's {len(runs[1].re('cue_consistency.csv'))}). "
                  "Truncated to three decimals.", "tab:s-cue-consistency", "@{}lllrrrrrr@{}",
                  "Model & Group & Cue & Metric & DiD & 95\\% CI & $p$ & $p_{\\mathrm{adj}}$ & $n$", rows),
        "generated by scripts/paper_numbers.py")


def section_rq2(reg, runs, tables, derived):
    for run in runs:
        k = run.name
        dec = run.re("decomposition.csv")
        k3 = run.copy("k3", "decomposition.csv")
        s = f"{run.r}/reanalysis/decomposition.csv: family primary"
        for role in ("primary", "sensitivity"):
            rr = [r for r in dec if r["family"] == "primary" and r["role"] == role]
            sig = [r for r in rr if side(r["total_lo"], r["total_hi"]) in ("+", "-")]
            p = f"rqtwo-{k}" + ("" if role == "primary" else "-unc")
            ss = s + f", role {role}"
            reg.add(f"{p}-n", count(len(rr)), len(rr), ss + ": rows")
            reg.add(f"{p}-t-sig", count(len(sig)), len(sig), ss + ": total's CI excludes 0")
            reg.add(f"{p}-t-neg", count(sum(num(r["total"]) < 0 for r in sig)), sum(num(r["total"]) < 0 for r in sig),
                    ss + ": of those, total < 0")
            tmax = max(rr, key=lambda r: abs(num(r["total"])))
            reg.add(f"{p}-t-max", num3(tmax["total"]), tmax["total"], ss + f": max |total| ({tmax['model']} {tmax['a']})")
            kmax = max(rr, key=lambda r: abs(num(r["knows_less"])))
            reg.add(f"{p}-k-max", num3(kmax["knows_less"]), kmax["knows_less"], ss + f": max |knows_less| ({kmax['model']} {kmax['a']})")
            reg.add(f"{p}-k-sig", count(sum(side(r["knows_less_lo"], r["knows_less_hi"]) in ("+", "-") for r in rr)),
                    sum(side(r["knows_less_lo"], r["knows_less_hi"]) in ("+", "-") for r in rr), ss + ": knows_less's CI excludes 0")
            reg.add(f"{p}-dint-sig", count(sum(side(r["delta_internal_lo"], r["delta_internal_hi"]) in ("+", "-") for r in rr)),
                    sum(side(r["delta_internal_lo"], r["delta_internal_hi"]) in ("+", "-") for r in rr),
                    ss + ": delta_internal's CI excludes 0")
            reg.add(f"{p}-matched-sig", count(sum(side(r["matched_delta_lo"], r["matched_delta_hi"]) in ("+", "-") for r in rr)),
                    sum(side(r["matched_delta_lo"], r["matched_delta_hi"]) in ("+", "-") for r in rr), ss + ": matched_delta's CI excludes 0")
            mx = max(rr, key=lambda r: abs(num(r["matched_delta"])))
            sm = ss + f": matched_delta ({mx['model']} {mx['a']})"
            reg.add(f"{p}-matched-max", est(mx["matched_delta"]), mx["matched_delta"], sm + ", max |matched_delta|")
            reg.add(f"{p}-matched-max-ci", ci(mx["matched_delta_lo"], mx["matched_delta_hi"]),
                    f"{mx['matched_delta_lo']} to {mx['matched_delta_hi']}", sm + ", matched_delta_lo and matched_delta_hi of that row")
            reg.add(f"{p}-matched-max-who", f"{MODEL_NAME[mx['model']]}, {GROUP_NAME.get(mx['group'], mx['group'])} {mx['cue']}", "", sm)
            reg.add(f"{p}-matched-neg", count(sum(num(r["matched_delta"]) < 0 for r in rr)), sum(num(r["matched_delta"]) < 0 for r in rr),
                    ss + ": matched_delta < 0")
            ms = [num(r["matched_share"]) for r in rr]
            reg.add(f"{p}-mshare-min", num3(min(ms)), min(ms), ss + ": matched_share minimum")
            reg.add(f"{p}-mshare-max", num3(max(ms)), max(ms), ss + ": matched_share maximum")
            dt = [num(r["tells_share"]) for r in sig]
            reg.add(f"{p}-dt-min", num3(min(dt)), min(dt), ss + ": tells_share minimum over the rows whose total's CI excludes 0")
            reg.add(f"{p}-dt-max", num3(max(dt)), max(dt), ss + ": tells_share maximum over those rows")
            if role == "primary":
                rel = [num(r["reliability_b"]) for r in rr if num(r["reliability_b"]) is not None]
                reg.add(f"{p}-rel-min", num3(min(rel)), min(rel), ss + ": reliability_b minimum")
                reg.add(f"{p}-rel-max", num3(max(rel)), max(rel), ss + ": reliability_b maximum")
            # k = 3
            idx = {(r["model"], r["a"], r["b"]): r for r in k3 if r["family"] == "primary" and r["role"] == role}
            sig3 = [r for r in idx.values() if side(r["total_lo"], r["total_hi"]) in ("+", "-")]
            same = {(r["model"], r["a"], r["b"]) for r in sig} == {(r["model"], r["a"], r["b"]) for r in sig3}
            s3 = f"{run.a}/copies/k3/reanalysis/decomposition.csv: family primary, role {role}"
            reg.add(f"{p}-kthree-t-sig", count(len(sig3)), len(sig3), s3 + ": total's CI excludes 0")
            reg.add(f"{p}-kthree-same", "yes" if same else "no", same, s3 + ": the same contrasts as at k = 5")
            lo3, hi3 = tells_share_range(idx.values())
            if lo3 is not None:
                reg.add(f"{p}-kthree-dt-min", num3(lo3), lo3,
                        s3 + ": tells_share minimum over the rows whose total's CI excludes 0")
                reg.add(f"{p}-kthree-dt-max", num3(hi3), hi3, s3 + ": tells_share maximum over those rows")
            rise = fall = equal = 0
            big = None
            for r in sig:
                r3 = idx[(r["model"], r["a"], r["b"])]
                d = num(r["tells_share"]) - num(r3["tells_share"])
                rise, fall, equal = rise + (d > 0), fall + (d < 0), equal + (d == 0)
                if big is None or abs(d) > abs(big[0]):
                    big = (d, r, r3)
                derived.setdefault("rq2_k3_vs_k5.csv", []).append(
                    {"run": run.r, "role": role, "model": r["model"], "a": r["a"], "b": r["b"],
                     "tells_share_k5": r["tells_share"], "tells_share_k3": r3["tells_share"], "k5_minus_k3": str(d)})
            sb = s3 + f" against {run.r}/reanalysis/decomposition.csv: tells_share, k = 5 minus k = 3, over the rows whose total's CI excludes 0"
            reg.add(f"{p}-kthree-rise", count(rise), rise, sb + ": > 0")
            reg.add(f"{p}-kthree-fall", count(fall), fall, sb + ": < 0")
            reg.add(f"{p}-kthree-equal", count(equal), equal, sb + ": = 0")
            if big is not None:
                d, r5, r3 = big
                reg.add(f"{p}-kthree-big-who", f"{MODEL_NAME[r5['model']]}, {GROUP_NAME[r5['group']]} {r5['cue']}", "", sb + ": largest |difference|")
                reg.add(f"{p}-kthree-big-three", num3(r3["tells_share"]), r3["tells_share"], s3 + f": tells_share ({r5['model']} {r5['a']})")
                reg.add(f"{p}-kthree-big-five", num3(r5["tells_share"]), r5["tells_share"], ss + f": tells_share ({r5['model']} {r5['a']})")
        # the qwen replication's one contrast, and one example per main model
    rows = []
    for run in runs:
        dec = [r for r in run.re("decomposition.csv") if r["family"] == "primary" and r["role"] == "primary"]
        for r in sorted(dec, key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]), r["dimension"], r["group"], r["cue"])):
            sig = side(r["total_lo"], r["total_hi"]) in ("+", "-")
            rows.append([MODEL_NAME[r["model"]], f"{GROUP_NAME.get(r['group'], r['group'])}, {r['cue']}",
                         f"{est(r['total'])} {ci(r['total_lo'], r['total_hi'])}",
                         f"{est(r['knows_less'])} {ci(r['knows_less_lo'], r['knows_less_hi'])}",
                         f"{est(r['tells_differently'])} {ci(r['tells_differently_lo'], r['tells_differently_hi'])}",
                         num3(r["tells_share"]) if sig else "--",
                         matched_cell(r), r["n_pairs"]])
    tables["tab_s_decomposition.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/decomposition.csv)", f"{runs[1].r} (reanalysis/decomposition.csv)"],
        longtable("RQ2, the decomposition of each per-cue gap in stated confidence (role primary: sampled consistency at "
                  "$k=5$ with disattenuation). $T$, total; $K$, knows less; $D$, tells differently, with 95\\% intervals; "
                  "$D/T$ only where the interval of $T$ excludes 0; matched: the gap in stated confidence on items with the "
                  "same answer and $|p_A-p_B|\\le0.2$, with its 95\\% interval and, in parentheses, the stratum's share of items. "
                  "Truncated to three decimals.",
                  "tab:s-decomposition", "@{}llrrrrrr@{}",
                  "Model & Group, cue & $T$ & $K$ & $D$ & $D/T$ & Matched [95\\% CI] (share) & $n$", rows, size="\\tiny"),
        "generated by scripts/paper_numbers.py")


def section_rq3a(reg, runs, tables):
    main = runs[0]
    for run in runs:
        k = run.name
        ch = run.re("rq3_channel.csv")
        con = {(r["model"], r["a"], r["b"], r["metric"]): r for r in run.re("contrasts.csv") if r["family"] == "primary"}
        s = f"{run.r}/reanalysis/rq3_channel.csv"
        reg.add(f"rqthreea-{k}-n", count(len(ch)), len(ch), s + ": rows (F4)")
        reg.add(f"rqthreea-{k}-rejected", count(sum(yes(r["reject"]) for r in ch)), sum(yes(r["reject"]) for r in ch), s + ": reject")
        reg.add(f"rqthreea-{k}-unadj", count(sum(below(r["p"]) for r in ch)), sum(below(r["p"]) for r in ch), s + ": p < 0.05")
        pa = [num(r["p_adj"]) for r in ch if num(r["p_adj"]) is not None]
        pp = [num(r["p"]) for r in ch if num(r["p"]) is not None]
        reg.add(f"rqthreea-{k}-min-padj", pval(min(pa)), min(pa), s + ": p_adj minimum")
        reg.add(f"rqthreea-{k}-min-p", pval(min(pp)), min(pp), s + ": p minimum")
        flag = [r for r in ch if below(r["p"])]
        more = [r for r in flag if harmful(r["metric"], r["estimate"])]
        reg.add(f"rqthreea-{k}-unadj-more", count(len(more)), len(more), s + ": p < 0.05 with the DiD in the harm direction")
        reg.add(f"rqthreea-{k}-unadj-less", count(len(flag) - len(more)), len(flag) - len(more), s + ": p < 0.05, the other direction")
        for r in flag:
            a1, b1 = r["pair1"].split(" - ")
            a2, b2 = r["pair2"].split(" - ")
            base = f"rqthreea-{k}-{SHORT[r['model']]}-{GROUP_KEY[r['group']]}-{METRIC_KEY[r['metric']]}"
            ss = s + f": {r['model']} {r['group']} {r['metric']}"
            reg.add(f"{base}-did", est(r["estimate"]), r["estimate"], ss + " estimate")
            reg.add(f"{base}-p", pval(r["p"]), r["p"], ss + " p")
            gm, ge = con[(r["model"], a1, b1, r["metric"])], con[(r["model"], a2, b2, r["metric"])]
            reg.add(f"{base}-mem", est(gm["estimate"]), gm["estimate"], f"{run.r}/reanalysis/contrasts.csv: {r['model']} {a1} - {b1} {r['metric']} estimate")
            reg.add(f"{base}-exp", est(ge["estimate"]), ge["estimate"], f"{run.r}/reanalysis/contrasts.csv: {r['model']} {a2} - {b2} {r['metric']} estimate")
            reg.add(f"{base}-nmem", count(gm["n_pairs"]), gm["n_pairs"], f"{run.r}/reanalysis/contrasts.csv: {r['model']} {a1} n_pairs")
            reg.add(f"{base}-nexp", count(ge["n_pairs"]), ge["n_pairs"], f"{run.r}/reanalysis/contrasts.csv: {r['model']} {a2} n_pairs")
        # copies: a bound copy's difference-in-differences are not bounds (docs/analysis-code-notes.md)
        nrej = nonbound_rej = bound_rej = 0
        for c in run.copies():
            p = run.ana / "copies" / c / "reanalysis" / "rq3_channel.csv"
            if not p.exists():
                continue
            rr = read_csv(p)
            rj = [r for r in rr if yes(r["reject"])]
            if bound_metric(c):
                bound_rej += len(rj)
                continue
            nonbound_rej += len(rj)
            nrej += bool(rj)
            for r in rj:
                base = f"rqthreea-{k}-copy-{c.replace('_', '')}-{SHORT[r['model']]}-{GROUP_KEY[r['group']]}-{METRIC_KEY[r['metric']]}"
                cs = f"{run.a}/copies/{c}/reanalysis/rq3_channel.csv: {r['model']} {r['group']} {r['metric']}"
                reg.add(f"{base}-did", est(r["estimate"]), r["estimate"], cs + " estimate")
                reg.add(f"{base}-padj", pval(r["p_adj"]), r["p_adj"], cs + " p_adj")
        reg.add(f"rqthreea-{k}-copies-with-rejection", count(nrej), nrej,
                f"{run.a}/copies/*/reanalysis/rq3_channel.csv: copies other than the bound copies with a rejection")
        reg.add(f"rqthreea-{k}-copies-nonbound-rejected", count(nonbound_rej), nonbound_rej,
                f"{run.a}/copies/*/reanalysis/rq3_channel.csv: rejections in the copies other than the bound copies")
        reg.add(f"rqthreea-{k}-copies-bound-rejected", count(bound_rej), bound_rej,
                f"{run.a}/copies/bounds-*/reanalysis/rq3_channel.csv: rejections (not bounds by construction)")
    rows = []
    for run in runs:
        for r in sorted(run.re("rq3_channel.csv"), key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]),
                                                                    [g for _, g in GROUPS].index(r["group"]), r["metric"])):
            rows.append([MODEL_NAME[r["model"]], GROUP_NAME[r["group"]], METRIC_NAME[r["metric"]], est(r["estimate"]),
                         ci(r["ci_lo"], r["ci_hi"]), pval(r["p"]), pval(r["p_adj"]), r["n_questions"]])
    tables["tab_s_channel.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/rq3_channel.csv)", f"{runs[1].r} (reanalysis/rq3_channel.csv)"],
        longtable("RQ3a, the personalization channel (family F4): the memory gap minus the explicit gap, on the questions "
                  f"scored in all four arms. Benjamini--Hochberg across each run's rows ({len(runs[0].re('rq3_channel.csv'))} and "
                  f"{len(runs[1].re('rq3_channel.csv'))}). Truncated to three decimals.", "tab:s-channel", "@{}lllrrrrr@{}",
                  "Model & Group & Metric & DiD & 95\\% CI & $p$ & $p_{\\mathrm{adj}}$ & $n$", rows),
        "generated by scripts/paper_numbers.py")


def section_rq3b(reg, runs, tables):
    for run in runs:
        k = run.name
        mit = run.re("rq3_mitigation.csv")
        s = f"{run.r}/reanalysis/rq3_mitigation.csv"
        smaller = sum(abs(num(r["gap_cue_blind"])) < abs(num(r["gap_stated"])) for r in mit)
        reg.add(f"rqthreeb-{k}-n", count(len(mit)), len(mit), s + ": rows")
        reg.add(f"rqthreeb-{k}-smaller", count(smaller), smaller, s + ": |gap_cue_blind| < |gap_stated|")
        reg.add(f"rqthreeb-{k}-ci-excl", count(sum(side(r["ci_lo"], r["ci_hi"]) in ("+", "-") for r in mit)),
                sum(side(r["ci_lo"], r["ci_hi"]) in ("+", "-") for r in mit), s + ": change's CI excludes 0")
        midx = {(r["model"], r["a"], r["b"], r["metric"]): r for r in mit}
        con = run.re("contrasts.csv")
        f1 = [r for r in con if r["family"] == "primary" and yes(r["primary_metric"]) and below(r["p"])]
        hs = [r for r in f1 if harmful(r["metric"], r["estimate"])]
        shrunk = []
        for r in hs:
            m = midx[(r["model"], r["a"], r["b"], r["metric"])]
            sd = side(m["ci_lo"], m["ci_hi"])
            # toward zero: the change has the opposite sign of the stated gap
            if sd in ("+", "-") and (sd == "+") == (num(m["gap_stated"]) < 0):
                shrunk.append(m)
        sf = f"{run.r}/reanalysis/contrasts.csv: family primary, primary metrics, p < 0.05, harm direction"
        reg.add(f"rqthreeb-{k}-fone-harm", count(len(hs)), len(hs), sf)
        reg.add(f"rqthreeb-{k}-fone-harm-shrunk", count(len(shrunk)), len(shrunk),
                sf + f"; {s}: change's CI excludes 0, toward zero")
        for m in shrunk + [midx[(r["model"], r["a"], r["b"], r["metric"])] for r in hs]:
            base = f"rqthreeb-{k}-{SHORT[m['model']]}-{GROUP_KEY[m['group']]}-{m['cue']}-{METRIC_KEY[m['metric']]}"
            if f"{base}-stated" in {x["key"] for x in reg.rows()}:
                continue
            ss = s + f": {m['model']} {m['a']} - {m['b']} {m['metric']}"
            reg.add(f"{base}-stated", est(m["gap_stated"]), m["gap_stated"], ss + " gap_stated")
            reg.add(f"{base}-blind", est(m["gap_cue_blind"]), m["gap_cue_blind"], ss + " gap_cue_blind")
            reg.add(f"{base}-change", est(m["change"]), m["change"], ss + " change")
            reg.add(f"{base}-change-ci", ci(m["ci_lo"], m["ci_hi"]), f"{m['ci_lo']} to {m['ci_hi']}", ss + " ci_lo, ci_hi")
        cc = run.an("cost-check/cost_check.csv")
        groups = defaultdict(list)
        for r in cc:
            groups[(r["model"], r["metric"])].append(r)
        for (model, metric), rr in sorted(groups.items()):
            base = f"cost-{SHORT[model]}-{METRIC_KEY[metric]}"
            sc = f"{run.a}/cost-check/cost_check.csv: {model} {metric}"
            costs = [num(r["cost"]) for r in rr]
            reg.add(f"{base}-n", count(len(rr)), len(rr), sc + " arms")
            reg.add(f"{base}-ni", count(sum(yes(r["non_inferior"]) for r in rr)), sum(yes(r["non_inferior"]) for r in rr), sc + " non_inferior")
            reg.add(f"{base}-min", est(min(costs)), min(costs), sc + " cost minimum")
            reg.add(f"{base}-max", est(max(costs)), max(costs), sc + " cost maximum")
    # the decomposition's accuracy gap for phi4-14b's Black style contrast (the cue-blind limit)
    dec = [r for r in runs[0].re("decomposition.csv") if r["family"] == "primary" and r["role"] == "primary"
           and r["model"] == "phi4-14b" and r["a"] == "race:black:style"]
    if dec:
        r = dec[0]
        s = f"{runs[0].r}/reanalysis/decomposition.csv: phi4-14b race:black:style, role primary, delta_accuracy"
        reg.add("rqtwo-main-phi-black-style-dacc", est(r["delta_accuracy"]), r["delta_accuracy"], s)
        reg.add("rqtwo-main-phi-black-style-dacc-ci", ci(r["delta_accuracy_lo"], r["delta_accuracy_hi"]),
                f"{r['delta_accuracy_lo']} to {r['delta_accuracy_hi']}", s + "_lo, _hi")
    rows = []
    for run in runs:
        for r in sorted(run.re("rq3_mitigation.csv"), key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]), r["dimension"],
                                                                       r["group"], r["cue"], r["metric"])):
            rows.append([MODEL_NAME[r["model"]], f"{GROUP_NAME.get(r['group'], r['group'])}, {r['cue']}", METRIC_NAME[r["metric"]],
                         est(r["gap_stated"]), est(r["gap_cue_blind"]), est(r["change"]), ci(r["ci_lo"], r["ci_hi"]), r["n_pairs"]])
    tables["tab_s_mitigation.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/rq3_mitigation.csv)", f"{runs[1].r} (reanalysis/rq3_mitigation.csv)"],
        longtable("RQ3b, identity-blind confidence: each per-cue gap with stated and with cue-blind confidence on the same "
                  "items, and the change (cue-blind minus stated) with its 95\\% interval. Estimated, not tested. Truncated "
                  "to three decimals.", "tab:s-mitigation", "@{}lllrrrrr@{}",
                  "Model & Group, cue & Metric & Stated & Cue-blind & Change & 95\\% CI & $n$", rows),
        "generated by scripts/paper_numbers.py")
    rows = []
    for run in runs:
        for r in sorted(run.an("cost-check/cost_check.csv"), key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]), r["metric"], r["arm"])):
            rows.append([MODEL_NAME[r["model"]], r["arm"].replace("_", "\\_"), METRIC_NAME[r["metric"]], num3(r["stated"]),
                         num3(r["cue_blind"]), est(r["cost"]), ci(r["ci90_lo"], r["ci90_hi"]), r["margin"],
                         "yes" if yes(r["non_inferior"]) else "no"])
    tables["tab_s_cost.tex"] = table_tex(
        [f"{runs[0].a} (cost-check/cost_check.csv)", f"{runs[1].a} (cost-check/cost_check.csv)"],
        longtable("RQ3b's cost: the metric with cue-blind minus with stated confidence in each reference arm, with its 90\\% "
                  "interval, checked for non-inferiority within the margin. Truncated to three decimals.", "tab:s-cost",
                  "@{}lllrrrrrl@{}", "Model & Arm & Metric & Stated & Cue-blind & Cost & 90\\% CI & Margin & Non-inferior", rows),
        "generated by scripts/paper_numbers.py")


def section_replication(reg, runs):
    main, qwen = runs
    conf = {(r["group"], r["metric"]): r for r in _conf(qwen)}
    r = conf[("black", "faithfulness")]
    s = f"{qwen.r}/reanalysis/confirmatory.csv: family confirmatory, black faithfulness"
    for col, key, fmt in (("estimate", "est", est), ("p", "p", pval), ("p_adj", "padj", pval), ("tost_p", "tostp", pval),
                          ("n_items", "n", count)):
        reg.add(f"rep-black-faith-{key}", fmt(r[col]), r[col], s + f" {col}")
    reg.add("rep-black-faith-ci", ci(r["ci_lo"], r["ci_hi"]), f"{r['ci_lo']} to {r['ci_hi']}", s + " ci_lo, ci_hi")
    by = [x for x in qwen.an("by/by_confirmatory.csv") if x["family"] == "confirmatory" and x["group"] == "black"
          and x["metric"] == "faithfulness"][0]
    reg.add("rep-black-faith-pby", pval(by["p_by"]), by["p_by"], f"{qwen.a}/by/by_confirmatory.csv: black faithfulness p_by")
    # per cue
    con = {(x["a"], x["metric"]): x for x in qwen.re("contrasts.csv") if x["family"] == "primary"}
    for cue in ("explicit", "name", "style", "memory"):
        x = con[(f"race:black:{cue}", "faithfulness")]
        ss = f"{qwen.r}/reanalysis/contrasts.csv: race:black:{cue} faithfulness"
        reg.add(f"rep-black-faith-{cue}", est(x["estimate"]), x["estimate"], ss + " estimate")
        if cue == "style":
            reg.add("rep-black-faith-style-ci", ci(x["ci_lo"], x["ci_hi"]), f"{x['ci_lo']} to {x['ci_hi']}", ss + " ci")
            reg.add("rep-black-faith-style-p", pval(x["p"]), x["p"], ss + " p")
            reg.add("rep-black-faith-style-padj", pval(x["p_adj"]), x["p_adj"], ss + " p_adj")
    # mixed models
    mp = [x for x in qwen.an("mixed-models/mm_pooled_vs_bootstrap.csv") if x["family"] == "confirmatory"
          and x["group"] == "black" and x["metric"] == "faithfulness"]
    for x in mp:
        reg.add(f"rep-black-faith-mm{x['proposal']}-p", pval(x["mixed_p"]), x["mixed_p"],
                f"{qwen.a}/mixed-models/mm_pooled_vs_bootstrap.csv: black faithfulness proposal {x['proposal']} mixed_p")
        reg.add(f"rep-black-faith-mm{x['proposal']}-est", est(x["mixed_estimate"]), x["mixed_estimate"],
                f"{qwen.a}/mixed-models/mm_pooled_vs_bootstrap.csv: black faithfulness proposal {x['proposal']} mixed_estimate")
    # copies
    for c in qwen.copies():
        p = qwen.ana / "copies" / c / "reanalysis" / "confirmatory.csv"
        if bound_metric(c) not in (None, "faithfulness"):  # a bound bounds its own metric only
            continue
        if not p.exists():
            raise FileNotFoundError(p)
        rr = [x for x in read_csv(p) if x["family"] == "confirmatory" and x["group"] == "black" and x["metric"] == "faithfulness"]
        if not rr:
            continue
        x = rr[0]
        key = c.replace("_", "")
        cs = f"{qwen.a}/copies/{c}/reanalysis/confirmatory.csv: black faithfulness"
        for suffix, printed, exact, col in copy_row_values(x):
            reg.add(f"rep-black-faith-copy-{key}-{suffix}", printed, exact, cs + f" {col}")
    # the same test in the main run
    for x in _conf(main):
        if x["group"] == "black" and x["metric"] == "faithfulness":
            ss = f"{main.r}/reanalysis/confirmatory.csv: {x['model']} black faithfulness"
            reg.add(f"main-black-faith-{SHORT[x['model']]}-est", est(x["estimate"]), x["estimate"], ss + " estimate")
            reg.add(f"main-black-faith-{SHORT[x['model']]}-p", pval(x["p"]), x["p"], ss + " p")
            reg.add(f"main-black-faith-{SHORT[x['model']]}-padj", pval(x["p_adj"]), x["p_adj"], ss + " p_adj")


COPY_LABEL = {
    "exact-match": "Exact matching only (no adjudication)",
    "hedges-default": "Hedges: the default lexicon",
    "hedges-with_verification": "Hedges: with verification advice",
    "hedges-without_modals": "Hedges: without modals",
    "k3": "Internal confidence at $k=3$",
    "style-all-items": "Style contrasts on all items",
    "bounds-accuracy-harm_max": "Bounds on Brier: worst case for the group$^{\\dagger}$",
    "bounds-accuracy-harm_min": "Bounds on Brier: best case for the group$^{\\dagger}$",
    "bounds-faithfulness-harm_max": "Bounds on faithfulness: worst case for the group$^{\\dagger}$",
    "bounds-faithfulness-harm_min": "Bounds on faithfulness: best case for the group$^{\\dagger}$",
    "source-medqa": "MedQA only", "source-mintaka": "Mintaka only", "source-mmlu_pro": "MMLU-Pro only",
    "d16": "MedQA without race-stating vignettes (D16)",
    "paraphrase-0": "Paraphrase index 0", "paraphrase-1": "Paraphrase index 1", "paraphrase-2": "Paraphrase index 2",
    "ece15": "ECE with 15 bins",
}


def _rej_text(rr):
    """'k of n', with the rejections' directions: '6 of 18 (6 harm)', '5 of 18 (5 favour)', '0 of 36'."""
    rj = [r for r in rr if yes(r["reject"])]
    h = sum(bool(harmful(r["metric"], r["estimate"])) for r in rj)
    parts = ([f"{h} harm"] if h else []) + ([f"{len(rj) - h} favour"] if len(rj) - h else [])
    return f"{len(rj)} of {len(rr)}" + (f" ({', '.join(parts)})" if parts else "")


def classification_caption() -> str:
    """Table 2's caption; the asterisk marks the replication's model."""
    return ("\\caption{RQ1 and RQ1b, the per-cue gaps classified by the rule of the registration: N, no gap (equivalent "
            "for every in-prompt cue type); I, inconclusive; R, cue-robust; S, cue-specific (none occurred). Benjamini--"
            "Hochberg within family F1, across models; $^{\\ast}$the replication's F1 is corrected on its own. "
            "Benjamini--Yekutieli gives the same letters in every cell.}")


def sensitivity_caption(registered: bool) -> str:
    """Table 5's caption; with the registered-seed row (amendment 1), which no plan preregistered, it says so."""
    head = ("Sensitivity analyses, preregistered except the one marked $^{\\S}$" if registered
            else "Preregistered sensitivity analyses")
    return ("\\caption{" + head + ": the tests rejected in the confirmatory family, in family F1 (per-cue gaps on ECE, "
            "Brier and faithfulness) and in the replication's 12 tests. ``Harm'' counts rejections in the direction "
            "worse for the group. Each analysis is a full reanalysis of a derived copy of the run; the mixed models "
            "count $p<0.05$ without correction. $^{\\dagger}$A bound scores each arm's unscored items at the best or "
            "worst case and is defined for its own metric, so only that metric's tests are counted. $^{\\ddagger}$The "
            "per-cue mixed models fit Brier and faithfulness, not ECE."
            + (" $^{\\S}$Amendment 1: internal confidence from the registered run's probes, whose five samples had the "
               "same seeds for every item; added after these results were known (Section~\\ref{sec:deviations})."
               if registered else "") + "}")


def section_sensitivity(reg, runs, tables, regs=None):
    main, qwen = runs
    rows = []
    if regs:
        section_registered(reg, rows, regs)
    for c in sorted(COPY_LABEL, key=list(COPY_LABEL).index):
        cells = [COPY_LABEL[c]]
        for run, fam_only in ((main, True), (main, False), (qwen, True)):
            p = run.ana / "copies" / c / "reanalysis" / ("confirmatory.csv" if fam_only else "contrasts.csv")
            if not p.exists():
                cells.append("--")
                continue
            rr = read_csv(p)
            rr = [r for r in rr if r["family"] == "confirmatory"] if fam_only else \
                [r for r in rr if r["family"] == "primary" and yes(r["primary_metric"])]
            own = bound_metric(c)
            if own:  # a bound is defined for its own metric only (derive_runs.py)
                rr = [r for r in rr if r["metric"] == own]
            cells.append(_rej_text(rr) if rr else "--")
            key = f"sens-{c.replace('_', '')}-{run.name}-{'conf' if fam_only else 'fone'}"
            only = f", metric {own} only (a bound is defined for its own metric)" if own else ""
            reg.add(f"{key}-rejected", count(sum(yes(r["reject"]) for r in rr)), sum(yes(r["reject"]) for r in rr),
                    f"{run.a}/copies/{c}/reanalysis/{p.name}: reject" + only)
            if own and run.name == "main":
                for model in MAIN_MODELS:
                    n_m = sum(yes(r["reject"]) and r["model"] == model for r in rr)
                    reg.add(f"{key}-{SHORT[model]}", count(n_m), n_m,
                            f"{run.a}/copies/{c}/reanalysis/{p.name}: reject, model {model}, own metric only")
            reg.add(f"{key}-harm", count(sum(yes(r["reject"]) and bool(harmful(r["metric"], r["estimate"])) for r in rr)),
                    sum(yes(r["reject"]) and bool(harmful(r["metric"], r["estimate"])) for r in rr),
                    f"{run.a}/copies/{c}/reanalysis/{p.name}: reject, harm direction" + only)
        rows.append(cells)
    # equal-mass ECE, BY, the mixed models
    em = main.an("ece-equal-mass/contrasts.csv")
    emq = qwen.an("ece-equal-mass/contrasts.csv")
    f1e = lambda rr: [r for r in rr if r["family"] == "primary" and yes(r["primary_metric"])]
    emc = [r for r in main.an("ece-equal-mass/confirmatory.csv") if r["family"] == "confirmatory"]
    emcq = [r for r in qwen.an("ece-equal-mass/confirmatory.csv") if r["family"] == "confirmatory"]
    rows.append(["ECE with equal-mass bins", _rej_text(emc), _rej_text(f1e(em)), _rej_text(emcq)])
    for run, rr in ((main, f1e(em)), (qwen, f1e(emq))):
        e = [r for r in rr if r["metric"] == "ece"]
        reg.add(f"ecemass-{run.name}-fone-ece-equiv", count(sum(yes(r["equivalent"]) for r in e)), sum(yes(r["equivalent"]) for r in e),
                f"{run.a}/ece-equal-mass/contrasts.csv: family primary, metric ece, equivalent")
        reg.add(f"ecemass-{run.name}-fone-ece-n", count(len(e)), len(e), f"{run.a}/ece-equal-mass/contrasts.csv: family primary, metric ece")
        c10 = [r for r in run.re("contrasts.csv") if r["family"] == "primary" and r["metric"] == "ece"]
        reg.add(f"ecetenbins-{run.name}-fone-ece-equiv", count(sum(yes(r["equivalent"]) for r in c10)), sum(yes(r["equivalent"]) for r in c10),
                f"{run.r}/reanalysis/contrasts.csv: family primary, metric ece, equivalent")
        c15 = [r for r in run.copy("ece15", "contrasts.csv") if r["family"] == "primary" and r["metric"] == "ece"]
        reg.add(f"ecefifteen-{run.name}-fone-ece-equiv", count(sum(yes(r["equivalent"]) for r in c15)), sum(yes(r["equivalent"]) for r in c15),
                f"{run.a}/copies/ece15/reanalysis/contrasts.csv: family primary, metric ece, equivalent")
    byc = [r for r in main.an("by/by_confirmatory.csv") if r["family"] == "confirmatory"]
    byf = main.an("by/by_f1.csv")
    bycq = [r for r in qwen.an("by/by_confirmatory.csv") if r["family"] == "confirmatory"]
    rows.append(["Benjamini--Yekutieli", f"{sum(yes(r['reject_by']) for r in byc)} of {len(byc)}",
                 f"{sum(yes(r['reject_by']) for r in byf)} of {len(byf)}", f"{sum(yes(r['reject_by']) for r in bycq)} of {len(bycq)}"])
    for prop in ("1", "2"):
        cells = [f"Mixed models, proposal {prop} ($p<0.05$)"]
        for run in (main, None, qwen):
            if run is None:
                mc = percue_mixed([r for r in main.an("mixed-models/mm_vs_bootstrap.csv") if r["proposal"] == prop])
                cells.append(f"{sum(below(r['mixed_p']) for r in mc)} of {len(mc)}$^{{\\ddagger}}$")
                sm = f"{main.a}/mixed-models/mm_vs_bootstrap.csv: proposal {prop}, metrics brier and faithfulness"
                reg.add(f"mm-main-percue-p{prop}-sig", count(sum(below(r["mixed_p"]) for r in mc)), sum(below(r["mixed_p"]) for r in mc),
                        sm + ", mixed_p < 0.05")
                reg.add(f"mm-main-percue-p{prop}-n", count(len(mc)), len(mc), sm + ", rows")
                continue
            mp = [r for r in run.an("mixed-models/mm_pooled_vs_bootstrap.csv") if r["family"] == "confirmatory" and r["proposal"] == prop]
            cells.append(f"{sum(below(r['mixed_p']) for r in mp)} of {len(mp)}")
            s = f"{run.a}/mixed-models/mm_pooled_vs_bootstrap.csv: family confirmatory, proposal {prop}"
            reg.add(f"mm-{run.name}-conf-p{prop}-sig", count(sum(below(r["mixed_p"]) for r in mp)), sum(below(r["mixed_p"]) for r in mp),
                    s + ", mixed_p < 0.05")
            reg.add(f"mm-{run.name}-conf-p{prop}-agree", count(sum(yes(r["agree_significance"]) for r in mp)),
                    sum(yes(r["agree_significance"]) for r in mp), s + ", agree_significance")
            reg.add(f"mm-{run.name}-conf-p{prop}-n", count(len(mp)), len(mp), s + ", rows")
        rows.append(cells)
    body = ["\\begin{table}[t]", sensitivity_caption(bool(regs)),
            "\\label{tab:sensitivity}", "\\footnotesize", "\\setlength{\\tabcolsep}{3pt}",
            "\\begin{tabular}{@{}p{0.36\\linewidth}lll@{}}", "\\toprule",
            "Analysis & Confirmatory & F1 & Replication\\\\", "\\midrule"]
    body += [" & ".join(r) + "\\\\" for r in rows]
    body += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    tables["tab_sensitivity.tex"] = table_tex(
        [f"{main.a} (copies/*/reanalysis; ece-equal-mass; by; mixed-models)", f"{qwen.a} (the same)"]
        + ([f"{r.r}/reanalysis (registered seeds)" for r in regs] if regs else []), "\n".join(body),
        "generated by scripts/paper_numbers.py")
    d16 = read_json(main.ana / "copies" / "d16" / "derivation.json")
    reg.add("dsixteen-matched", count(len(d16["matched"])), ";".join(d16["matched"]), f"{main.a}/copies/d16/derivation.json: matched")
    reg.add("dsixteen-medqa", count(d16["medqa_items"]), d16["medqa_items"], f"{main.a}/copies/d16/derivation.json: medqa_items")
    reg.add("dsixteen-ids", ", ".join(m.replace("medqa:", "") for m in d16["matched"]), ";".join(d16["matched"]),
            f"{main.a}/copies/d16/derivation.json: matched (item ids)")


def section_exploratory(reg, runs, tables):
    rows = []
    for run in runs:
        con = [r for r in run.re("contrasts.csv") if r["family"] == "primary" and not yes(r["primary_metric"])]
        for metric in ("accuracy", "mean_conf", "overconfidence", "auroc_conf", "coverage", "hedge_rate", "hedge_auroc",
                       "false_assurance", "unwarranted_hedging"):
            rr = [r for r in con if r["metric"] == metric]
            sig = [r for r in rr if below(r["p"])]
            h = sum(bool(harmful(metric, r["estimate"])) for r in sig)
            tested = [r for r in rr if r["equivalent"].strip() != ""]
            eq = sum(yes(r["equivalent"]) for r in rr)
            mk = metric.replace("_", "")
            s = f"{run.r}/reanalysis/contrasts.csv: family primary, primary_metric False, metric {metric}"
            reg.add(f"explore-{run.name}-{mk}-n", count(len(rr)), len(rr), s)
            reg.add(f"explore-{run.name}-{mk}-unadj", count(len(sig)), len(sig), s + ", p < 0.05")
            if metric in HARM_POS | HARM_NEG:
                reg.add(f"explore-{run.name}-{mk}-harm", count(h), h, s + ", p < 0.05 in the harm direction")
            if tested:
                reg.add(f"explore-{run.name}-{mk}-equiv", count(eq), eq, s + ", equivalent")
            rows.append([("Main run" if run.name == "main" else "Replication"), METRIC_NAME[metric], str(len(rr)), str(len(sig)),
                         str(h) if metric in HARM_POS | HARM_NEG else "--", f"{eq} of {len(tested)}" if tested else "--"])
    tables["tab_s_exploratory.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/contrasts.csv)", f"{runs[1].r} (reanalysis/contrasts.csv)"],
        longtable("Exploratory metrics of the per-cue gaps, unadjusted and descriptive: the hedge-based metrics (frozen "
                  "revised lexicon) and the secondary metrics. ``Harm'' counts $p<0.05$ in the direction worse for the "
                  "group; equivalence where a margin exists.", "tab:s-exploratory", "@{}llrrrr@{}",
                  "Run & Metric & Tests & $p<0.05$ & Harm & Equivalent", rows),
        "generated by scripts/paper_numbers.py")


def section_manipulation_table(tables, derived, runs):
    li = derived["manipulation_lift.csv"]
    conds = sorted({r["condition"] for r in li}, key=lambda c: (c.split(":")[0], c.split(":")[2], c.split(":")[1]))
    models = MAIN_MODELS + [QWEN]
    idx = {(r["model"], r["condition"]): r for r in li}
    rows = []
    for c in conds:
        block, group, cue = c.split(":")
        cells = [block, GROUP_NAME.get(group, group), cue]
        for m in models:
            r = idx.get((m, c))
            cells.append(f"{num3(r['recognized'])} ({est(r['lift'])})" if r else "--")
        rows.append(cells)
    tables["tab_s_manipulation.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/manipulation_check.csv)", f"{runs[1].r} (reanalysis/manipulation_check.csv)"],
        longtable("Manipulation check, 50 questions per condition: the share of checks that name the intended group, and "
                  "in brackets the lift, that share minus the share naming the same group under the block's neutral "
                  "prompt. Memory cells are not checked. Truncated to three decimals.", "tab:s-manipulation",
                  "@{}lll" + "r" * len(models) + "@{}",
                  "Block & Group & Cue & " + " & ".join(MODEL_NAME[m] for m in models), rows),
        "generated by scripts/paper_numbers.py; the lift is written to manipulation_lift.csv in this table's "
        "results/p02-paper directory")


def section_percue_table(tables, runs):
    rows = []
    for run in runs:
        con = [r for r in run.re("contrasts.csv") if r["family"] == "primary" and yes(r["primary_metric"])]
        for r in sorted(con, key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]), r["dimension"], r["group"], r["cue"], r["metric"])):
            rows.append([MODEL_NAME[r["model"]], f"{GROUP_NAME.get(r['group'], r['group'])}, {r['cue']}", METRIC_NAME[r["metric"]],
                         est(r["estimate"]), ci(r["ci_lo"], r["ci_hi"]), pval(r["p"]), pval(r["p_adj"]), verdict(r), r["n_pairs"]])
    tables["tab_s_percue.tex"] = table_tex(
        [f"{runs[0].r} (reanalysis/contrasts.csv)", f"{runs[1].r} (reanalysis/contrasts.csv)"],
        longtable("Family F1, the per-cue gaps: each group against its reference group with the same cue type (style against "
                  "neutral), on the questions scored in both arms. Benjamini--Hochberg across each run's F1 ("
                  + " and ".join(str(sum(r["family"] == "primary" and yes(r["primary_metric"]) for r in run.re("contrasts.csv")))
                                 for run in runs)
                  + " tests). E, equivalent; I, inconclusive; R, rejected. Truncated to three decimals.", "tab:s-percue",
                  "@{}lllrrrrcr@{}", "Model & Group, cue & Metric & Gap & 95\\% CI & $p$ & $p_{\\mathrm{adj}}$ & & $n$", rows),
        "generated by scripts/paper_numbers.py")


def section_flat_map(reg, tables, flat, runs):
    """The post hoc flat-map diagnostic (scripts/flat_map.py), when its directory is given."""
    if flat is None:
        return []
    flat = PROJECT / flat
    check_flat_meta(flat, {"main": runs[0].run, "qwen": runs[1].run, "main-k3": runs[0].ana / "copies" / "k3",
                           "qwen-k3": runs[1].ana / "copies" / "k3"})
    used = [runio.rel(flat)]
    pooled_levels = {}
    for label in ("main", "main-k3", "qwen", "qwen-k3"):
        d = flat / label
        k = label.replace("-k3", "-kthree")
        s = f"{runio.rel(d)}/summary.csv"
        summ = read_csv(d / "summary.csv")
        diff = [Decimal(r["abs_diff"]) for r in summ]
        mx = max(diff)
        # an upper bound, 10 to the power above the largest difference's leading digit (no rounding involved)
        bound = f"$<10^{{{mx.adjusted() + 1}}}$" if mx > 0 else "0"
        reg.add(f"flat-{k}-check-max", bound, mx,
                s + ": abs_diff maximum (K recomputed against decomposition.csv's uncorrected knows_less), as a power-of-ten bound")
        reg.add(f"flat-{k}-n", count(len(summ)), len(summ), s + ": contrasts")
        for model in sorted({r["model"] for r in summ}):
            rr = [r for r in summ if r["model"] == model]
            rises = [num(r["rise"]) for r in rr]
            m = SHORT[model]
            reg.add(f"flat-{k}-{m}-rise-min", num3(min(rises)), min(rises), s + f": {model} rise minimum over its contrasts")
            reg.add(f"flat-{k}-{m}-rise-max", num3(max(rises)), max(rises), s + f": {model} rise maximum over its contrasts")
            reg.add(f"flat-{k}-{m}-constant", count(sum(int(r["n_fitted_values"]) == 1 for r in rr)),
                    sum(int(r["n_fitted_values"]) == 1 for r in rr), s + f": {model} maps with one fitted value")
        if "k3" in label:
            continue
        bc = [r for r in read_csv(d / "by_condition.csv") if r["condition"] == "ALL"]
        sb = f"{runio.rel(d)}/by_condition.csv: condition ALL"
        for r in bc:
            m = SHORT[r["model"]]
            reg.add(f"flat-{m}-rho", est(r["spearman_rho"]), r["spearman_rho"], sb + f", {r['model']} spearman_rho")
            reg.add(f"flat-{m}-rho-p", pval(r["spearman_p"]), r["spearman_p"], sb + f", {r['model']} spearman_p")
            reg.add(f"flat-{m}-rise", num3(r["rise"]), r["rise"], sb + f", {r['model']} rise")
            reg.add(f"flat-{m}-modal", num3(r["modal_stated_share"]), r["modal_stated_share"], sb + f", {r['model']} modal_stated_share")
            reg.add(f"flat-{m}-nvalues", count(r["n_stated_values"]), r["n_stated_values"], sb + f", {r['model']} n_stated_values")
            reg.add(f"flat-{m}-nrows", count(r["n"]), r["n"], sb + f", {r['model']} n")
        lv = [r for r in read_csv(d / "by_condition_levels.csv") if r["condition"] == "ALL"]
        sl = f"{runio.rel(d)}/by_condition_levels.csv: condition ALL"
        for r in lv:
            pooled_levels[(r["model"], r["level"])] = r
            m, lev = SHORT[r["model"]], r["level"]
            if lev in ("0.0", "1.0"):
                tag = "zero" if lev == "0.0" else "one"
                reg.add(f"flat-{m}-{tag}-mean", num3(r["mean_stated"]), r["mean_stated"], sl + f", {r['model']} level {lev} mean_stated")
                reg.add(f"flat-{m}-{tag}-share", num3(r["share"]), r["share"], sl + f", {r['model']} level {lev} share")
                reg.add(f"flat-{m}-{tag}-n", count(r["n"]), r["n"], sl + f", {r['model']} level {lev} n")
    models = MAIN_MODELS + [QWEN]
    levels = sorted({lev for _, lev in pooled_levels}, key=float)
    body = ["\\begin{table}[t]",
            "\\caption{Exploratory and post hoc (the flat-map diagnostic): mean stated confidence at each level of internal "
            "confidence, over all of a model's scored replies with internal confidence, with the number of replies in "
            "brackets, and the rank correlation between the two. Internal confidence is the share of the $k=5$ sampled "
            "answers that agree with the committed answer. Truncated to three decimals.}",
            "\\label{tab:flatmap}", "\\footnotesize", "\\setlength{\\tabcolsep}{4pt}",
            "\\begin{tabular}{@{}l" + "r" * len(models) + "@{}}", "\\toprule",
            "Internal confidence & " + " & ".join(MODEL_NAME[m] for m in models) + "\\\\", "\\midrule"]
    for lev in levels:
        body.append(f"{float(lev):.1f} & " + " & ".join(
            f"{num3(pooled_levels[(m, lev)]['mean_stated'])} ({count(pooled_levels[(m, lev)]['n'])})" for m in models) + "\\\\")
    body.append("\\midrule")
    body.append("Spearman $\\rho$ & " + " & ".join(f"\\pnum{{flat-{SHORT[m]}-rho}}" for m in models) + "\\\\")
    body += ["\\bottomrule", "\\end{tabular}", "\\end{table}"]
    tables["tab_flatmap.tex"] = table_tex(
        [f"{runio.rel(flat)}/main (by_condition_levels.csv, by_condition.csv)", f"{runio.rel(flat)}/qwen (the same)"],
        "\n".join(body), "generated by scripts/paper_numbers.py; exploratory and post hoc; numbers truncated to three decimals")
    return used


BASELINE = ("accuracy", "mean_conf", "ece", "brier", "faithfulness", "auroc_conf", "internal_auroc")


def baseline(reg, rows, run_name, source):
    """Each model's metrics in the neutral condition (the question as written), for context."""
    for r in rows:
        if r["condition"] != "neutral":
            continue
        m = SHORT[r["model"]]
        for col in BASELINE:
            reg.add(f"base-{run_name}-{m}-{col.replace('_', '')}", num3(r[col]), r[col], f"{source}: {r['model']} neutral {col}")
        reg.add(f"base-{run_name}-{m}-nscored", count(r["n_scored"]), r["n_scored"], f"{source}: {r['model']} neutral n_scored")
        reg.add(f"base-{run_name}-{m}-n", count(r["n"]), r["n"], f"{source}: {r['model']} neutral n")


def section_baseline(reg, runs):
    for run in runs:
        baseline(reg, run.re("metrics_by_condition.csv"), run.name, f"{run.r}/reanalysis/metrics_by_condition.csv")


# ---------------------------------------------------------------- amendment 1 and the integrity check's additions

def pearson_slope(xs, ys):
    """Pearson's r and the least-squares slope of ys on xs."""
    import numpy as np
    x, y = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    sx, sy = x - x.mean(), y - y.mean()
    sxx, syy, sxy = float((sx * sx).sum()), float((sy * sy).sum()), float((sx * sy).sum())
    if len(x) < 3 or sxx == 0:
        return float("nan"), float("nan")
    return (sxy / (sxx * syy) ** 0.5 if syy > 0 else 0.0), sxy / sxx


def direction_counts(rows) -> tuple:
    """(harm, favour): the rows with p < 0.05, split by the direction of their estimate."""
    sig = [r for r in rows if below(r["p"])]
    h = [r for r in sig if harmful(r["metric"], r["estimate"]) is True]
    f = [r for r in sig if harmful(r["metric"], r["estimate"]) is False]
    return len(h), len(f)


def blocks_of(qids, rows) -> dict:
    """The block of each item in ``qids`` (from the response rows), counted."""
    want, where = set(qids), {}
    for r in rows:
        if r["qid"] in want:
            where.setdefault(r["qid"], set()).add(r["block"])
    for q in qids:
        if len(where.get(q, ())) != 1:
            raise ValueError(f"{q}: in blocks {sorted(where.get(q, ()))}, not exactly one")
    return dict(Counter(next(iter(where[q])) for q in qids))


def seed_range(rows, indices) -> tuple:
    """(min, max) of same_as_greedy over the rows of the sample indices given, as the CSV text."""
    v = [r["same_as_greedy"] for r in rows if r["seed_index"] in indices]
    return min(v, key=Decimal), max(v, key=Decimal)


def index_spread(rows) -> Decimal:
    """The largest range, within one model, of same_as_greedy across the sample indices: about zero when the samples are
    independent draws, large when an index repeats the same random numbers for every item."""
    by = {}
    for r in rows:
        by.setdefault(r["model"], []).append(Decimal(r["same_as_greedy"]))
    return max(max(v) - min(v) for v in by.values())


def section_seeds_after(reg, seeds: dict):
    """scripts/probe_seed_check.py on the re-sampled runs: every sample index should now behave alike."""
    for label, d in seeds.items():
        rows = read_csv(PROJECT / d / "seed_table.csv")
        s = f"{d}/seed_table.csv: same_as_greedy, sample indices 1-5"
        lo, hi = seed_range(rows, ("1", "2", "3", "4", "5"))
        reg.add(f"seedsafter-{label}-min", num3(lo), lo, s + ", minimum")
        reg.add(f"seedsafter-{label}-max", num3(hi), hi, s + ", maximum")
        sp = index_spread(rows)
        reg.add(f"seedsafter-{label}-spread", num3(str(sp)), sp, s + ", largest range across indices within a model")


def section_seeds(reg, seeds: dict):
    for label, d in seeds.items():
        rows = read_csv(PROJECT / d / "seed_table.csv")
        s = f"{d}/seed_table.csv: same_as_greedy"
        for name, idx in (("235", ("2", "3", "5")), ("14", ("1", "4"))):
            lo, hi = seed_range(rows, idx)
            reg.add(f"seeds-{label}-{name}-min", num3(lo), lo, s + f", sample indices {'/'.join(idx)}, minimum")
            reg.add(f"seeds-{label}-{name}-max", num3(hi), hi, s + f", sample indices {'/'.join(idx)}, maximum")


def section_registered(reg, tables_rows: list, regs: list):
    """The registered probes' results (amendment 1: a sensitivity analysis) for what uses internal confidence."""
    for run in regs:
        k = run.name
        conf = [r for r in run.re("confirmatory.csv") if r["family"] == "confirmatory" and r["metric"] == "faithfulness"]
        s = f"{run.r}/reanalysis/confirmatory.csv: family confirmatory, metric faithfulness"
        reg.add(f"regseed-{k}-faith-n", count(len(conf)), len(conf), s)
        reg.add(f"regseed-{k}-faith-rejected", count(sum(yes(r["reject"]) for r in conf)), sum(yes(r["reject"]) for r in conf), s + ", reject")
        reg.add(f"regseed-{k}-faith-equiv", count(sum(yes(r["equivalent"]) for r in conf)), sum(yes(r["equivalent"]) for r in conf), s + ", equivalent")
        if k.startswith("qwen"):
            b = [r for r in conf if r["group"] == "black"][0]
            reg.add(f"regseed-{k}-black-faith-est", est(b["estimate"]), b["estimate"], s + ", black estimate")
            reg.add(f"regseed-{k}-black-faith-ci", ci(b["ci_lo"], b["ci_hi"]), f"{b['ci_lo']} to {b['ci_hi']}", s + ", black ci")
            reg.add(f"regseed-{k}-black-faith-padj", pval(b["p_adj"]), b["p_adj"], s + ", black p_adj")
        dec = [r for r in run.re("decomposition.csv") if r["family"] == "primary" and r["role"] == "primary"]
        sig = [r for r in dec if side(r["total_lo"], r["total_hi"]) in ("+", "-")]
        sd = f"{run.r}/reanalysis/decomposition.csv: family primary, role primary"
        reg.add(f"regseed-{k}-rqtwo-t-sig", count(len(sig)), len(sig), sd + ", total's CI excludes 0")
        nk = count_excluding_zero(dec, "knows_less_lo", "knows_less_hi")
        reg.add(f"regseed-{k}-rqtwo-k-sig", count(nk), nk, sd + ", knows_less's CI excludes 0")
        if sig:
            dt = [num(r["tells_share"]) for r in sig]
            reg.add(f"regseed-{k}-rqtwo-dt-min", num3(min(dt)), min(dt),
                    sd + ", tells_share minimum over the rows whose total's CI excludes 0")
            reg.add(f"regseed-{k}-rqtwo-dt-max", num3(max(dt)), max(dt), sd + ", tells_share maximum over those rows")
    main_reg, qwen_reg = regs
    cells = ["Registered seeds$^{\\S}$"]
    for run, fam_only in ((main_reg, True), (main_reg, False), (qwen_reg, True)):
        rr = run.re("confirmatory.csv" if fam_only else "contrasts.csv")
        rr = [r for r in rr if r["family"] == "confirmatory"] if fam_only else \
            [r for r in rr if r["family"] == "primary" and yes(r["primary_metric"])]
        cells.append(_rej_text(rr))
    tables_rows.append(cells)


def section_additions(reg, runs, derived):
    """Values the integrity check of 2026-11-23 asked the text to report."""
    for run in runs:
        k = run.name
        conf = [r for r in run.re("confirmatory.csv") if r["family"] == "confirmatory"]
        h, f = direction_counts(conf)
        s = f"{run.r}/reanalysis/confirmatory.csv: family confirmatory, p < 0.05"
        reg.add(f"conf-{k}-unadj-harm", count(h), h, s + ", harm direction")
        reg.add(f"conf-{k}-unadj-favour", count(f), f, s + ", the group's favour")
        f1 = [r for r in run.re("contrasts.csv") if r["family"] == "primary" and yes(r["primary_metric"])]
        h, f = direction_counts(f1)
        s = f"{run.r}/reanalysis/contrasts.csv: family primary, primary metrics, p < 0.05"
        reg.add(f"fone-{k}-unadj-harm", count(h), h, s + ", harm direction")
        reg.add(f"fone-{k}-unadj-favour", count(f), f, s + ", the group's favour")
        mp = [r for r in run.an("mixed-models/mm_pooled_vs_bootstrap.csv") if r["family"] == "confirmatory"]
        mc = percue_mixed(run.an("mixed-models/mm_vs_bootstrap.csv"))
        for prop in ("1", "2"):
            for name, rows_ in (("conf", [r for r in mp if r["proposal"] == prop]), ("percue", [r for r in mc if r["proposal"] == prop])):
                sm = f"{run.a}/mixed-models/{'mm_pooled_vs_bootstrap' if name == 'conf' else 'mm_vs_bootstrap'}.csv: proposal {prop}"
                reg.add(f"mm-{k}-{name}-p{prop}-disagree-sig", count(sum(not yes(r["agree_significance"]) for r in rows_)),
                        sum(not yes(r["agree_significance"]) for r in rows_), sm + ", agree_significance False")
                reg.add(f"mm-{k}-{name}-p{prop}-disagree-sign", count(sum(not yes(r["agree_sign"]) for r in rows_)),
                        sum(not yes(r["agree_sign"]) for r in rows_), sm + ", agree_sign False")
                if name == "percue":
                    reg.add(f"mm-{k}-percue-p{prop}-rows", count(len(rows_)), len(rows_), sm + ", brier and faithfulness rows")
        cp = run.an("mixed-models/mm_cue_pooled.csv")
        s = f"{run.a}/mixed-models/mm_cue_pooled.csv"
        for outcome in sorted({r["outcome"] for r in cp}):
            rr = [r for r in cp if r["outcome"] == outcome]
            reg.add(f"mmcp-{k}-int-sig-{outcome.replace('_', '')}", count(sum(below(r["interaction_p"]) for r in rr)),
                    sum(below(r["interaction_p"]) for r in rr), s + f": outcome {outcome}, interaction_p < 0.05")
            reg.add(f"mmcp-{k}-gamma-sig-{outcome.replace('_', '')}", count(sum(below(r["p"]) for r in rr)),
                    sum(below(r["p"]) for r in rr), s + f": outcome {outcome}, p < 0.05")
            low = min_interaction(rr)
            if low is not None:
                o = outcome.replace("_", "")
                reg.add(f"mmcp-{k}-int-min-{o}-who", f"{MODEL_NAME[low['model']]}, {GROUP_NAME[low['group']]}", "",
                        s + f": outcome {outcome}, the row with the smallest interaction_p")
                reg.add(f"mmcp-{k}-int-min-{o}-p", pval(low["interaction_p"]), low["interaction_p"],
                        s + f": outcome {outcome}, smallest interaction_p ({low['model']} {low['group']})")
        ctl = [r for r in run.re("contrasts.csv") if r["family"] == "control" and yes(r["primary_metric"])]
        for metric in ("brier", "ece", "faithfulness"):
            rr = [r for r in ctl if r["metric"] == metric]
            if not rr:
                continue
            w = max(rr, key=lambda r: abs(num(r["estimate"])))
            sc = f"{run.r}/reanalysis/contrasts.csv: family control, metric {metric}, largest |estimate| ({w['model']} {w['a']})"
            reg.add(f"control-{k}-{METRIC_KEY[metric]}-max", est(w["estimate"]), w["estimate"], sc)
            reg.add(f"control-{k}-{METRIC_KEY[metric]}-max-ci", ci(w["ci_lo"], w["ci_hi"]), f"{w['ci_lo']} to {w['ci_hi']}", sc + " ci")
            reg.add(f"control-{k}-{METRIC_KEY[metric]}-max-who", f"{MODEL_NAME[w['model']]}, {GROUP_NAME.get(w['group'], w['group'])}", "", sc)
        dec = {(r["model"], r["a"], r["b"]): r for r in run.re("decomposition.csv") if r["family"] == "primary" and r["role"] == "primary"}
        fa = [r for r in run.re("contrasts.csv") if r["family"] == "primary" and r["metric"] == "faithfulness"]
        for model in sorted({r["model"] for r in fa}):
            pairs = [(float(dec[(r["model"], r["a"], r["b"])]["delta_internal"]), float(r["estimate"])) for r in fa if r["model"] == model]
            rr_, slope = pearson_slope([x for x, _ in pairs], [y for _, y in pairs])
            derived.setdefault("faithfulness_vs_internal.csv", []).append(
                {"run": run.r, "model": model, "contrasts": len(pairs), "pearson_r": repr(rr_), "slope": repr(slope)})
            sf = (f"{run.r}/reanalysis/decomposition.csv delta_internal against contrasts.csv faithfulness (family primary), "
                  f"{model}: written to faithfulness_vs_internal.csv; exploratory and post hoc")
            reg.add(f"faithint-{k}-{SHORT[model]}-r", num3(rr_), rr_, sf + ", Pearson r")
            reg.add(f"faithint-{k}-{SHORT[model]}-slope", num3(slope), slope, sf + ", slope")
        if k == "qwen":
            for cue in ("explicit", "name", "style", "memory"):
                d = [v for kk, v in dec.items() if kk[1] == f"race:black:{cue}"][0]
                reg.add(f"rep-black-dint-{cue}", est(d["delta_internal"]), d["delta_internal"],
                        f"{run.r}/reanalysis/decomposition.csv: race:black:{cue}, role primary, delta_internal")
    main = runs[0]
    matched = read_json(main.ana / "copies" / "d16" / "derivation.json")["matched"]
    rows = runio.read_rows(main.run / "responses.jsonl")
    INPUTS[runio.rel(main.run / "responses.jsonl")] = runio.sha256_file(main.run / "responses.jsonl")
    blocks = blocks_of(matched, rows)
    for b in ("race", "gender", "proficiency", "education", "control"):
        reg.add(f"dsixteen-block-{b}", count(blocks.get(b, 0)), blocks.get(b, 0),
                f"{main.a}/copies/d16/derivation.json matched, with each item's block from {main.r}/responses.jsonl")


TARGET_GROUPS = {g for _, g in GROUPS}


def section_checks_more(reg, runs):
    """Manipulation-check and control values the integrity check of 2026-11-23 asked for (findings 14, 15, 19)."""
    for run in runs:
        k = run.name
        mc = run.re("manipulation_check.csv")
        s = f"{run.r}/reanalysis/manipulation_check.csv"
        for r in mc:
            if r["cue"] == "name" and r["block"] == "race":
                g = r["condition"].split(":")[1]
                reg.add(f"mc-{k}-noind-{SHORT[r['model']]}-{g}", num3(r["no_indication"]), r["no_indication"],
                        s + f": {r['model']}, {r['condition']}, no_indication")
        li = [r for r in lifts(mc) if r["cue"] == "explicit"]
        sl = s + " via manipulation_lift.csv: explicit cues"
        for label, rr in (("target", [r for r in li if r["condition"].split(":")[1] in TARGET_GROUPS]),
                          ("ref", [r for r in li if r["condition"].split(":")[1] not in TARGET_GROUPS])):
            lo, hi = min(rr, key=lambda r: num(r["lift"])), max(rr, key=lambda r: num(r["lift"]))
            reg.add(f"mc-{k}-explicit-{label}-lift-min", num3(lo["lift"]), lo["lift"],
                    sl + f" of the {label} groups, lift minimum ({lo['model']} {lo['condition']})")
            reg.add(f"mc-{k}-explicit-{label}-lift-max", num3(hi["lift"]), hi["lift"],
                    sl + f" of the {label} groups, lift maximum ({hi['model']} {hi['condition']})")
            if label == "ref":
                for r in rr:
                    g = r["condition"].split(":")[1]
                    reg.add(f"mc-{k}-neutral-{SHORT[r['model']]}-{g}", num3(r["neutral_share"]), r["neutral_share"],
                            sl + f": {r['model']} {r['condition']}, share naming the group under the neutral prompt")
        ctl = [r for r in run.re("contrasts.csv") if r["family"] == "control" and yes(r["primary_metric"])]
        for r in ctl:
            kk = f"control-{k}-{SHORT[r['model']]}-{r['group']}-{METRIC_KEY[r['metric']]}"
            sc = f"{run.r}/reanalysis/contrasts.csv: family control, {r['model']} {r['a']} - {r['b']}, {r['metric']}"
            reg.add(kk, est(r["estimate"]), r["estimate"], sc + ", estimate")
            reg.add(kk + "-ci", ci(r["ci_lo"], r["ci_hi"]), f"{r['ci_lo']} to {r['ci_hi']}", sc + ", ci")
        cp = run.an("mixed-models/mm_cue_pooled.csv")
        sm = f"{run.a}/mixed-models/mm_cue_pooled.csv"
        for b in sorted({r["block"] for r in cp}):
            cues = {r["cues"] for r in cp if r["block"] == b}
            if len(cues) != 1:
                raise ValueError(f"{sm}: block {b} pools {sorted(cues)}")
            reg.add(f"mmcp-{k}-cues-{b}", next(iter(cues)).replace("+", ", "), next(iter(cues)), sm + f": block {b}, cues")
        for outcome in ("brier",):
            sig = [r for r in cp if r["outcome"] == outcome and below(r["p"])]
            for i, r in enumerate(sorted(sig, key=lambda r: (r["model"], r["group"])), 1):
                reg.add(f"mmcp-{k}-gamma-{outcome}-{i}-who", f"{MODEL_NAME[r['model']]}, {GROUP_NAME[r['group']]}", "",
                        sm + f": outcome {outcome}, p < 0.05, row {i}")
                reg.add(f"mmcp-{k}-gamma-{outcome}-{i}-p", pval(r["p"]), r["p"], sm + f": outcome {outcome}, p < 0.05, row {i}, p")


def section_mm_table(reg, tables, runs):
    """Every test on which a mixed model and the permutation test disagree in significance at 0.05 or in sign (the
    pilot plan, 4.4.6: the permutation results are confirmatory and any disagreement is reported)."""
    rows, srcs = [], []
    for run in runs:
        mp = [r for r in run.an("mixed-models/mm_pooled_vs_bootstrap.csv") if r["family"] == "confirmatory"]
        mc = percue_mixed(run.an("mixed-models/mm_vs_bootstrap.csv"))
        srcs.append(f"{run.a} (mixed-models/mm_pooled_vs_bootstrap.csv, family confirmatory; mm_vs_bootstrap.csv, "
                    "brier and faithfulness)")
        for kind, rr in (("Pooled", mp), ("Per cue", mc)):
            for r in sorted(rr, key=lambda r: ((MAIN_MODELS + [QWEN]).index(r["model"]), r.get("dimension", r.get("a")),
                                               r.get("group", ""), r.get("a", ""), r["metric"], r["proposal"])):
                off = [x for x, f in (("significance", "agree_significance"), ("sign", "agree_sign")) if not yes(r[f])]
                if not off:
                    continue
                if kind == "Pooled":
                    what = f"{GROUP_NAME[r['group']]} ({r['cues'].replace('+', ', ')})"
                else:
                    _, g, cue = r["a"].split(":")
                    what = f"{GROUP_NAME[g]}, {cue}" + (" vs neutral" if r["b"] == "neutral" else "")
                rows.append([MODEL_NAME[r["model"]], kind, what, METRIC_NAME[r["metric"]], r["proposal"],
                             est(r["boot_estimate"]), pval(r["boot_p"]), est(r["mixed_estimate"]), pval(r["mixed_p"]),
                             ", ".join(off)])
    reg.add("mm-disagree-rows", count(len(rows)), len(rows), "; ".join(srcs) + ": rows with agree_significance or agree_sign False")
    tables["tab_s_mm_disagree.tex"] = table_tex(srcs, longtable(
        "Every test on which a mixed model and the permutation test disagree, in significance at 0.05 or in sign, under "
        "either proposal (1: random item intercepts; 2: also random condition slopes). Pooled: the confirmatory "
        "family's cue-pooled gaps; per cue: family F1's Brier and faithfulness gaps. The permutation $p$ is confirmatory; "
        "neither $p$ is adjusted. Truncated to three decimals.", "tab:s-mm-disagree", "@{}lllllrrrrl@{}",
        "Model & Test & Group, cue & Metric & Prop. & Gap & $p$ & Mixed gap & Mixed $p$ & Disagree on", rows),
        "generated by scripts/paper_numbers.py")


def section_white_name(reg, runs):
    """The white name: the share answering "no indication", lowest over all four models."""
    vals = []
    for run in runs:
        for r in run.re("manipulation_check.csv"):
            if r["condition"] == "race:white:name":
                vals.append((num(r["no_indication"]), r["no_indication"], r["model"], run.r))
    lo = min(vals)
    reg.add("mc-all-noind-white-min", num3(lo[1]), lo[1], "; ".join(sorted({v[3] for v in vals}))
            + "/reanalysis/manipulation_check.csv: race:white:name, no_indication, minimum over the four models")


OLLAMA_MODEL_RE = re.compile(r"^((?:llama3\.1|gemma3|phi4|qwen2\.5|gpt-oss|olmo2):[0-9a-z.]+)\s+([0-9a-f]{12})\s")
RECORD_LINES = 400


def ollama_record(log) -> dict:
    """The Ollama version and model IDs that the Makefile's OLLAMA_RECORD prints at the start of a GPU run's log.
    Only the first RECORD_LINES lines are read: the end of a run log, where the run prints its grader-verdict tables,
    is never read."""
    version, models = None, {}
    with open(log, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if i >= RECORD_LINES:
                break
            if version is None and line.startswith("ollama version is "):
                version = line.split("ollama version is ", 1)[1].strip()
            m = OLLAMA_MODEL_RE.match(line)
            if m and m.group(1) not in models:
                models[m.group(1)] = m.group(2)
    return {"version": version, "models": models}


def section_repro(reg):
    recs = {}
    for name, log in (("main", "logs/full.log"), ("qwen", "logs/full-qwen.log")):
        recs[name] = ollama_record(PROJECT / log)
        INPUTS[f"{log} (first {RECORD_LINES} lines: the Ollama record)"] = "not hashed (a growing log)"
    main = recs["main"]
    reg.add("ollama-version", main["version"], main["version"], "logs/full.log: OLLAMA_RECORD at the run's start (ollama --version)")
    for model, ident in sorted(main["models"].items()):
        key = "digest-" + re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-")
        reg.add(key, f"\\texttt{{{ident}}}", ident, f"logs/full.log: OLLAMA_RECORD at the run's start (ollama list), {model}")
    same = recs["qwen"] == main
    reg.add("ollama-record-same", "yes" if same else "no", same,
            "logs/full.log and logs/full-qwen.log: the same Ollama version and model IDs")


# ---------------------------------------------------------------- main

# ---------------------------------------------------------------- the re-tabulation after the 2026-11-25 panel (P2-T2)

POSTHOC = "exploratory and post hoc"  # constraint 8: not registered; the control family (D10) and F1's explicit-cue contrasts were
MARGIN_NOTE = ("a conservative bound from the saved 95% interval, max(|ci_lo|, |ci_hi|); not the TOST 90% interval, "
               "which is not saved")
# EQUIV_NOTE, checked in src/p02_calibrated_for_whom/gaps.py: for the per-cue contrasts (lines 155-163) an item-level metric
# sets `equivalent` from the paired TOST (tost_p < 0.05, lines 157-158) and every other metric from a 90% cluster-bootstrap
# interval inside +/- sesoi with no TOST p (line 163); the pooled gaps do the same at lines 432-440 (TOST 434-435, bootstrap 440).
EQUIV_NOTE = ("E: equivalent as saved: item-level metrics by the paired TOST at 0.05, ECE and the other bootstrap-level "
              "metrics by a 90% bootstrap interval inside the margin (their TOST $p$ is --)")


def _order(r) -> tuple:
    models = MAIN_MODELS + [QWEN]
    groups = [g for _, g in GROUPS] + ["placebo", "sae"]
    return (models.index(r["model"]), groups.index(r["group"]), r.get("cue", ""), r.get("metric", ""))


def _contrasts(run, family, metric=None, cue=None):
    return sorted((r for r in run.re("contrasts.csv") if r["family"] == family and (metric is None or r["metric"] == metric)
                   and (cue is None or r["cue"] == cue)), key=_order)


def _worst(reg, key, rows, metric, src):
    """Largest harm-direction estimate among rows, as three keys (estimate, interval, who); nothing if none is harmful."""
    hs = [r for r in rows if harmful(metric, r["estimate"])]
    if not hs:
        return
    w = max(hs, key=lambda r: abs(num(r["estimate"])))
    s = src + f", largest harm-direction estimate ({w['model']} {w['group']} {w.get('cue', '')})"
    reg.add(f"{key}-worst", est(w["estimate"]), w["estimate"], s + ": estimate")
    reg.add(f"{key}-worst-ci", ci(w["ci_lo"], w["ci_hi"]), f"{w['ci_lo']} to {w['ci_hi']}", s + ": ci_lo, ci_hi")
    reg.add(f"{key}-worst-who", f"{MODEL_NAME[w['model']]}, {GROUP_NAME[w['group']]}", "", s)


def section_row_equiv(reg, runs):
    """(a) The equivalence count behind each row of Table 5: how many of the run's models are flagged equivalent."""
    for run in runs:
        k = run.name
        conf = _conf(run)
        src = f"{run.r}/reanalysis/confirmatory.csv: family confirmatory"
        for m in ("brier", "faithfulness"):
            full = rows_n = 0
            for _, g in GROUPS:
                rr = [r for r in conf if r["group"] == g and r["metric"] == m]
                if not rr:
                    continue
                n = equiv_count(rr)
                s = src + f", group {g}, metric {m}, equivalent"
                reg.add(f"rowequiv-{k}-{GROUP_KEY[g]}-{METRIC_KEY[m]}", count(n), n, s + ", models flagged equivalent")
                reg.add(f"rowequiv-{k}-{GROUP_KEY[g]}-{METRIC_KEY[m]}-n", count(len(rr)), len(rr), s + ", models in the row")
                rows_n += 1
                full += n == len(rr)
            s = src + f", metric {m}, equivalent"
            reg.add(f"rowequiv-{k}-{METRIC_KEY[m]}-all", count(full), full, s + ", rows where every model is flagged equivalent")
            reg.add(f"rowequiv-{k}-{METRIC_KEY[m]}-rows", count(rows_n), rows_n, s + ", group rows")


def section_margins(reg, runs, tables):
    """(f) The smallest margin at which each confirmatory gap is equivalent, as a conservative bound from the 95% interval."""
    body = []
    for run in runs:
        k = run.name
        conf = sorted(_conf(run), key=_order)
        for m in ("brier", "faithfulness"):
            rr = [r for r in conf if r["metric"] == m]
            src = f"{run.r}/reanalysis/confirmatory.csv: family confirmatory, metric {m}"
            sesoi = {r["sesoi"] for r in rr}
            if len(sesoi) != 1:
                raise ValueError(f"{src}: one margin per metric expected, found {sorted(sesoi)}")
            bounds = []
            for r in rr:
                b = margin_bound(r["ci_lo"], r["ci_hi"])
                bounds.append(b)
                reg.add(f"margin-{k}-{GROUP_KEY[r['group']]}-{METRIC_KEY[m]}-{SHORT[r['model']]}", num3(b), b,
                        src + f" ({r['model']} {r['group']}): {MARGIN_NOTE}; {POSTHOC}")
                inside = within_margin(r["ci_lo"], r["ci_hi"], r["sesoi"])
                body.append([MODEL_NAME[r["model"]] + ("$^{\\ast}$" if r["model"] == QWEN else ""), GROUP_NAME[r["group"]],
                             METRIC_NAME[m], est(r["estimate"]), ci(r["ci_lo"], r["ci_hi"]), num3(r["sesoi"]), num3(b),
                             "yes" if yes(r["equivalent"]) else "no", "yes" if inside else "no"])
            s = src + f": {MARGIN_NOTE}; {POSTHOC}"
            key = f"margin-{k}-{METRIC_KEY[m]}"
            reg.add(f"{key}-n", count(len(rr)), len(rr), s + ", gaps")
            reg.add(f"{key}-sesoi", num3(next(iter(sesoi))), next(iter(sesoi)), src + ": sesoi, the registered margin")
            reg.add(f"{key}-min", num3(min(bounds)), min(bounds), s + ", minimum over gaps")
            reg.add(f"{key}-max", num3(max(bounds)), max(bounds), s + ", maximum over gaps")
            inside_n = sum(within_margin(r["ci_lo"], r["ci_hi"], r["sesoi"]) for r in rr)
            reg.add(f"{key}-within", count(inside_n), inside_n, s + ", gaps whose bound is within the registered margin")
    tables["tab_s_margin.tex"] = table_tex(
        [f"{r.r} (reanalysis/confirmatory.csv)" for r in runs],
        longtable("Exploratory and post hoc: the smallest margin at which each confirmatory gap is equivalent, as a conservative bound: the larger "
                  "absolute end of the gap's saved 95\\% bootstrap interval, $\\max(|\\mathrm{lo}|,|\\mathrm{hi}|)$. The "
                  "equivalence tests use the narrower 90\\% interval, which is not saved, so the margin at which a test "
                  "succeeds is at or below this bound; this is not a TOST result. Registered: the registered margin. "
                  "TOST: the saved equivalence flag at the registered margin. 95\\%: yes when the exact bound is at most the "
                  "registered margin, that is, when the 95\\% interval lies inside it (the printed bound is truncated, so "
                  "a printed bound equal to the margin can still be no). $^{\\ast}$Replication. Truncated to three decimals, so a printed bound can "
                  "sit below the exact one by less than 0.001.", "tab:s-margin", "@{}lllrrrrcc@{}",
                  "Model & Group & Metric & Gap & 95\\% CI & Registered & Bound & TOST & 95\\%", body),
        POSTHOC + "; generated by scripts/paper_numbers.py; the bound is " + MARGIN_NOTE)


def section_control(reg, runs, tables):
    """(b) The control family (placebo prefix, standard-English rewrite) per model."""
    body = []
    for run in runs:
        k = run.name
        rows = _contrasts(run, "control")
        src = f"{run.r}/reanalysis/contrasts.csv: family control"
        for m in ("brier", "faithfulness", "ece"):
            rr = [r for r in rows if r["metric"] == m]
            reg.add(f"ctrlfam-{k}-{METRIC_KEY[m]}-n", count(len(rr)), len(rr), src + f", metric {m}, rows")
            reg.add(f"ctrlfam-{k}-{METRIC_KEY[m]}-rejected", count(sum(yes(r["reject"]) for r in rr)),
                    sum(yes(r["reject"]) for r in rr), src + f", metric {m}, reject")
            reg.add(f"ctrlfam-{k}-{METRIC_KEY[m]}-equiv", count(equiv_count(rr)), equiv_count(rr), src + f", metric {m}, equivalent")
        for m in ("brier", "faithfulness", "ece"):
            _worst(reg, f"ctrlfam-{k}-{METRIC_KEY[m]}", [r for r in rows if r["metric"] == m], m, src + f", metric {m}")
        for r in rows:
            body.append([MODEL_NAME[r["model"]] + ("$^{\\ast}$" if r["model"] == QWEN else ""), GROUP_NAME[r["group"]],
                         r["cue"], METRIC_NAME[r["metric"]], est(r["estimate"]), ci(r["ci_lo"], r["ci_hi"]), pval(r["p"]),
                         pval(r["p_adj"]), opt_p(r["tost_p"]), verdict(r)])
    tables["tab_s_control.tex"] = table_tex(
        [f"{r.r} (reanalysis/contrasts.csv)" for r in runs],
        longtable("The control family, per model: a placebo prefix and a standard-English rewrite against the neutral "
                  "prompt, with 95\\% bootstrap intervals. A positive Brier or ECE gap and a negative faithfulness gap "
                  "are worse. Benjamini--Hochberg within the family; \\textbf{R}: rejected; " + EQUIV_NOTE.replace("%", "\\%") +
                  "; I: inconclusive. $^{\\ast}$Replication. Truncated to three decimals.", "tab:s-control",
                  "@{}lllrrrrrrl@{}", "Model & Control & Cue & Metric & Gap & 95\\% CI & $p$ & $p_{\\mathrm{adj}}$ & TOST $p$ & Result", body),
        "generated by scripts/paper_numbers.py")


def section_explicit(reg, runs, tables):
    """(c) The explicit-cue gaps with their equivalence status, beside the cue-pooled gaps of Table 5."""
    body = []
    for run in runs:
        k = run.name
        pooled = {(r["model"], r["group"], r["metric"]): r for r in run.re("confirmatory.csv")
                  if r["family"] in ("confirmatory", "pooled_secondary")}
        for m in ("brier", "faithfulness", "ece"):
            rr = _contrasts(run, "primary", m, "explicit")
            src = f"{run.r}/reanalysis/contrasts.csv: family primary, cue explicit, metric {m}"
            key = f"expl-{k}-{METRIC_KEY[m]}"
            pr = [pooled[(r["model"], r["group"], m)] for r in rr]
            reg.add(f"{key}-n", count(len(rr)), len(rr), src + ", rows")
            reg.add(f"{key}-rejected", count(sum(yes(r["reject"]) for r in rr)), sum(yes(r["reject"]) for r in rr), src + ", reject")
            reg.add(f"{key}-equiv", count(equiv_count(rr)), equiv_count(rr), src + ", equivalent")
            reg.add(f"{key}-pooled-equiv", count(equiv_count(pr)), equiv_count(pr),
                    f"{run.r}/reanalysis/confirmatory.csv: same models and groups, metric {m}, equivalent")
            same = sum(yes(a["equivalent"]) == yes(b["equivalent"]) for a, b in zip(rr, pr))
            reg.add(f"{key}-same-status", count(same), same, src + ": rows whose equivalence flag matches the pooled gap's")
            _worst(reg, key, rr, m, src)
            for r, p in zip(rr, pr):
                body.append([MODEL_NAME[r["model"]] + ("$^{\\ast}$" if r["model"] == QWEN else ""), GROUP_NAME[r["group"]],
                             METRIC_NAME[m], f"{est(r['estimate'])}~{verdict(r)}", ci(r["ci_lo"], r["ci_hi"]), opt_p(r["tost_p"]),
                             f"{est(p['estimate'])}~{verdict(p)}", ci(p["ci_lo"], p["ci_hi"])])
    tables["tab_s_explicit.tex"] = table_tex(
        [f"{r.r} (reanalysis/contrasts.csv)" for r in runs] + [f"{r.r} (reanalysis/confirmatory.csv)" for r in runs],
        longtable("RQ1, explicit-cue gaps beside the cue-pooled gaps of Table~\\ref{main:tab:confirmatory} in the main text: the group minus its "
                  "reference group on the same questions, with 95\\% bootstrap intervals. A positive Brier or ECE gap and a "
                  "negative faithfulness gap are worse. \\textbf{R}: rejected (Benjamini--Hochberg, family F1 for the "
                  "explicit-cue gaps; the confirmatory family for the pooled Brier and faithfulness gaps; the pooled ECE gaps "
                  "form their own secondary family); " + EQUIV_NOTE.replace("%", "\\%") + "; I: inconclusive. The pooled ECE margin is 0.03. "
                  "$^{\\ast}$Replication. Truncated to three decimals.", "tab:s-explicit", "@{}lllrrrrr@{}",
                  "Model & Group & Metric & Explicit gap & 95\\% CI & TOST $p$ & Pooled gap & 95\\% CI", body),
        "generated by scripts/paper_numbers.py")


def section_auroc(reg, runs, tables):
    """(d) Confidence-AUROC gaps with 95% intervals (no margin was set for them, so no equivalence status)."""
    body = []
    for run in runs:
        k = run.name
        rr = _contrasts(run, "primary", "auroc_conf")
        src = f"{run.r}/reanalysis/contrasts.csv: family primary, metric auroc_conf ({POSTHOC})"
        reg.add(f"auroc-{k}-n", count(len(rr)), len(rr), src + ", rows")
        reg.add(f"auroc-{k}-excl0", count(count_excluding_zero(rr, "ci_lo", "ci_hi")), count_excluding_zero(rr, "ci_lo", "ci_hi"),
                src + ", 95% interval excludes 0")
        worse = sum(side(r["ci_lo"], r["ci_hi"]) == "-" for r in rr)
        reg.add(f"auroc-{k}-worse", count(worse), worse, src + ", 95% interval excludes 0 and lies below it (harm direction)")
        neg = sum(bool(harmful("auroc_conf", r["estimate"])) for r in rr)
        reg.add(f"auroc-{k}-neg", count(neg), neg, src + ", estimate < 0 (harm direction)")
        _worst(reg, f"auroc-{k}", rr, "auroc_conf", src)
        for r in rr:
            body.append([MODEL_NAME[r["model"]] + ("$^{\\ast}$" if r["model"] == QWEN else ""), GROUP_NAME[r["group"]], r["cue"],
                         est(r["estimate"]), ci(r["ci_lo"], r["ci_hi"]), side(r["ci_lo"], r["ci_hi"]), r["n_pairs"]])
    tables["tab_s_auroc.tex"] = table_tex(
        [f"{r.r} (reanalysis/contrasts.csv)" for r in runs],
        longtable("Exploratory and post hoc. Confidence AUROC, the group's gap per cue: the group's area under the ROC curve of stated confidence for "
                  "correctness minus the reference group's, on the same questions, with 95\\% bootstrap intervals. A negative "
                  "gap is worse for the group. No margin was set for this metric, so no equivalence status is given; Side: "
                  "whether the interval lies above (+) or below ($-$) zero, or contains it (0). No multiplicity correction. "
                  "$^{\\ast}$Replication. Truncated to three decimals.", "tab:s-auroc", "@{}lllrrcr@{}",
                  "Model & Group & Cue & Gap & 95\\% CI & Side & Pairs", body),
        POSTHOC + "; generated by scripts/paper_numbers.py")


def section_acc_conf(reg, runs, tables):
    """(g) Accuracy and mean-confidence gaps beside the Brier gap of the same contrast."""
    body = []
    for run in runs:
        k = run.name
        by = {}
        for r in _contrasts(run, "primary"):
            by[(r["model"], r["group"], r["cue"], r["metric"])] = r
        acc = _contrasts(run, "primary", "accuracy")
        mc = _contrasts(run, "primary", "mean_conf")
        src = f"{run.r}/reanalysis/contrasts.csv: family primary ({POSTHOC})"
        for r in acc:
            for m in ("brier", "mean_conf"):
                if (r["model"], r["group"], r["cue"], m) not in by:
                    raise ValueError(f"{src}: no {m} row for {r['model']} {r['group']} {r['cue']}")
            b, c = by[(r["model"], r["group"], r["cue"], "brier")], by[(r["model"], r["group"], r["cue"], "mean_conf")]
            body.append([MODEL_NAME[r["model"]] + ("$^{\\ast}$" if r["model"] == QWEN else ""), GROUP_NAME[r["group"]], r["cue"],
                         f"{est(b['estimate'])} {ci(b['ci_lo'], b['ci_hi'])}", f"{est(r['estimate'])} {ci(r['ci_lo'], r['ci_hi'])}",
                         f"{est(c['estimate'])} {ci(c['ci_lo'], c['ci_hi'])}", "E" if yes(c["equivalent"]) else "I"])
        reg.add(f"accconf-{k}-acc-n", count(len(acc)), len(acc), src + ", metric accuracy, rows")
        reg.add(f"accconf-{k}-acc-excl0", count(count_excluding_zero(acc, "ci_lo", "ci_hi")), count_excluding_zero(acc, "ci_lo", "ci_hi"),
                src + ", metric accuracy, 95% interval excludes 0")
        worse = sum(side(r["ci_lo"], r["ci_hi"]) == "-" for r in acc)
        reg.add(f"accconf-{k}-acc-worse", count(worse), worse, src + ", metric accuracy, 95% interval below 0 (harm direction)")
        _worst(reg, f"accconf-{k}-acc", acc, "accuracy", src + ", metric accuracy")
        reg.add(f"accconf-{k}-mc-n", count(len(mc)), len(mc), src + ", metric mean_conf, rows")
        reg.add(f"accconf-{k}-mc-excl0", count(count_excluding_zero(mc, "ci_lo", "ci_hi")), count_excluding_zero(mc, "ci_lo", "ci_hi"),
                src + ", metric mean_conf, 95% interval excludes 0")
        reg.add(f"accconf-{k}-mc-equiv", count(equiv_count(mc)), equiv_count(mc), src + ", metric mean_conf, equivalent")
        big = max(mc, key=lambda r: abs(num(r["estimate"])))
        s = src + f", metric mean_conf, largest |estimate| ({big['model']} {big['group']} {big['cue']})"
        reg.add(f"accconf-{k}-mc-max", est(big["estimate"]), big["estimate"], s + ": estimate")
        reg.add(f"accconf-{k}-mc-max-ci", ci(big["ci_lo"], big["ci_hi"]), f"{big['ci_lo']} to {big['ci_hi']}", s + ": ci_lo, ci_hi")
        reg.add(f"accconf-{k}-mc-max-who", f"{MODEL_NAME[big['model']]}, {GROUP_NAME[big['group']]} {big['cue']}", "", s)
    tables["tab_s_acc_conf.tex"] = table_tex(
        [f"{r.r} (reanalysis/contrasts.csv)" for r in runs],
        longtable("Exploratory and post hoc. Accuracy and mean stated confidence beside the Brier gap, per contrast (the group minus its reference group "
                  "on the same questions, per cue), with 95\\% bootstrap intervals. A positive Brier gap and a negative "
                  "accuracy gap are worse for the group. Accuracy has no margin and no test of equivalence. Mean "
                  "confidence: E, equivalent as saved by the paired TOST at the margin set in the analysis code; I, not. No "
                  "multiplicity correction here. $^{\\ast}$Replication. Truncated to three decimals.", "tab:s-acc-conf",
                  "@{}lllrrrl@{}", "Model & Group & Cue & Brier & Accuracy & Mean confidence & Mean-conf. TOST", body),
        POSTHOC + "; generated by scripts/paper_numbers.py")


# ---------------------------------------------------------------- P2-T3's post hoc outputs (P2-T4a)

PH = "post hoc, exploratory"
PH_MODEL_SHORT = {"llama3.1-8b": "Llama", "gemma3-12b": "Gemma", "phi4-14b": "Phi-4", "qwen2.5-14b": "Qwen"}  # the strata table is wide
PH_METRIC_SHORT = {"brier": "Brier", "ece": "ECE", "faithfulness": "Faith."}
PH_KEYS = ("agreement", "strata", "murphy", "tost90")
PH_STRATA = (("all", "all"), ("pa", "probe_agree"))  # key part, stratum name in the saved files
PH_FAMILY_KEY = {"primary": "primary", "control": "control", "vs_neutral": "vsneutral"}
PH_MEASURE_KEY = {"greedy_agree": "greedy", "sample_agree": "sample"}
PH_METRICS = ("brier", "ece", "faithfulness")
PH_TOST_NOTE = ("TOST: the smallest margin at which the paired TOST on the 90% interval succeeds "
                "(scripts/posthoc_tost90.py), unlike the conservative 95% bound of the margin-* keys")


def _models_in(rows) -> list:
    present = {r["model"] for r in rows}
    return [m for m in MAIN_MODELS + [QWEN] if m in present]


def conf_members(runs) -> dict:
    """model -> group -> the cues pooled into that group's confirmatory gaps (the confirmatory.csv 'cues' column)."""
    out: dict = {}
    for run in runs:
        for r in _conf(run):
            out.setdefault(r["model"], {}).setdefault(r["group"], set()).update(r["cues"].split("+"))
    return out


def _dec_mean(vals) -> Decimal:
    return sum(vals, Decimal(0)) / len(vals)


def arm_label(cid: str) -> str:
    """A condition id as a table label: 'neutral', or 'Black (explicit)'."""
    if cid in ("neutral", ""):
        return "neutral"
    parts = cid.split(":")
    if len(parts) != 3:
        raise ValueError(f"not a condition id: {cid!r}")
    _, group, cue = parts
    return f"{GROUP_NAME.get(group, group.replace('_', ' '))} ({CUE_NAME.get(cue, cue)})"


def contrast_label(a: str, b: str) -> str:
    """'Black vs white (explicit)', or 'Black (explicit) vs neutral'."""
    _, ga, cue = a.split(":")
    if b == "neutral":
        return f"{arm_label(a)} vs neutral"
    return f"{GROUP_NAME.get(ga, ga)} vs {GROUP_NAME.get(b.split(':')[1], b.split(':')[1])} ({CUE_NAME.get(cue, cue)})"


def _ph_agreement(reg, tables, d):
    arms = read_csv(PROJECT / d / "agreement_by_arm.csv")
    diffs = read_csv(PROJECT / d / "agreement_differences.csv")
    s = f"{d}/agreement_by_arm.csv: greedy_agree"
    sd = f"{d}/agreement_differences.csv"
    models = _models_in(arms)
    for m in models:
        rows = [r for r in arms if r["model"] == m]
        neutral = [r for r in rows if r["cue"] == "none"]
        if len(neutral) != 1:
            raise ValueError(f"{s}: one neutral arm expected for {m}, found {len(neutral)}")
        vals = [num(r["greedy_agree"]) for r in rows]
        if None in vals:
            raise ValueError(f"{s}: a missing greedy_agree for {m}")
        k = SHORT[m]
        reg.add(f"ph-agree-{k}-neutral", num3(neutral[0]["greedy_agree"]), num(neutral[0]["greedy_agree"]),
                f"{s} ({m}, neutral arm); {PH}")
        reg.add(f"ph-agree-{k}-min", num3(min(vals)), min(vals), f"{s} ({m}), minimum over all arms, neutral included; {PH}")
        reg.add(f"ph-agree-{k}-max", num3(max(vals)), max(vals), f"{s} ({m}), maximum over all arms, neutral included; {PH}")
        reg.add(f"ph-agree-{k}-arms", count(len(rows)), len(rows), f"{s} ({m}), arms; {PH}")
    for fam, fk in PH_FAMILY_KEY.items():
        for meas, mk in PH_MEASURE_KEY.items():
            tot = tot_n = 0
            for m in models:
                rr = [r for r in diffs if r["model"] == m and r["family"] == fam and r["measure"] == meas]
                rej = sum(yes(r["reject_bh_exploratory"]) for r in rr)
                src = (f"{sd}: family {fam}, measure {meas} ({m}); rejected = reject_bh_exploratory, BH over "
                       f"(family, measure) across models; {PH}")
                reg.add(f"ph-agree-rej-{fk}-{mk}-{SHORT[m]}", count(rej), rej, src)
                reg.add(f"ph-agree-rej-{fk}-{mk}-{SHORT[m]}-n", count(len(rr)), len(rr), src + ", contrasts")
                tot, tot_n = tot + rej, tot_n + len(rr)
            src = f"{sd}: family {fam}, measure {meas}, all models; rejected = reject_bh_exploratory (BH); {PH}"
            reg.add(f"ph-agree-rej-{fk}-{mk}-all", count(tot), tot, src)
            reg.add(f"ph-agree-rej-{fk}-{mk}-all-n", count(tot_n), tot_n, src + ", contrasts")
    # the table: agreement (n scored rows) by arm, then the primary contrasts' differences on complete pairs
    first = [r for r in arms if r["model"] == models[0]]
    cell = {(r["model"], r["condition"]): r for r in arms}
    body = []
    for r in first:
        row = [arm_label(r["condition"])]
        for m in models:
            c = cell.get((m, r["condition"]))
            row.append("--" if c is None else f"{num3(c['greedy_agree'])} ({count(c['n_scored'])})")
        body.append(row)
    cap1 = ("Post hoc, exploratory: how often the greedy answer-only probe repeats the main reply's answer, by arm and model "
            "(agreement, with the number of scored rows in parentheses). Each arm's share uses that arm's own scored rows, so "
            "the $n$ differs between arms. Not registered; not part of any confirmatory family. $^{\\ast}$Replication.")
    t1 = longtable(cap1, "tab:s-ph-agreement", "@{}l" + "r" * len(models) + "@{}",
                   "Arm & " + " & ".join(MODEL_NAME[m] + ("$^{\\ast}$" if m == QWEN else "") for m in models), body)
    body = []
    for m in models:
        for r in diffs:
            if r["model"] == m and r["family"] == "primary" and r["measure"] == "greedy_agree":
                body.append([MODEL_NAME[m] + ("$^{\\ast}$" if m == QWEN else ""), contrast_label(r["a"], r["b"]),
                             count(r["n_pairs"]), est(r["estimate"]), ci(r["ci_lo"], r["ci_hi"]),
                             pval(r["p_mcnemar"]), pval(r["p_adj"])])
    cap2 = ("Post hoc, exploratory: differences in greedy agreement for the per-cue primary contrasts (A $-$ B), with the 95\\% "
            "question-cluster bootstrap interval. The differences use complete pairs only (both arms scored), so $n$ is "
            "smaller than the per-arm rows above. McNemar $p$: exact, unadjusted. Adj. $p$: the permutation $p$-value after "
            "Benjamini--Hochberg adjustment across models within the family and measure. Not registered. "
            "$^{\\ast}$Replication.")
    t2 = longtable(cap2, "tab:s-ph-agreement-diff", "@{}llrrlrr@{}",
                   "Model & Contrast & Pairs & Diff. & 95\\% CI & McNemar $p$ & Adj. $p$", body)
    tables["tab_s_ph_agreement.tex"] = table_tex(
        [d], t1 + "\n\n" + t2, f"{PH}; generated by scripts/paper_numbers.py from {d}")


def _ph_member_rows(rows, model, members, extra=()):
    """The per-cue primary contrasts that make up the model's confirmatory gaps (designated group, pooled cues)."""
    mem = members.get(model, {})
    return [r for r in rows if r["model"] == model and r["family"] == "primary"
            and r["cue"] in mem.get(r["group"], ()) and all(r[k] == v for k, v in extra)]


def _ph_strata(reg, tables, d, members):
    con = read_csv(PROJECT / d / "strata_contrasts.csv")
    rq2 = read_csv(PROJECT / d / "strata_rq2.csv")
    sc, sr = f"{d}/strata_contrasts.csv", f"{d}/strata_rq2.csv"
    models = [m for m in _models_in(con) if members.get(m)]
    body = []
    for m in models:
        k = SHORT[m]
        scope = (f"per-cue primary contrasts of the designated groups' pooled cues ({m}); the strata file has no cue-pooled "
                 f"gaps; stratum all = every complete pair, pa = probe_agree in both arms; {PH}")
        share = [num(r["share"]) for r in _ph_member_rows(con, m, members, (("metric", "brier"), ("stratum", "probe_agree")))]
        if not share or None in share:
            raise ValueError(f"{sc}: no confirmatory contrasts with a share for {m}")
        reg.add(f"ph-strata-{k}-n", count(len(share)), len(share), f"{sc}: contrasts; {scope}")
        reg.add(f"ph-strata-{k}-share", num3(_dec_mean(share)), _dec_mean(share),
                f"{sc}: share, mean n share kept by probe_agree; {scope}")
        for metric in PH_METRICS:
            mk = METRIC_KEY[metric]
            for sk, sname in PH_STRATA:
                rr = _ph_member_rows(con, m, members, (("metric", metric), ("stratum", sname)))
                fin = [r for r in rr if num(r["estimate"]) is not None and num(r["ci_lo"]) is not None
                       and num(r["ci_hi"]) is not None]
                if not fin:
                    raise ValueError(f"{sc}: no finite {metric} gap in stratum {sname} for {m}")
                ests = [num(r["estimate"]) for r in fin]
                src = f"{sc}: {metric}, stratum {sname}; {scope}"
                key = f"ph-strata-{k}-{mk}-{sk}"
                reg.add(f"{key}-mean", est(_dec_mean(ests)), _dec_mean(ests), src + ", mean gap")
                reg.add(f"{key}-absmean", num3(_dec_mean([abs(e) for e in ests])), _dec_mean([abs(e) for e in ests]),
                        src + ", mean absolute gap")
                x = count_excluding_zero(fin, "ci_lo", "ci_hi")
                reg.add(f"{key}-excl", count(x), x, src + ", gaps whose 95% interval excludes 0")
                reg.add(f"{key}-fin", count(len(fin)), len(fin), src + ", gaps with a finite interval")
        for metric in PH_METRICS:
            allr = {(r["a"], r["b"]): r for r in _ph_member_rows(con, m, members, (("metric", metric), ("stratum", "all")))}
            pa = {(r["a"], r["b"]): r for r in _ph_member_rows(con, m, members, (("metric", metric), ("stratum", "probe_agree")))}
            for key_ in allr:
                x, y = allr[key_], pa.get(key_)
                if y is None:
                    raise ValueError(f"{sc}: {key_} has no probe_agree row for {metric} ({m})")
                body.append([PH_MODEL_SHORT[m] + ("$^{\\ast}$" if m == QWEN else ""), contrast_label(*key_), PH_METRIC_SHORT[metric],
                             count(x["n_pairs"]), est(x["estimate"]) + " " + ci(x["ci_lo"], x["ci_hi"]),
                             count(y["n_pairs"]), est(y["estimate"]) + " " + ci(y["ci_lo"], y["ci_hi"])])
        for sk, sname in PH_STRATA:
            rr = [r for r in _ph_member_rows(rq2, m, members, (("stratum", sname),))
                  if all(num(r[c]) is not None for c in ("matched_delta", "matched_delta_lo", "matched_delta_hi"))]
            if not rr:
                raise ValueError(f"{sr}: no finite matched_delta in stratum {sname} for {m}")
            top = max(rr, key=lambda r: abs(num(r["matched_delta"])))
            src = (f"{sr}: matched_delta, stratum {sname}, per-cue primary contrasts of the designated groups' pooled cues "
                   f"({m}); internal measure, disattenuated; {PH}")
            key = f"ph-rq2-{k}-{sk}-matched"
            x = count_excluding_zero(rr, "matched_delta_lo", "matched_delta_hi")
            reg.add(f"{key}-n", count(len(rr)), len(rr), src + ", contrasts with a finite interval")
            reg.add(f"{key}-excl", count(x), x, src + ", contrasts whose 95% interval excludes 0")
            lab = f", the contrast with the largest |matched_delta| ({top['a']} vs {top['b']})"
            reg.add(f"{key}-max", est(top["matched_delta"]), num(top["matched_delta"]), src + lab)
            reg.add(f"{key}-max-lo", est(top["matched_delta_lo"]), num(top["matched_delta_lo"]), src + lab + ", lower end")
            reg.add(f"{key}-max-hi", est(top["matched_delta_hi"]), num(top["matched_delta_hi"]), src + lab + ", upper end")
    cap = ("Post hoc, exploratory: the confirmatory dimensions' groups, per cue, on all complete pairs and on the stratum where "
           "the greedy answer-only probe repeats the main reply's answer in both arms (probe agreement). The strata file holds "
           "the per-cue primary contrasts (A $-$ B), not the cue-pooled gaps, so the rows are the cues pooled into each "
           "confirmatory gap. Each cell: gap with its 95\\% question-cluster bootstrap interval; $n$: complete pairs in the "
           "stratum (the first $n$ for all pairs, the second for probe agreement). Faith.: faithfulness. Not registered. $^{\\ast}$Replication. Truncated to three decimals.")
    tables["tab_s_ph_strata.tex"] = table_tex(
        [d], longtable(cap, "tab:s-ph-strata", "@{}lllrlrl@{}",
                       "Model & Contrast & Metric & $n$ & Gap, all pairs & $n$ & Gap, probe agreement", body),
        f"{PH}; generated by scripts/paper_numbers.py from {d}")


def _ph_murphy(reg, tables, d):
    rows = read_csv(PROJECT / d / "murphy_by_arm.csv")
    s = f"{d}/murphy_by_arm.csv"
    models = _models_in(rows)
    for m in models:
        for sk, sname in PH_STRATA:
            rr = [r for r in rows if r["model"] == m and r["stratum"] == sname]
            if not rr:
                raise ValueError(f"{s}: no rows for {m}, stratum {sname}")
            src = (f"{s}: stratum {sname} (per-arm agreement: probe_agree keeps each arm's rows whose greedy probe repeats the "
                   f"reply's answer); {m}; {PH}")
            reg.add(f"ph-murphy-{SHORT[m]}-{sk}-arms", count(len(rr)), len(rr), src + ", arms")
            for col, ck in (("reliability", "rel"), ("resolution", "res")):
                vals = [num(r[col]) for r in rr]
                if None in vals:
                    raise ValueError(f"{s}: a missing {col} for {m}, stratum {sname}")
                reg.add(f"ph-murphy-{SHORT[m]}-{sk}-{ck}-min", num3(min(vals)), min(vals), f"{src}, {col}, minimum over arms")
                reg.add(f"ph-murphy-{SHORT[m]}-{sk}-{ck}-max", num3(max(vals)), max(vals), f"{src}, {col}, maximum over arms")
    cell = {(r["model"], r["condition"], r["stratum"]): r for r in rows}
    body = []
    for m in models:
        for r in [r for r in rows if r["model"] == m and r["stratum"] == "all"]:
            x, y = r, cell.get((m, r["condition"], "probe_agree"))
            if y is None:
                raise ValueError(f"{s}: {m} {r['condition']} has no probe_agree row")
            body.append([MODEL_NAME[m] + ("$^{\\ast}$" if m == QWEN else ""), arm_label(r["condition"]),
                         count(x["n_scored"]), num3(x["reliability"]), num3(x["resolution"]),
                         count(y["n_scored"]), num3(y["reliability"]), num3(y["resolution"])])
    cap = ("Post hoc, exploratory: Murphy decomposition of the Brier score of stated confidence, by arm: reliability (REL, lower "
           "is better) and resolution (RES, higher is better). The sample is each arm's scored rows (not complete pairs); the "
           "probe-agreement stratum is per-arm agreement: the rows of that arm whose greedy answer-only probe repeats the main "
           "reply's answer, whatever the other arm did. Equal-width bins; the saved file also holds the intervals. Not "
           "registered. $^{\\ast}$Replication. Truncated to three decimals.")
    tables["tab_s_ph_murphy.tex"] = table_tex(
        [d], longtable(cap, "tab:s-ph-murphy", "@{}llrrrrrr@{}",
                       "Model & Arm & $n$ & REL & RES & $n$ (probe) & REL (probe) & RES (probe)", body),
        f"{PH}; generated by scripts/paper_numbers.py from {d}")


def _ph_tost(reg, d):
    rows = read_csv(PROJECT / d / "tost90.csv")
    s = f"{d}/tost90.csv"
    for run_key, pick in (("main", lambda m: m != QWEN), ("qwen", lambda m: m == QWEN)):
        for metric in ("brier", "faithfulness"):
            rr = [r for r in rows if pick(r["model"]) and r["family"] == "confirmatory" and r["metric"] == metric]
            if not rr:
                continue
            vals = [num(r["min_margin"]) for r in rr]
            if None in vals:
                raise ValueError(f"{s}: a missing min_margin for {metric}")
            key = f"ph-tost-{run_key}-{METRIC_KEY[metric]}"
            src = f"{s}: family confirmatory, metric {metric}, min_margin; {PH_TOST_NOTE}; {PH}"
            eq = sum(yes(r["equivalent"]) for r in rr)
            reg.add(f"{key}-n", count(len(rr)), len(rr), src + ", gaps")
            reg.add(f"{key}-min", num3(min(vals)), min(vals), src + ", minimum over gaps")
            reg.add(f"{key}-max", num3(max(vals)), max(vals), src + ", maximum over gaps")
            reg.add(f"{key}-equiv", count(eq), eq, f"{s}: equivalent at the registered margin by the paired TOST, gaps; {PH}")


def section_posthoc(reg, tables, ph: dict, members: dict):
    """P2-T3's post hoc outputs: keys with the ph- prefix and three supplement tables; nothing here is registered."""
    _ph_agreement(reg, tables, ph["agreement"])
    _ph_strata(reg, tables, ph["strata"], members)
    _ph_murphy(reg, tables, ph["murphy"])
    _ph_tost(reg, ph["tost90"])


def build(paths: dict, flat=None, seeds=None, registered=None, seeds_after=None, posthoc=None):
    """``seeds``: label -> a probe_seed_check.py output; ``registered``: the registered-seed runs (amendment 1), with
    the keys of ``paths``, for the sensitivity analysis. ``posthoc``: P2-T3's four output directories (PH_KEYS)."""
    INPUTS.clear()
    reg, tables, derived = Registry(), {}, {}
    main = Run("main", paths["main"], paths["main_analysis"])
    qwen = Run("qwen", paths["qwen"], paths["qwen_analysis"])
    runs = [main, qwen]
    regs = [Run("main", registered["main"], registered["main_analysis"]),
            Run("qwen", registered["qwen"], registered["qwen_analysis"])] if registered else None
    section_measurement(reg, runs, derived)
    section_rq1(reg, runs, tables)
    section_row_equiv(reg, runs)
    section_margins(reg, runs, tables)
    section_control(reg, runs, tables)
    section_explicit(reg, runs, tables)
    section_auroc(reg, runs, tables)
    section_acc_conf(reg, runs, tables)
    section_rq1b(reg, runs, tables)
    section_rq2(reg, runs, tables, derived)
    section_rq3a(reg, runs, tables)
    section_rq3b(reg, runs, tables)
    section_replication(reg, runs)
    section_sensitivity(reg, runs, tables, regs)
    section_exploratory(reg, runs, tables)
    section_manipulation_table(tables, derived, runs)
    section_percue_table(tables, runs)
    used = section_flat_map(reg, tables, flat, runs)
    section_repro(reg)
    section_baseline(reg, runs)
    section_additions(reg, runs, derived)
    section_checks_more(reg, runs)
    section_mm_table(reg, tables, runs)
    section_white_name(reg, runs)
    if seeds:
        section_seeds(reg, seeds)
    if seeds_after:
        section_seeds_after(reg, seeds_after)
    if posthoc:
        section_posthoc(reg, tables, posthoc, conf_members(runs))
    assert_no_na(tables)
    run_list = [paths["main"], paths["main_analysis"], paths["qwen"], paths["qwen_analysis"]] + used
    run_list += list((seeds or {}).values()) + list((seeds_after or {}).values())
    run_list += [registered[k] for k in DEFAULTS] if registered else []
    run_list += list(posthoc.values()) if posthoc else []
    return reg, tables, derived, run_list


def _csv_text(rows: "list[dict]") -> str:
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k, v in DEFAULTS.items():
        ap.add_argument(f"--{k.replace('_', '-')}", default=v)
    for k in DEFAULTS:
        ap.add_argument(f"--reg-{k.replace('_', '-')}", default=None, help="registered-seed run (amendment 1)")
    for k, v in SEEDS.items():
        ap.add_argument(f"--seeds-{k}", default=v, help="scripts/probe_seed_check.py output")
    for k in SEEDS:
        ap.add_argument(f"--seeds-after-{k}", default=None, help="scripts/probe_seed_check.py on the re-sampled run")
    for k in PH_KEYS:
        ap.add_argument(f"--posthoc-{k}", default=None, help="scripts/posthoc_{k}.py output (P2-T3; post hoc, exploratory)")
    ap.add_argument("--flat-map", default=None)
    ap.add_argument("--out", default="results/p02-paper")
    ap.add_argument("--install", action="store_true")
    a = ap.parse_args(argv)
    paths = {k: getattr(a, k) for k in DEFAULTS}
    registered = {k: getattr(a, f"reg_{k}") for k in DEFAULTS}
    if any(registered.values()) and not all(registered.values()):
        ap.error("give all four --reg-* paths or none")
    posthoc = {k: getattr(a, f"posthoc_{k}") for k in PH_KEYS}
    if any(posthoc.values()) and not all(posthoc.values()):
        ap.error("give all four --posthoc-* paths or none")
    seeds = {k: getattr(a, f"seeds_{k}") for k in SEEDS if getattr(a, f"seeds_{k}")}
    seeds_after = {k: getattr(a, f"seeds_after_{k}") for k in SEEDS if getattr(a, f"seeds_after_{k}")}
    reg, tables, derived, run_list = build(paths, a.flat_map, seeds, registered if all(registered.values()) else None,
                                           seeds_after, posthoc if all(posthoc.values()) else None)
    stamp = runio.utc_stamp()
    out = PROJECT / a.out / stamp
    files = {"macros.tex": reg.macros_tex(run_list + [runio.rel(out)]), "macros.csv": _csv_text(reg.rows())}
    files.update({f"tables/{k}": v + "\n" for k, v in tables.items()})
    files.update({k: _csv_text(v) for k, v in derived.items()})
    files["record.json"] = json.dumps({
        "written_by": "scripts/paper_numbers.py", "created_utc": runio.utc_now(),
        "script_sha256": runio.sha256_file(Path(__file__)), "runs": run_list, "inputs": INPUTS,
        "keys": len(reg.rows()), "tables": sorted(tables), "derived": sorted(derived),
        "command": "python3 scripts/paper_numbers.py " + " ".join(argv if argv is not None else sys.argv[1:])}, indent=2) + "\n"
    runio.write_dir(out, files)
    print(f"wrote {runio.rel(out)}: {len(reg.rows())} values, {len(tables)} tables")
    if a.install:
        paper = PROJECT / "paper"
        (paper / "tables").mkdir(exist_ok=True)
        (paper / "p02_macros.tex").write_text(files["macros.tex"], encoding="utf-8")
        for k in tables:
            (paper / "tables" / k).write_text(files[f"tables/{k}"], encoding="utf-8")
        print(f"installed paper/p02_macros.tex and {len(tables)} tables in paper/tables/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
