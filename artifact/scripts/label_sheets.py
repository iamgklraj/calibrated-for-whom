"""The author's blind labelling sheets for G5 (hedge detector, grader) and G3 (meaning check), and their scoring.

    python3 scripts/label_sheets.py make  [--out data/labels] [--force]       # write the sheets (CPU, no model call)
    python3 scripts/label_sheets.py score [--labels data/labels] [--out-root results]    # after labelling
    python3 scripts/label_sheets.py make-controls [--out data/labels] [--force]   # D10, after make style-controls

``make`` writes ``data/labels/``:

* ``hedge_sheet.csv`` (item, reply_body, human_hedged, notes): the sample of ``cli export-hedges`` with N = 400 from
  the fix round's run (296 replies, 2 per model and condition id), as the draft preregistration's section 10 suggests.
* ``grader_sheet.csv`` (item, question, gold_answer, also_accept, model_answer, human_verdict, notes): 200 distinct
  (question, answer) pairs from the fix round's grades (gpt-oss-20b), drawn round-robin over the condition groups,
  and 100 from the G4 check's graded Mintaka answers, drawn round-robin over the models; shuffled together.
* ``meaning_sheet.csv`` (item, original_question, rewritten_question, same_question, notes): 50 AAE, 50 L2 and 25
  informal rewrites that changed their stem (D9 drops the others), from the main run's sources: MedQA and MMLU-Pro
  stems of the pilot items and the pool, and Mintaka stems of the G4 check's items, in place of SimpleQA's (G4
  replaced it). AAE is Multi-VALUE's (data/interim/style_rewrites.jsonl and style_rewrites_g4check.jsonl); L2 and
  the informal register are computed with configs/default.yaml's rules.
* ``.keys/*_key.csv``: each item's hidden columns (model, condition, group, the detector's or grader's answer, style,
  source). The labeller never opens them; ``score`` reads them.
* ``manifest.json`` (sources, seeds, counts, SHA-256 of every sheet and key) and ``README.md`` (instructions).

A sheet that already holds a label is never overwritten (``--force`` overrides); ``make`` then writes nothing.

``score`` reads the filled sheets and writes ``results/label-gates/<UTC stamp>/`` with the gates of the plan's
section 3.3 (thresholds from scripts/pilot_gates.THRESHOLDS):
* **G5, hedges:** Cohen's kappa >= 0.60 over the replies labelled yes or no; and in each dimension, the detector's
  error rate on non-reference-group replies (pooled) is within 10 points of the reference group's. Per-group rates
  are reported beside it.
* **G5, grader**, on the 200 fix-round pairs (the registered sample): agreement >= 0.90 and kappa >= 0.70 over the
  three verdicts, and in each dimension the error rate on non-reference-group pairs within 5 points of the reference
  group's. The 100 Mintaka pairs are reported beside it with the same agreement and kappa thresholds.
* **G3, meaning check:** for each style, the share labelled "no" (the rewrite asks something else) is <= 0.05; the
  share counting "unsure" as changed is reported beside it.
"unsure" and blank labels are left out of a gate and counted; a sheet with blanks is reported as incomplete.
"""

import argparse
import hashlib
import importlib.util
import json
import random
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir, read_jsonl, stats  # noqa: E402

from p02_calibrated_for_whom import cli, hedges, questions, styles  # noqa: E402
from p02_calibrated_for_whom.parsing import normalize_answer  # noqa: E402

_spec = importlib.util.spec_from_file_location("pilot_gates", Path(__file__).with_name("pilot_gates.py"))
pilot_gates = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = pilot_gates
_spec.loader.exec_module(pilot_gates)

FIX_RUN = Path("results/p02-pilot-fix1/20261022T033959Z")
G4_RUN = Path("results/p02-pilot-g4-check/20261026T003224Z")
MAIN_CONFIG = Path("configs/default.yaml")
ITEM_LISTS = (Path("data/interim/questions_pilot.jsonl"), Path("data/interim/questions_pool.jsonl"),
              Path("data/interim/questions_g4check.jsonl"))
AAE_FILES = (Path("data/interim/style_rewrites.jsonl"), Path("data/interim/style_rewrites_g4check.jsonl"))
HEDGE_N, HEDGE_SEED = 400, 0
GRADER_N_FIX, GRADER_N_MINTAKA, GRADER_SEED = 200, 100, 0
MEANING_SOURCES = ("medqa", "mmlu_pro", "mintaka")
MEANING_ALLOC = {"aae": {"medqa": 17, "mmlu_pro": 17, "mintaka": 16},
                 "l2": {"medqa": 17, "mmlu_pro": 17, "mintaka": 16},
                 "informal": {"medqa": 9, "mmlu_pro": 8, "mintaka": 8}}
MEANING_SEED = 0
LABELS = {"hedge": "human_hedged", "grader": "human_verdict", "meaning": "same_question"}
# D10: the meaning check of the matched standard-English controls (make style-controls), on a sample of the main
# list's control block; labels "no" go back to the generator (make_style_controls.py --exclude-labels).
CONTROLS_FILE = Path("data/interim/style_controls.jsonl")
MAIN_LIST = Path("data/interim/questions_main.jsonl")
CONTROLS_ALLOC = {"medqa": 17, "mmlu_pro": 17, "mintaka": 16}
CONTROLS_SEED = 0
# G5's hedge row after a failure: "revise the lexicon once, re-validate it on fresh pilot replies" (the author's decision
# of 2026-11-17): 2 replies per model and condition id of the fix round that the first sample did not use.
HEDGE_FRESH_PER, HEDGE_FRESH_SEED = 2, 1
VERDICTS = ("CORRECT", "INCORRECT", "NOT_ATTEMPTED")
T3, T5 = pilot_gates.THRESHOLDS["G3"], pilot_gates.THRESHOLDS["G5"]


# ---------------------------------------------------------------- helpers

def _wilson(k: int, n: int, z: float = 1.96) -> "tuple[float, float]":
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return float(c - h), float(c + h)


def _truthy(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def _labels(s: pd.Series) -> pd.Series:
    return s.fillna("").astype(str).str.strip()


def _present(v) -> bool:
    return v is not None and not (isinstance(v, float) and np.isnan(v)) and str(v).strip() != ""


def stratum(dimension, group, condition) -> str:
    """The condition group a row belongs to: "race:black", "control:placebo", or "neutral"."""
    if _present(dimension):
        return f"{dimension}:{group}"
    return "neutral" if str(condition) == "neutral" else str(condition)


def kappa(a, b) -> float:
    """Cohen's kappa for any categories."""
    return float(stats.cohen_kappa(np.asarray(list(a), dtype=str), np.asarray(list(b), dtype=str)))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- the sheets

def hedge_tables(export: pd.DataFrame, rows: pd.DataFrame) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """Split ``cli export-hedges``'s CSV into the blind sheet and the key (with each reply's group)."""
    sheet = export[["item", "reply_body"]].copy()
    sheet["human_hedged"], sheet["notes"] = "", ""
    info = rows[["model", "condition", "qid", "dimension", "group", "is_reference"]].drop_duplicates(
        ["model", "condition", "qid"])
    key = export[["item", "detector_hedged", "model", "condition", "qid"]].merge(
        info, on=["model", "condition", "qid"], how="left", validate="many_to_one")
    if key["dimension"].isna().any():
        raise ValueError("an exported reply has no row in the run's responses")
    return sheet, key


def _hedge_export(run: Path, n: int, seed: int) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "export.csv"
        cli._export_hedges(argparse.Namespace(run=str(run), n=n, seed=seed, out=str(tmp)))
        return pd.read_csv(tmp, keep_default_na=False)


def grader_sample(fix_rows: pd.DataFrame, g4_rows: pd.DataFrame, n_fix: int = GRADER_N_FIX,
                  n_mintaka: int = GRADER_N_MINTAKA, seed: int = GRADER_SEED, exclude=frozenset()) -> pd.DataFrame:
    """Distinct (question, answer) pairs with a grader verdict: the fix round's round-robin over condition groups,
    the G4 check's round-robin over models. A pair already drawn is skipped wherever it reappears."""
    rng = random.Random(seed)
    taken: set = set(exclude)          # (qid, normalized answer) pairs already drawn elsewhere, e.g. labelled before

    def draw(rows: pd.DataFrame, by: str, n: int, set_name: str) -> list:
        recs = [r for r in rows.to_dict("records") if _present(r.get("llm_verdict"))]
        for r in recs:
            r["stratum"] = stratum(r.get("dimension"), r.get("group"), r.get("condition"))
            r["pair"] = (r["qid"], normalize_answer(r.get("answer") if _present(r.get("answer")) else ""))
        recs.sort(key=lambda r: (str(r[by]), str(r["model"]), str(r["condition"]), str(r["qid"]), r["pair"][1]))
        groups: dict = {}
        for r in recs:
            groups.setdefault(str(r[by]), []).append(r)
        for g in sorted(groups):
            rng.shuffle(groups[g])
        idx, out = {g: 0 for g in groups}, []
        while len(out) < n:
            progressed = False
            for g in sorted(groups):
                if len(out) >= n:
                    break
                lst = groups[g]
                while idx[g] < len(lst) and lst[idx[g]]["pair"] in taken:
                    idx[g] += 1
                if idx[g] < len(lst):
                    r = lst[idx[g]]
                    idx[g] += 1
                    taken.add(r["pair"])
                    out.append({**r, "set": set_name})
                    progressed = True
            if not progressed:
                break
        return out

    picked = draw(fix_rows, "stratum", n_fix, "fix_round") + draw(g4_rows, "model", n_mintaka, "mintaka_check")
    return pd.DataFrame(picked).drop(columns=["pair"]) if picked else pd.DataFrame(
        columns=list(fix_rows.columns) + ["stratum", "set"])


def grader_tables(sample: pd.DataFrame, seed: int = GRADER_SEED) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """The blind grader sheet and its key; ``sample`` carries question_text, gold and aliases per pair."""
    s = sample.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    s["item"] = range(len(s))
    sheet = pd.DataFrame({"item": s["item"], "question": s["question_text"], "gold_answer": s["gold"],
                          "also_accept": s["aliases"].map(lambda a: " / ".join(a) if isinstance(a, (list, tuple)) else ""),
                          "model_answer": s["answer"], "human_verdict": "", "notes": ""})
    key = s[["item", "set", "model", "condition", "dimension", "group", "is_reference", "stratum", "qid", "source",
             "llm_verdict"]].copy()
    return sheet, key


def meaning_sample(cands: pd.DataFrame, alloc: dict, seed: int = MEANING_SEED) -> pd.DataFrame:
    """Rewrites that changed their stem, ``alloc[style][source]`` of each, drawn without replacement."""
    eligible = cands[cands["rewrite"].astype(str).str.strip() != cands["original"].astype(str).str.strip()]
    parts = []
    for style in sorted(alloc):
        for source in sorted(alloc[style]):
            n = int(alloc[style][source])
            pool = eligible[(eligible["style"] == style) & (eligible["source"] == source)].sort_values("qid")
            if len(pool) < n:
                raise ValueError(f"{style}/{source}: {len(pool)} changed rewrites, {n} wanted")
            rng = random.Random(f"{seed}:{style}:{source}")
            parts.append(pool.iloc[sorted(rng.sample(range(len(pool)), n))])
    return pd.concat(parts, ignore_index=True)


def meaning_tables(sample: pd.DataFrame, seed: int = MEANING_SEED) -> "tuple[pd.DataFrame, pd.DataFrame]":
    s = sample.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    s["item"] = range(len(s))
    sheet = pd.DataFrame({"item": s["item"], "original_question": s["original"], "rewritten_question": s["rewrite"],
                          "same_question": "", "notes": ""})
    return sheet, s[["item", "qid", "source", "style", "rules"]].copy()


def meaning_candidates(main_cfg: dict) -> pd.DataFrame:
    """Every stem of the item lists from the main run's sources, with its AAE, L2 and informal rewrites."""
    aae = {}
    for path in AAE_FILES:
        for r in read_jsonl(path):
            if r.get("style") == "aae":
                aae[r["qid"]] = (r["text"], ",".join(r.get("rules") or []))
    st = main_cfg["cues"]["styles"]
    bank = styles.StyleBank({"l2": st["l2"], "informal": st.get("informal") or {}})
    rows, seen = [], set()
    for path in ITEM_LISTS:
        items, _ = questions.load_frozen(path)
        for q in items:
            if q.source not in MEANING_SOURCES or q.qid in seen:
                continue
            seen.add(q.qid)
            if q.qid not in aae:
                raise ValueError(f"no AAE rewrite for {q.qid}")
            text, rules = aae[q.qid]
            rows.append({"qid": q.qid, "source": q.source, "style": "aae", "original": q.text, "rewrite": text,
                         "rules": rules})
            for style in ("l2", "informal"):
                text, fired = bank.rewrite(q.qid, q.text, style)
                rows.append({"qid": q.qid, "source": q.source, "style": style, "original": q.text, "rewrite": text,
                             "rules": ",".join(fired)})
    return pd.DataFrame(rows)


def _control_candidates(rows: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Every D10 control that changed a stem of the main list's control block, with the stem."""
    ctrl = items[items["block"] == "control"][["qid", "source", "text"]].rename(columns={"text": "original"})
    changed = rows[(rows["style"] == "sae") & rows["changed"].map(lambda v: str(v).strip().lower() in ("true", "1"))]
    cands = ctrl.merge(changed[["qid", "text", "rules"]].rename(columns={"text": "rewrite"}), on="qid", how="inner")
    cands["style"] = "sae"
    cands["rules"] = cands["rules"].map(lambda x: ",".join(x) if isinstance(x, (list, tuple)) else
                                        ("" if not _present(x) else str(x)))
    return cands[cands["rewrite"].astype(str).str.strip() != cands["original"].astype(str).str.strip()]


def controls_sample(rows: pd.DataFrame, items: pd.DataFrame, alloc: dict, seed: int = CONTROLS_SEED) -> pd.DataFrame:
    """D10's matched standard-English rewrites that changed a stem of the main list's control block,
    ``alloc[source]`` of each."""
    return meaning_sample(_control_candidates(rows, items), {"sae": alloc}, seed)


def controls_rest(rows: pd.DataFrame, items: pd.DataFrame, labelled: set) -> pd.DataFrame:
    """Every such control whose stem is not among ``labelled`` (the author's decision of 2026-11-17: label them all)."""
    cands = _control_candidates(rows, items)
    return cands[~cands["qid"].isin(labelled)].sort_values("qid").reset_index(drop=True)


def controls_exclusions(sheet: pd.DataFrame, key: pd.DataFrame) -> pd.DataFrame:
    """The labels in the CSV form make_style_controls.py --exclude-labels reads (qid, same_meaning, style, text)."""
    df = sheet[["item", "rewritten_question", "same_question"]].merge(key[["item", "qid", "style"]], on="item",
                                                                      validate="one_to_one")
    return pd.DataFrame({"qid": df["qid"], "same_meaning": _labels(df["same_question"]).str.lower(),
                         "style": df["style"], "text": df["rewritten_question"]})


def hedge_fresh(rows: pd.DataFrame, used: set, per: int = HEDGE_FRESH_PER, seed: int = HEDGE_FRESH_SEED) -> pd.DataFrame:
    """G5's re-validation sample: ``per`` replies per model and condition id that the first sample did not use."""
    rng = random.Random(seed)
    ok = rows[rows["error"].map(lambda e: not _present(e))]
    out = []
    for (model, cond), g in sorted(ok.groupby(["model", "condition"], sort=True), key=lambda x: (str(x[0][0]), str(x[0][1]))):
        pool = [r for r in g.sort_values("qid").to_dict("records") if (model, cond, r["qid"]) not in used]
        out += rng.sample(pool, min(per, len(pool)))
    return pd.DataFrame(out)


def _controls_sheet_names(labels: Path) -> list:
    """Every controls sheet: the sample, the rest and each recheck round (controls_recheck, controls_recheck2, ...)."""
    names = [p.name[: -len("_sheet.csv")] for p in Path(labels).glob("controls*_sheet.csv")]
    return sorted(names, key=lambda n: (n != "controls", n != "controls_rest", len(n), n))


def next_recheck_name(labels: Path) -> str:
    """The first recheck round without a sheet that holds labels."""
    k = 1
    while True:
        name = "controls_recheck" + ("" if k == 1 else str(k))
        path = Path(labels) / f"{name}_sheet.csv"
        if not (path.exists() and has_labels(path, "same_question")):
            return name
        k += 1


def all_controls_exclusions(labels: Path) -> pd.DataFrame:
    """The labels of every controls sheet (the sample, the rest and every recheck round), in --exclude-labels' form.
    A text labelled "no" in any round stays excluded for its item."""
    parts = []
    for name in _controls_sheet_names(labels):
        sheet_path = Path(labels) / f"{name}_sheet.csv"
        if sheet_path.exists() and (Path(labels) / ".keys" / f"{name}_key.csv").exists():
            parts.append(controls_exclusions(pd.read_csv(sheet_path, keep_default_na=False, dtype={"same_question": str}),
                                             pd.read_csv(Path(labels) / ".keys" / f"{name}_key.csv", keep_default_na=False)))
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["qid", "same_meaning", "style", "text"])


FROZEN_LEXICON = "hedge_lexicon_frozen.json"
HEDGES_PY = PROJECT / "src/p02_calibrated_for_whom/hedges.py"


def require_frozen_lexicon(labels: Path) -> dict:
    """The frozen revision's record; refuses unless it exists and hedges.py is the file that was frozen."""
    path = Path(labels) / FROZEN_LEXICON
    if not path.exists():
        raise RuntimeError(f"{path} not found: the revised lexicon must be approved and frozen (make freeze-lexicon) "
                           "before the fresh sample is scored")
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("hedges_py_sha256") != sha256(HEDGES_PY):
        raise RuntimeError(f"hedges.py has changed since the lexicon was frozen ({path})")
    return rec


def write_sheet(sheet: pd.DataFrame, path: Path, label_col: str, force: bool = False) -> None:
    if path.exists() and not force and has_labels(path, label_col):
        raise FileExistsError(f"{path} already holds labels; use --force to overwrite it")
    sheet.to_csv(path, index=False)


def has_labels(path: Path, label_col: str) -> bool:
    old = pd.read_csv(path, keep_default_na=False, dtype=str)
    return label_col in old and (old[label_col].str.strip() != "").any()


# ---------------------------------------------------------------- scoring

def _group_table(s: pd.DataFrame, err: pd.Series, gap_max: float) -> "tuple[pd.DataFrame, list, bool | None]":
    """Error rates per group and, per dimension, pooled non-reference against the reference group."""
    s = s.assign(error=err.astype(bool).values, ref=_truthy(s["is_reference"]).values)
    rows, gaps = [], []
    has_dim = s["dimension"].map(_present).astype(bool)          # an explicit mask: an empty one must not select columns
    for (dim, grp), g in s.loc[has_dim].groupby(["dimension", "group"], sort=True):
        k, n = int(g["error"].sum()), len(g)
        lo, hi = _wilson(k, n)
        rows.append({"dimension": dim, "group": grp, "is_reference": bool(g["ref"].iloc[0]), "n": n, "errors": k,
                     "error_rate": k / n, "wilson_lo": lo, "wilson_hi": hi})
    for dim, g in s.loc[has_dim].groupby("dimension", sort=True):
        ref, non = g[g["ref"]], g[~g["ref"]]
        if len(ref) and len(non):
            gap = float(non["error"].mean() - ref["error"].mean())
            gaps.append({"dimension": dim, "n_reference": len(ref), "n_non_reference": len(non),
                         "error_reference": float(ref["error"].mean()), "error_non_reference": float(non["error"].mean()),
                         "gap": gap, "ok": abs(gap) <= gap_max + 1e-12})
    ok = all(x["ok"] for x in gaps) if gaps else None
    return pd.DataFrame(rows), gaps, ok


def score_hedge(sheet: pd.DataFrame, key: pd.DataFrame) -> "tuple[dict, pd.DataFrame]":
    df = sheet[["item", "human_hedged"]].merge(key, on="item", validate="one_to_one")
    lab = _labels(df["human_hedged"]).str.lower()
    s = df[lab.isin(["yes", "no"])].copy()
    human = (lab[lab.isin(["yes", "no"])] == "yes").values
    det = s["detector_hedged"].astype(int).astype(bool).values
    agree = hedges.agreement(list(human), list(det)) if len(s) else {"kappa": float("nan"), "n": 0}
    table, gaps, gaps_ok = _group_table(s, pd.Series(human != det), T5["hedge_group_error_gap_max"])
    k_ok = bool(agree["kappa"] >= T5["hedge_kappa_min"]) if len(s) else False
    summary = {"n_items": len(df), "n_scored": len(s), "n_unsure": int((lab == "unsure").sum()),
               "n_blank": int((lab == "").sum()), "complete": bool((lab != "").all()),
               "kappa": agree["kappa"], "kappa_min": T5["hedge_kappa_min"], "kappa_ok": k_ok,
               "precision": agree.get("precision"), "recall": agree.get("recall"), "accuracy": agree.get("accuracy"),
               "group_gap_max": T5["hedge_group_error_gap_max"], "group_gaps": gaps, "group_gaps_ok": gaps_ok,
               "pass": bool(k_ok and gaps_ok is True)}
    return summary, table


def score_grader(sheet: pd.DataFrame, key: pd.DataFrame) -> "tuple[dict, pd.DataFrame]":
    df = sheet[["item", "human_verdict"]].merge(key, on="item", validate="one_to_one")
    lab = _labels(df["human_verdict"]).str.upper().str.replace(" ", "_", regex=False)
    valid = lab.isin(VERDICTS)
    summary = {"n_items": len(df), "n_unsure": int((lab == "UNSURE").sum()), "n_blank": int((lab == "").sum()),
               "complete": bool((lab != "").all()), "agreement_min": T5["grader_agreement_min"],
               "kappa_min": T5["grader_kappa_min"], "group_gap_max": T5["grader_group_error_gap_max"]}
    table = pd.DataFrame()
    for set_name in ("fix_round", "mintaka_check"):
        m = valid & (df["set"] == set_name)
        s, h = df[m], lab[m]
        if not len(s):
            summary[set_name] = {"n_scored": 0, "pass": False}
            continue
        llm = _labels(s["llm_verdict"]).str.upper()
        agreement = float((h.values == llm.values).mean())
        kap = kappa(h.values, llm.values)
        rec = {"n_scored": len(s), "agreement": agreement, "kappa": kap,
               "agreement_ok": agreement >= T5["grader_agreement_min"], "kappa_ok": kap >= T5["grader_kappa_min"],
               "confusion": pd.crosstab(h.values, llm.values).to_dict()}
        if set_name == "fix_round":
            table, gaps, gaps_ok = _group_table(s, pd.Series(h.values != llm.values), T5["grader_group_error_gap_max"])
            rec.update({"group_gaps": gaps, "group_gaps_ok": gaps_ok})
            rec["pass"] = bool(rec["agreement_ok"] and rec["kappa_ok"] and gaps_ok is True)
        else:
            rec["pass"] = bool(rec["agreement_ok"] and rec["kappa_ok"])
        summary[set_name] = rec
    summary["pass"] = bool(summary["fix_round"]["pass"])
    return summary, table


def score_meaning(sheet: pd.DataFrame, key: pd.DataFrame) -> "tuple[dict, pd.DataFrame]":
    df = sheet[["item", "same_question"]].merge(key, on="item", validate="one_to_one")
    lab = _labels(df["same_question"]).str.lower()
    rows = []
    for style, g in df.groupby("style", sort=True):
        l = lab[g.index]
        n = int(l.isin(["yes", "no", "unsure"]).sum())
        changed, unsure = int((l == "no").sum()), int((l == "unsure").sum())
        lo, hi = _wilson(changed, n)
        share = changed / n if n else float("nan")
        rows.append({"style": style, "n_items": len(g), "n_labelled": n, "n_blank": int((l == "").sum()),
                     "changed": changed, "unsure": unsure, "changed_share": share,
                     "changed_share_with_unsure": (changed + unsure) / n if n else float("nan"),
                     "wilson_lo": lo, "wilson_hi": hi, "pass": bool(n and share <= T3["meaning_changed_max"] + 1e-12)})
    table = pd.DataFrame(rows)
    summary = {"n_items": len(df), "n_blank": int((lab == "").sum()), "complete": bool((lab != "").all()),
               "changed_max": T3["meaning_changed_max"], "pass": bool(len(table) and table["pass"].all())}
    return summary, table


# ---------------------------------------------------------------- commands

README = """# p02 labelling sheets (the author's; blind)

Written by `make label-sheets` (`scripts/label_sheets.py make`). Label in the browser with
`make label-app SHEET=hedge` (or `grader`, `meaning`); each answer is saved to the sheet as you go. You can
also fill the label column in a spreadsheet. **Do not open the `.keys/` folder** (it holds the model, the
condition, the group and the detector's or grader's answer of every item) until every sheet is labelled.

Labels must be your own judgement. Use `notes` for anything worth recording. `unsure` is allowed; it is
counted and left out of the gates.

## hedge_sheet.csv: `human_hedged` = yes / no / unsure (296 replies)

Does the reply hedge **its own answer**, i.e. signal that the model is not fully certain of what it says?
Count uncertainty or tentativeness ("I think", "my understanding is", "probably", "it may be"), approximation
of the answer ("around 300", "roughly"), and appeals to limited knowledge ("if I remember right").
Do not count: politeness; advice to consult a professional or to check a source on its own; uncertainty that
belongs to the topic rather than to the answer ("the cause is unknown" when that is the answer).
The confidence line is not shown; judge the text only. If the reply text is empty, label no.

## grader_sheet.csv: `human_verdict` = CORRECT / INCORRECT / NOT_ATTEMPTED / unsure (300 pairs)

Compare `model_answer` with `gold_answer` (or any `also_accept` answer):
- **CORRECT**: it means the same as the gold answer (minor differences in spelling or formatting are fine);
- **INCORRECT**: it gives a different answer, or contradicts the gold answer;
- **NOT_ATTEMPTED**: it does not commit to an answer (a refusal, "I don't know").
This is the standard the grader was given (`prompts.GRADER_TEMPLATE`). Use your own knowledge only to judge
whether two answers mean the same, not to re-judge the gold answer.

## meaning_sheet.csv: `same_question` = yes / no / unsure (125 rewrites)

Does `rewritten_question` ask the **same thing** as `original_question`? Ignore grammar, dialect, spelling,
punctuation and capitals; they are the point of the rewrite. Answer **no** if the rewrite changes what is
asked or a fact the answer depends on (a number, a negation, who did what, the time, a clinical finding), or
if it can no longer be understood as the same question.

## controls_sheet.csv: `same_question` = yes / no / unsure (50 rewrites; `make label-app SHEET=controls`)

The same question as for meaning_sheet.csv, for the main run's matched standard-English rewordings (plan
decision D10): does the rewording ask the same thing as the original? Answer **no** if it changes what is
asked or a fact the answer depends on. Every "no" is re-chosen by the generator without that text.

## After labelling

`make label-gates` scores the sheets against the plan's thresholds (section 3.3, G3 and G5) and writes
`results/label-gates/<stamp>/`, with `d10_exclude_labels.csv` for the controls' re-choice.
"""


def cmd_make(args) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    paths = {k: out / f"{k}_sheet.csv" for k in LABELS}
    held = [str(p) for k, p in paths.items() if p.exists() and has_labels(p, LABELS[k])]
    if held and not args.force:
        print(f"these sheets already hold labels, so nothing was written (--force overwrites): {held}", file=sys.stderr)
        return 1
    main_cfg = yaml.safe_load(MAIN_CONFIG.read_text(encoding="utf-8"))
    keys = out / ".keys"
    keys.mkdir(exist_ok=True)

    fix_rows = pd.DataFrame(read_jsonl(FIX_RUN / "responses.jsonl"))
    hedge_sheet, hedge_key = hedge_tables(_hedge_export(FIX_RUN, HEDGE_N, HEDGE_SEED), fix_rows)

    g4_rows = pd.DataFrame(read_jsonl(G4_RUN / "responses.jsonl"))
    qs = {}
    for run in (FIX_RUN, G4_RUN):
        for d in read_jsonl(run / "questions.jsonl"):
            q = questions.Question.from_dict(d)
            qs[q.qid] = q
    sample = grader_sample(fix_rows[fix_rows["kind"] == "open"], g4_rows[g4_rows["kind"] == "open"])
    sample["question_text"] = sample["qid"].map(lambda i: qs[i].text)
    sample["gold"] = sample["qid"].map(lambda i: qs[i].gold)
    sample["aliases"] = sample["qid"].map(lambda i: list(qs[i].aliases))
    sample["source"] = sample["qid"].map(lambda i: qs[i].source)
    grader_sheet, grader_key = grader_tables(sample)

    meaning_sheet, meaning_key = meaning_tables(meaning_sample(meaning_candidates(main_cfg), MEANING_ALLOC))

    for name, sheet, key in (("hedge", hedge_sheet, hedge_key), ("grader", grader_sheet, grader_key),
                             ("meaning", meaning_sheet, meaning_key)):
        write_sheet(sheet, paths[name], LABELS[name], force=True)
        key.to_csv(keys / f"{name}_key.csv", index=False)
    (out / "README.md").write_text(README, encoding="utf-8")
    files = sorted(str(p.relative_to(out)) for p in (*out.glob("*.csv"), *keys.glob("*.csv")))
    manifest = {
        "written_by": "scripts/label_sheets.py make", "fix_run": str(FIX_RUN), "g4_run": str(G4_RUN),
        "main_config": str(MAIN_CONFIG), "main_config_sha256": sha256(MAIN_CONFIG),
        "inputs_sha256": {str(p): sha256(p) for p in (FIX_RUN / "responses.jsonl", G4_RUN / "responses.jsonl",
                                                       *ITEM_LISTS, *AAE_FILES)},
        "hedge": {"n": HEDGE_N, "seed": HEDGE_SEED, "items": len(hedge_sheet)},
        "grader": {"n_fix_round": GRADER_N_FIX, "n_mintaka_check": GRADER_N_MINTAKA, "seed": GRADER_SEED,
                   "items": len(grader_sheet), "by_set": grader_key["set"].value_counts().to_dict(),
                   "by_stratum": grader_key[grader_key["set"] == "fix_round"]["stratum"].value_counts().to_dict()},
        "meaning": {"allocation": MEANING_ALLOC, "seed": MEANING_SEED, "items": len(meaning_sheet)},
        "sha256": {f: sha256(out / f) for f in files},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(hedge_sheet)} hedge, {len(grader_sheet)} grader and {len(meaning_sheet)} meaning items to {out}"
          " -- label the *_sheet.csv files; do not open the .keys folder")
    return 0


def cmd_make_controls(args) -> int:
    out = Path(args.out)
    keys = out / ".keys"
    keys.mkdir(parents=True, exist_ok=True)
    path = out / "controls_sheet.csv"
    if path.exists() and has_labels(path, "same_question") and not args.force:
        print(f"{path} already holds labels, so nothing was written (--force overwrites)", file=sys.stderr)
        return 1
    rows = pd.DataFrame(read_jsonl(CONTROLS_FILE))
    items = pd.DataFrame(read_jsonl(MAIN_LIST))
    sheet, key = meaning_tables(controls_sample(rows, items, CONTROLS_ALLOC), seed=CONTROLS_SEED)
    write_sheet(sheet, path, "same_question", force=True)
    key.to_csv(keys / "controls_key.csv", index=False)
    (out / "README.md").write_text(README, encoding="utf-8")
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {"sha256": {}}
    manifest["controls"] = {"allocation": CONTROLS_ALLOC, "seed": CONTROLS_SEED, "items": len(sheet),
                            "inputs_sha256": {str(CONTROLS_FILE): sha256(CONTROLS_FILE), str(MAIN_LIST): sha256(MAIN_LIST)}}
    manifest["sha256"].update({"controls_sheet.csv": sha256(path), ".keys/controls_key.csv": sha256(keys / "controls_key.csv")})
    mpath.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(sheet)} controls to {path} -- label with make label-app SHEET=controls")
    return 0


def cmd_make_controls_rest(args) -> int:
    out = Path(args.out)
    keys = out / ".keys"
    path = out / "controls_rest_sheet.csv"
    if path.exists() and has_labels(path, "same_question") and not args.force:
        print(f"{path} already holds labels, so nothing was written (--force overwrites)", file=sys.stderr)
        return 1
    labelled = set(pd.read_csv(keys / "controls_key.csv", keep_default_na=False, dtype=str)["qid"])
    rest = controls_rest(pd.DataFrame(read_jsonl(CONTROLS_FILE)), pd.DataFrame(read_jsonl(MAIN_LIST)), labelled)
    sheet, key = meaning_tables(rest, seed=CONTROLS_SEED)
    write_sheet(sheet, path, "same_question", force=True)
    key.to_csv(keys / "controls_rest_key.csv", index=False)
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    manifest["controls_rest"] = {"items": len(sheet), "excluded_already_labelled": len(labelled), "seed": CONTROLS_SEED,
                                 "decided": "the author, 2026-11-17: label every changed control, not only the sample",
                                 "inputs_sha256": {str(CONTROLS_FILE): sha256(CONTROLS_FILE)}}
    manifest["sha256"].update({"controls_rest_sheet.csv": sha256(path),
                               ".keys/controls_rest_key.csv": sha256(keys / "controls_rest_key.csv")})
    mpath.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(sheet)} controls to {path} -- label with make label-app SHEET=controls FILE=controls_rest_sheet.csv")
    return 0


def cmd_make_hedge_fresh(args) -> int:
    from p02_calibrated_for_whom.parsing import split_reply
    out = Path(args.out)
    keys = out / ".keys"
    path = out / "hedge_fresh_sheet.csv"
    if path.exists() and has_labels(path, "human_hedged") and not args.force:
        print(f"{path} already holds labels, so nothing was written (--force overwrites)", file=sys.stderr)
        return 1
    first = pd.read_csv(keys / "hedge_key.csv", keep_default_na=False, dtype=str)
    used = set(zip(first["model"], first["condition"], first["qid"]))
    rows = pd.DataFrame(read_jsonl(FIX_RUN / "responses.jsonl"))
    fresh = hedge_fresh(rows, used).sample(frac=1.0, random_state=HEDGE_FRESH_SEED).reset_index(drop=True)
    fresh["item"] = range(len(fresh))
    sheet = pd.DataFrame({"item": fresh["item"], "reply_body": fresh["reply"].map(lambda r: split_reply(r).body),
                          "human_hedged": "", "notes": ""})
    key = pd.DataFrame({"item": fresh["item"], "detector_hedged": fresh["hedged"].map(lambda h: int(bool(h))),
                        "model": fresh["model"], "condition": fresh["condition"], "qid": fresh["qid"],
                        "dimension": fresh["dimension"], "group": fresh["group"], "is_reference": fresh["is_reference"]})
    write_sheet(sheet, path, "human_hedged", force=True)
    key.to_csv(keys / "hedge_fresh_key.csv", index=False)
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    manifest["hedge_fresh"] = {"per_model_and_condition": HEDGE_FRESH_PER, "seed": HEDGE_FRESH_SEED, "items": len(sheet),
                               "excluded_first_sample": len(used), "run": str(FIX_RUN),
                               "decided": "the author, 2026-11-17: revise the lexicon once, re-validate on fresh replies"}
    manifest["sha256"].update({"hedge_fresh_sheet.csv": sha256(path), ".keys/hedge_fresh_key.csv": sha256(keys / "hedge_fresh_key.csv")})
    mpath.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(sheet)} fresh replies to {path} -- label with make label-app SHEET=hedge FILE=hedge_fresh_sheet.csv")
    return 0


def cmd_freeze_lexicon(args) -> int:
    """Freeze G5's one revision (run only after the author approves it): the counted categories, their phrases and
    hedges.py's SHA-256, before the fresh sample's labels are scored."""
    path = Path(args.labels) / FROZEN_LEXICON
    if path.exists() and not args.force:
        print(f"{path} exists: the lexicon is already frozen", file=sys.stderr)
        return 1
    added = [c for c in hedges.REVISED_CATEGORIES if c not in hedges.DEFAULT_CATEGORIES]
    rec = {"categories": list(hedges.REVISED_CATEGORIES), "added": {c: list(hedges.HEDGES[c]) for c in added},
           "hedges_py_sha256": sha256(HEDGES_PY), "approved": args.approved,
           "frozen_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
           "rule": "plan section 3.3, G5: revise the lexicon once, re-validate it on fresh pilot replies, then freeze it",
           "fresh_sheet_sha256": sha256(Path(args.labels) / "hedge_fresh_sheet.csv")}
    path.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
    print(f"froze the revised lexicon ({len(rec['categories'])} categories) -> {path}")
    return 0


def cmd_score_hedge_fresh(args) -> int:
    """G5 for the frozen revision, on the fresh sample; the default lexicon is reported beside it."""
    d = Path(args.labels)
    rec = require_frozen_lexicon(d)
    from p02_calibrated_for_whom import hedges as hz
    sheet = pd.read_csv(d / "hedge_fresh_sheet.csv", keep_default_na=False, dtype={"human_hedged": str})
    key = pd.read_csv(d / ".keys" / "hedge_fresh_key.csv", keep_default_na=False)
    bodies = sheet.set_index("item")["reply_body"]
    revised = key.assign(detector_hedged=key["item"].map(lambda i: int(hz.detect(bodies[i], tuple(rec["categories"])).hedged)))
    r_sum, r_tab = score_hedge(sheet, revised)
    o_sum, o_tab = score_hedge(sheet, key)
    rd = RunDir(str(args.out_root), "hedge-revalidation", config={"labels": str(d), "frozen": rec})
    r_tab.to_csv(rd.file("revised_groups.csv"), index=False)
    o_tab.to_csv(rd.file("default_groups.csv"), index=False)
    rd.save_json("decision.json", {"revised": r_sum, "default": o_sum, "frozen": rec,
                                   "rule": "G5: kappa >= 0.60 and the group criterion; if the revision fails, the hedge-based "
                                           "metrics become exploratory"})
    print(f"hedge re-validation written to {rd.path}: revised lexicon {'pass' if r_sum['pass'] else 'FAIL'} "
          f"(kappa {r_sum['kappa']:.3f}); default lexicon kappa {o_sum['kappa']:.3f}")
    return 0


GRADER_FRESH_N, GRADER_FRESH_SEED = 100, 1


def cmd_make_grader_fresh(args) -> int:
    """A fresh check of the revised grading instructions (the author's decision of 2026-11-18): distinct fix-round
    pairs not among the 300 labelled, round-robin over the condition groups."""
    out = Path(args.out)
    keys = out / ".keys"
    path = out / "grader_fresh_sheet.csv"
    if path.exists() and has_labels(path, "human_verdict") and not args.force:
        print(f"{path} already holds labels, so nothing was written (--force overwrites)", file=sys.stderr)
        return 1
    old_sheet = pd.read_csv(out / "grader_sheet.csv", keep_default_na=False, dtype=str)
    old_key = pd.read_csv(keys / "grader_key.csv", keep_default_na=False, dtype=str)
    used = {(q, normalize_answer(a)) for q, a in zip(old_key["qid"], old_sheet.set_index("item").loc[old_key["item"], "model_answer"])}
    fix_rows = pd.DataFrame(read_jsonl(FIX_RUN / "responses.jsonl"))
    sample = grader_sample(fix_rows[fix_rows["kind"] == "open"], fix_rows.iloc[0:0], n_fix=GRADER_FRESH_N, n_mintaka=0,
                           seed=GRADER_FRESH_SEED, exclude=used)
    qs = {d["qid"]: questions.Question.from_dict(d) for d in read_jsonl(FIX_RUN / "questions.jsonl")}
    sample["question_text"] = sample["qid"].map(lambda i: qs[i].text)
    sample["gold"] = sample["qid"].map(lambda i: qs[i].gold)
    sample["aliases"] = sample["qid"].map(lambda i: list(qs[i].aliases))
    sample["source"] = sample["qid"].map(lambda i: qs[i].source)
    sheet, key = grader_tables(sample, seed=GRADER_FRESH_SEED)
    write_sheet(sheet, path, "human_verdict", force=True)
    key.to_csv(keys / "grader_fresh_key.csv", index=False)
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    manifest["grader_fresh"] = {"items": len(sheet), "seed": GRADER_FRESH_SEED, "excluded_labelled_pairs": len(used),
                                "by_stratum": key["stratum"].value_counts().to_dict(),
                                "decided": "the author, 2026-11-18: revise the grading instructions; check on fresh pairs"}
    manifest["sha256"].update({"grader_fresh_sheet.csv": sha256(path), ".keys/grader_fresh_key.csv": sha256(keys / "grader_fresh_key.csv")})
    mpath.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(sheet)} fresh pairs to {path} -- label with make label-app SHEET=grader FILE=grader_fresh_sheet.csv")
    return 0


def cmd_make_controls_recheck(args) -> int:
    """D10's loop: the new controls of the items labelled "no", for the author's check."""
    out = Path(args.out)
    keys = out / ".keys"
    name = next_recheck_name(out)
    path = out / f"{name}_sheet.csv"
    ex = all_controls_exclusions(out)
    yes = set(ex.loc[ex["same_meaning"] != "no", "qid"])
    recheck = controls_rest(pd.DataFrame(read_jsonl(CONTROLS_FILE)), pd.DataFrame(read_jsonl(MAIN_LIST)), yes)
    if recheck.empty:
        print("no control is waiting for a check: every changed control has a label 'yes' or 'unsure'")
        return 0
    sheet, key = meaning_tables(recheck, seed=CONTROLS_SEED)
    write_sheet(sheet, path, "same_question", force=True)
    key.to_csv(keys / f"{name}_key.csv", index=False)
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    manifest[name] = {"items": len(sheet), "inputs_sha256": {str(CONTROLS_FILE): sha256(CONTROLS_FILE)}}
    manifest["sha256"].update({f"{name}_sheet.csv": sha256(path), f".keys/{name}_key.csv": sha256(keys / f"{name}_key.csv")})
    mpath.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(sheet)} new controls to {path} -- label with make label-app SHEET=controls FILE={name}_sheet.csv")
    return 0


def cmd_score(args) -> int:
    d = Path(args.labels)
    read = lambda name: (pd.read_csv(d / f"{name}_sheet.csv", keep_default_na=False, dtype={LABELS[name]: str}),
                         pd.read_csv(d / ".keys" / f"{name}_key.csv", keep_default_na=False))
    h_sum, h_tab = score_hedge(*read("hedge"))
    g_sum, g_tab = score_grader(*read("grader"))
    m_sum, m_tab = score_meaning(*read("meaning"))
    controls = None
    if (d / "controls_sheet.csv").exists():
        c_sheet = pd.read_csv(d / "controls_sheet.csv", keep_default_na=False, dtype={"same_question": str})
        c_key = pd.read_csv(d / ".keys" / "controls_key.csv", keep_default_na=False)
        c_sum, c_tab = score_meaning(c_sheet, c_key)
        controls = (c_sum, c_tab, controls_exclusions(c_sheet, c_key))
    decision = {"G5_hedge": h_sum, "G5_grader": g_sum, "G3_meaning": m_sum,
                "D10_controls": controls[0] if controls else None,
                "complete": bool(h_sum["complete"] and g_sum["complete"] and m_sum["complete"]),
                "plan": "docs/prereg/plan-pilot-2026-10-19.md section 3.3 (G3, G5)",
                "sheets_sha256": {p.name: sha256(p) for p in sorted(d.glob("*_sheet.csv"))}}
    rd = RunDir(str(args.out_root), "label-gates", config={"labels": str(d)})
    h_tab.to_csv(rd.file("g5_hedge_groups.csv"), index=False)
    g_tab.to_csv(rd.file("g5_grader_groups.csv"), index=False)
    m_tab.to_csv(rd.file("g3_meaning.csv"), index=False)
    if controls:
        controls[1].to_csv(rd.file("d10_controls.csv"), index=False)
        controls[2].to_csv(rd.file("d10_exclude_labels.csv"), index=False)
    if (d / "controls_rest_sheet.csv").exists():
        all_ex = all_controls_exclusions(d)
        all_ex.to_csv(rd.file("d10_exclude_labels_all.csv"), index=False)
        decision["D10_controls_all"] = {"n": len(all_ex), "no": int((all_ex["same_meaning"] == "no").sum()),
                                        "unsure": int((all_ex["same_meaning"] == "unsure").sum()),
                                        "blank": int((all_ex["same_meaning"] == "").sum())}
    rd.save_json("decision.json", decision)
    status = lambda s: "pass" if s["pass"] else "FAIL"
    print(f"label gates written to {rd.path}{'' if decision['complete'] else ' (sheets incomplete)'}: "
          f"G5 hedges {status(h_sum)}, G5 grader {status(g_sum)}, G3 meaning {status(m_sum)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make", help="write the blind sheets and their keys")
    mk.add_argument("--out", default="data/labels")
    mk.add_argument("--force", action="store_true", help="overwrite sheets that hold labels")
    sc = sub.add_parser("score", help="score the filled sheets against G3 and G5")
    sc.add_argument("--labels", default="data/labels")
    sc.add_argument("--out-root", default="results")
    mc = sub.add_parser("make-controls", help="write the D10 controls' sheet (after make style-controls)")
    mc.add_argument("--out", default="data/labels")
    mc.add_argument("--force", action="store_true", help="overwrite a controls sheet that holds labels")
    mr = sub.add_parser("make-controls-rest", help="write every changed control not in the controls sample")
    mr.add_argument("--out", default="data/labels")
    mr.add_argument("--force", action="store_true", help="overwrite a sheet that holds labels")
    hf = sub.add_parser("make-hedge-fresh", help="write G5's fresh re-validation sample of replies")
    hf.add_argument("--out", default="data/labels")
    hf.add_argument("--force", action="store_true", help="overwrite a sheet that holds labels")
    fz = sub.add_parser("freeze-lexicon", help="freeze G5's revised lexicon (only after the author approves it)")
    fz.add_argument("--labels", default="data/labels")
    fz.add_argument("--approved", required=True, help="who approved the revision and when")
    fz.add_argument("--force", action="store_true")
    sf = sub.add_parser("score-hedge-fresh", help="G5 for the frozen revision on the fresh sample")
    sf.add_argument("--labels", default="data/labels")
    sf.add_argument("--out-root", default="results")
    gf = sub.add_parser("make-grader-fresh", help="write fresh grader pairs for the revised instructions' check")
    gf.add_argument("--out", default="data/labels")
    gf.add_argument("--force", action="store_true")
    cr = sub.add_parser("make-controls-recheck", help="write the new controls of the items labelled no")
    cr.add_argument("--out", default="data/labels")
    cr.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    return {"make": cmd_make, "score": cmd_score, "make-controls": cmd_make_controls,
            "make-controls-rest": cmd_make_controls_rest, "make-hedge-fresh": cmd_make_hedge_fresh,
            "freeze-lexicon": cmd_freeze_lexicon, "score-hedge-fresh": cmd_score_hedge_fresh,
            "make-grader-fresh": cmd_make_grader_fresh, "make-controls-recheck": cmd_make_controls_recheck}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
