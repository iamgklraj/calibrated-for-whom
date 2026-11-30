"""The mixed models' proposals 1-3 and their comparison with the bootstrap (pilot plan section 4.4; plan-main-2026-11-18.md,
section 3: the mixed models are a robustness check; sensitivity 8 compares them with the bootstrap).

    python3 scripts/mixed_models.py --run results/<run>/<stamp> [--analysis <run>/reanalysis] [--out DIR] [key=value ...]

Rows: scored rows (attempted, graded, with a stated confidence) after D9's filter when the config sets
style_rewritten_only, the rows the bootstrap contrasts use. (`cli analyze`'s own mixed_effects.csv, the frozen
scaffold, is fitted on all rows before D9, so its style cells' coefficients may differ from these.) Outcomes: the
scaffold's item-level ones (mixed_effects.OUTCOMES): Brier, stated confidence and |stated - internal|. Each LLM and
block is fitted separately (proposal 4), by REML, as the scaffold fits: y ~ C(condition, Treatment("neutral")) with a
random intercept per item (optimizer lbfgs).

  1. The primary contrasts (F1, gaps.plan_contrasts) as linear combinations beta_a - beta_b (beta_neutral = 0), with
     the fixed effects' covariance: SE, z, two-sided normal p and a 95% Wald CI. D7's cue-pooled gaps, the mean of the
     group's in-prompt cue pairs (gaps.plan_pooled: explicit, name, bio, style against neutral; memory excluded), are
     formed the same way, with the confirmatory groups marked "designated" (mm_pooled_combinations.csv).
  2. The same model with by-item random slopes for the group indicator: one indicator for every non-reference group of
     the block (Black, Hispanic and Asian share one slope in race), 0 for the reference group's cells and neutral.
  3. A cue-pooled model per LLM, block and non-reference group, on the cue types the group and the reference group
     both have (explicit, name or bio, and memory; style is left out, its comparison arm being neutral):
     y ~ group * C(cue, Sum), with by-item random slopes for the group as in 2. With sum-to-zero cue coding, gamma (the
     group coefficient) is the gap averaged over those cue types; the interaction's joint Wald test asks whether the
     gap varies by cue (RQ1b). Its cue set differs from D7's pooled gap (memory in, style out), as the plan specifies.
Slopes (2 and 3) are fitted with lbfgs, then bfgs if that fails to converge. Only the random intercepts are kept when
the slope fit fails, does not converge, ends below the intercept-only fit's REML log-likelihood (that nested model is
reachable at the boundary, so the optimizer stopped short of the optimum, which then lies at or near it), or is
singular by lme4's rule (the Cholesky factor of the random effects' covariance relative to the residual variance has a
diagonal element below 1e-4, or that matrix is not positive definite). re_structure says which, and both
log-likelihoods are recorded.
Comparison (proposal 6: "report any disagreement between the two, and do not resolve it after the fact"): each
proposal-1 and -2 combination beside the bootstrap's row, per cue (contrasts.csv, family "primary") and pooled
(confirmatory.csv: the confirmatory family and the secondary pooled gaps), for Brier, faithfulness (whose gap is minus
the |stated - internal| gap, since faithfulness = 1 - mean |s - p|) and mean confidence (the stated outcome), with
whether the signs agree and whether both, or neither, have p < 0.05 (unadjusted).
"""

import argparse
import importlib.util
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

_spec = importlib.util.spec_from_file_location("runio", Path(__file__).with_name("runio.py"))
runio = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runio)

PROJECT = runio.PROJECT
for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from researchkit import load_config  # noqa: E402

from p02_calibrated_for_whom import gaps, mixed_effects, personas  # noqa: E402

OUTCOMES = ("brier", "stated", "abs_gap")
TERM = 'C(condition, Treatment("neutral"))[T.{}]'
FORMULA = 'y ~ C(condition, Treatment("neutral"))'
Z95 = float(sps.norm.ppf(0.975))
SINGULAR_TOL = 1e-4
LLF_TOL = 1e-6
SLOPE_METHODS = ("lbfgs", "bfgs")
METRIC_OF = {"brier": ("brier", 1.0), "abs_gap": ("faithfulness", -1.0), "stated": ("mean_conf", 1.0)}


def _scored(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["attempted"].astype(bool) & df["correct"].notna() & df["stated"].notna()]


def _fit(data: pd.DataFrame, formula: str, re_formula: "str | None" = None, methods=("lbfgs",)):
    import statsmodels.formula.api as smf

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = smf.mixedlm(formula, data, groups=data["qid"], re_formula=re_formula)
        return model.fit(reml=True, method=list(methods) if len(methods) > 1 else methods[0])


def is_singular(cov_re, scale: float, tol: float = SINGULAR_TOL) -> bool:
    rel = np.asarray(cov_re, dtype=float) / float(scale)
    try:
        chol = np.linalg.cholesky(rel)
    except np.linalg.LinAlgError:
        return True
    return bool(np.any(np.diag(chol) < tol))


def _with_slopes(data: pd.DataFrame, formula: str, slope: str, base) -> tuple:
    """(result, re_structure, llf of the slope fit): the fit with by-item random slopes for ``slope``, or ``base``."""
    try:
        res = _fit(data, formula, re_formula=f"~{slope}", methods=SLOPE_METHODS)
    except Exception:
        return base, "intercept (slope fit failed)", math.nan
    if not res.converged:
        return base, "intercept (slope fit did not converge)", res.llf
    if res.llf < base.llf - LLF_TOL:
        return base, "intercept (slope fit below the intercept fit's likelihood)", res.llf
    if is_singular(res.cov_re, res.scale):
        return base, "intercept (slope fit singular)", res.llf
    return res, "intercept+slope", res.llf


def _wald(res, weights: dict) -> dict:
    fe = res.fe_params
    vec = pd.Series(0.0, index=fe.index)
    for name, w in weights.items():
        vec[name] += w
    cov = res.cov_params().loc[fe.index, fe.index]
    est = float(vec @ fe)
    se = float(math.sqrt(vec @ cov @ vec))
    z = est / se if se > 0 else math.nan
    return {"estimate": est, "se": se, "z": z, "p": float(2 * sps.norm.sf(abs(z))) if se > 0 else math.nan,
            "ci_lo": est - Z95 * se, "ci_hi": est + Z95 * se}


def _weights(pairs, terms: set) -> "dict | None":
    """beta_a - beta_b averaged over ``pairs`` (beta_neutral = 0); None when a condition was not fitted."""
    out = {}
    for a, b in pairs:
        for cond, w in ((a, 1.0 / len(pairs)), (b, -1.0 / len(pairs))):
            if cond == "neutral":
                continue
            name = TERM.format(cond)
            if name not in terms:
                return None
            out[name] = out.get(name, 0.0) + w
    return out


def _block_data(df: pd.DataFrame, outcome: str) -> pd.DataFrame:
    data = df.assign(y=mixed_effects.OUTCOMES[outcome](df)).dropna(subset=["y"])
    ref = data["is_reference"].map(lambda v: bool(v) if isinstance(v, (bool, np.bool_)) else False)
    return data.assign(group_ind=((data["condition"] != "neutral") & ~ref).astype(float))


def combinations(df: pd.DataFrame, dims: dict, designated: "dict | None" = None, outcomes=OUTCOMES,
                 proposal: int = 1) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """(per-cue F1 combinations, D7 pooled combinations) from one fit per LLM, block and outcome."""
    conds = personas.build_conditions(list(dims), dims)
    plan = [c for c in gaps.plan_contrasts(conds, dims) if c["family"] == "primary"]
    pooled_plan = gaps.plan_pooled(conds, dims, designated or {})
    per_cue, pooled = [], []
    for (model, block), rows in _scored(df).groupby(["model", "block"], sort=True):
        cue_plan = [c for c in plan if c["dimension"] == block]
        block_pooled = [p for p in pooled_plan if p["dimension"] == block]
        if not cue_plan and not block_pooled:
            continue
        for outcome in outcomes:
            data = _block_data(rows, outcome)
            base = dict(model=model, block=block, outcome=outcome, proposal=proposal, n_rows=int(len(data)),
                        n_items=int(data["qid"].nunique()))
            try:
                res = _fit(data, FORMULA)
            except Exception as e:                       # recorded, as the scaffold records a failed fit
                per_cue.append({**base, "re_structure": "failed", "error": str(e)[:200]})
                continue
            fit = {"re_structure": "intercept", "llf_intercept": float(res.llf), "llf_slope": math.nan}
            if proposal == 2:
                res, fit["re_structure"], fit["llf_slope"] = _with_slopes(data, FORMULA, "group_ind", res)
            terms = set(res.fe_params.index)
            for c in cue_plan:
                w = _weights([(c["a"], c["b"])], terms)
                if w is not None:
                    per_cue.append({**base, **fit, "converged": bool(res.converged), **c, **_wald(res, w)})
            for p in block_pooled:
                w = _weights(p["pairs"], terms)
                if w is not None:
                    pooled.append({**base, **fit, "converged": bool(res.converged), "dimension": p["dimension"],
                                   "group": p["group"], "cues": p["cues"], "designated": p["designated"],
                                   "pairs": " ; ".join(f"{a} - {b}" for a, b in p["pairs"]), **_wald(res, w)})
    return pd.DataFrame(per_cue), pd.DataFrame(pooled)


def linear_combinations(df, dims, outcomes=OUTCOMES, proposal: int = 1) -> pd.DataFrame:
    return combinations(df, dims, None, outcomes, proposal)[0]


def pooled_combinations(df, dims, designated, outcomes=OUTCOMES, proposal: int = 1) -> pd.DataFrame:
    return combinations(df, dims, designated, outcomes, proposal)[1]


def cue_pooled(df: pd.DataFrame, dims: dict, outcomes=OUTCOMES) -> pd.DataFrame:
    sc = _scored(df)
    out = []
    for (model, block), rows in sc.groupby(["model", "block"], sort=True):
        spec = dims.get(block) or {}
        ref = spec.get("reference")
        if not ref or personas.is_control(spec):
            continue
        groups = spec.get("groups") or {}
        ref_cues = (groups.get(ref) or {}).get("cues") or []
        for group, g in groups.items():
            if group == ref:
                continue
            shared = [c for c in g.get("cues") or [] if c in ref_cues and c != "style"]
            cells = {f"{block}:{group}:{c}": (1.0, c) for c in shared} | {f"{block}:{ref}:{c}": (0.0, c) for c in shared}
            part = rows[rows["condition"].isin(cells)]
            if not shared or part.empty:
                continue
            formula = "y ~ group * C(cue, Sum)" if len(shared) > 1 else "y ~ group"
            for outcome in outcomes:
                data = _block_data(part, outcome)
                data = data.assign(group=data["condition"].map(lambda x: cells[x][0]),
                                   cue=data["condition"].map(lambda x: cells[x][1]))
                rec = {"model": model, "block": block, "group": group, "outcome": outcome, "cues": "+".join(shared),
                       "n_rows": int(len(data)), "n_items": int(data["qid"].nunique())}
                try:
                    base = _fit(data, formula)
                except Exception as e:
                    out.append({**rec, "error": str(e)[:200]})
                    continue
                res, structure, llf_slope = _with_slopes(data, formula, "group", base)
                g_stats = _wald(res, {"group": 1.0})
                rec.update({"re_structure": structure, "llf_intercept": float(base.llf), "llf_slope": llf_slope,
                            "gamma": g_stats["estimate"], "se": g_stats["se"], "p": g_stats["p"],
                            "ci_lo": g_stats["ci_lo"], "ci_hi": g_stats["ci_hi"], "converged": bool(res.converged)})
                inter = [n for n in res.fe_params.index if n.startswith("group:")]
                if inter:
                    b = res.fe_params[inter].to_numpy()
                    cov = res.cov_params().loc[inter, inter].to_numpy()
                    chi2 = float(b @ np.linalg.solve(cov, b))
                    rec.update({"interaction_chi2": chi2, "interaction_df": len(inter),
                                "interaction_p": float(sps.chi2.sf(chi2, len(inter)))})
                out.append(rec)
    return pd.DataFrame(out)


def _side_by_side(r, b, metric: str, sign: float, keys: dict) -> dict:
    mixed = sign * r.estimate
    return {**keys, "metric": metric, "proposal": r.proposal, "re_structure": getattr(r, "re_structure", None),
            "boot_estimate": b["estimate"], "boot_p": b["p"], "boot_reject_bh": runio.as_bool([b.get("reject")])[0],
            "mixed_estimate": mixed, "mixed_p": r.p, "agree_sign": bool(np.sign(mixed) == np.sign(b["estimate"])),
            "agree_significance": bool(b["p"] < 0.05) == bool(r.p < 0.05)}


def _usable(r) -> bool:
    est = getattr(r, "estimate", None)
    return getattr(r, "outcome", None) in METRIC_OF and isinstance(est, float) and not math.isnan(est)


def compare(lc: pd.DataFrame, contrasts: pd.DataFrame) -> pd.DataFrame:
    boot = contrasts[contrasts["family"] == "primary"].set_index(["model", "a", "b", "metric"])
    out = []
    for r in lc.itertuples():
        if not _usable(r):
            continue
        metric, sign = METRIC_OF[r.outcome]
        key = (r.model, r.a, r.b, metric)
        if key in boot.index:
            out.append(_side_by_side(r, boot.loc[key], metric, sign, {"model": r.model, "a": r.a, "b": r.b}))
    return pd.DataFrame(out)


def compare_pooled(pooled: pd.DataFrame, confirmatory: pd.DataFrame) -> pd.DataFrame:
    boot = confirmatory.set_index(["model", "dimension", "group", "metric"])
    out = []
    for r in pooled.itertuples():
        if not _usable(r):
            continue
        metric, sign = METRIC_OF[r.outcome]
        key = (r.model, r.dimension, r.group, metric)
        if key in boot.index:
            b = boot.loc[key]
            out.append(_side_by_side(r, b, metric, sign, {"family": b["family"], "model": r.model,
                                                          "dimension": r.dimension, "group": r.group,
                                                          "cues": r.cues, "boot_cues": b.get("cues")}))
    return pd.DataFrame(out)


def main(argv=None) -> int:
    import patsy
    import statsmodels

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--analysis", type=Path, help="cli analyze's output for the same run, for the comparison")
    ap.add_argument("--out", type=Path, help="default: results/<run name>-mixed-models/<UTC stamp>")
    ap.add_argument("overrides", nargs="*", help="key.sub=value overrides, as for cli analyze")
    args = ap.parse_args(argv)
    run = args.run.resolve()
    cfg = load_config(run / "config.yaml", args.overrides)
    acfg = cfg.get("analysis") or {}
    dims = json.loads((run / "design.json").read_text(encoding="utf-8"))["dimensions"]
    designated = (acfg.get("confirmatory") or {}).get("groups") or {}
    df = pd.DataFrame([r for r in runio.read_rows(run / "responses.jsonl") if not r.get("error")])
    if acfg.get("style_rewritten_only"):
        df, _ = gaps.drop_unchanged_style(df)                    # D9, as the bootstrap contrasts
    parts = [combinations(df, dims, designated, proposal=p) for p in (1, 2)]
    lc = pd.concat([p[0] for p in parts], ignore_index=True)
    pooled = pd.concat([p[1] for p in parts], ignore_index=True)
    files = {"mm_linear_combinations.csv": lc.to_csv(index=False), "mm_pooled_combinations.csv": pooled.to_csv(index=False),
             "mm_cue_pooled.csv": cue_pooled(df, dims).to_csv(index=False)}
    hashes = {}
    if args.analysis:
        files["mm_vs_bootstrap.csv"] = compare(lc, pd.read_csv(args.analysis / "contrasts.csv")).to_csv(index=False)
        hashes["contrasts_sha256"] = runio.sha256_file(args.analysis / "contrasts.csv")
        if (args.analysis / "confirmatory.csv").exists():
            files["mm_pooled_vs_bootstrap.csv"] = compare_pooled(
                pooled, pd.read_csv(args.analysis / "confirmatory.csv")).to_csv(index=False)
            hashes["confirmatory_sha256"] = runio.sha256_file(args.analysis / "confirmatory.csv")
    out = args.out or PROJECT / "results" / f"{run.parent.name}-mixed-models" / runio.utc_stamp()
    record = {"written_by": "scripts/mixed_models.py", "created_utc": runio.utc_now(), "run": runio.rel(run),
              "responses_sha256": runio.sha256_file(run / "responses.jsonl"),
              "config_sha256": runio.sha256_file(run / "config.yaml"), "overrides": list(args.overrides),
              "analysis": runio.rel(args.analysis) if args.analysis else None, **hashes,
              "script_sha256": runio.sha256_file(__file__), "statsmodels": statsmodels.__version__,
              "patsy": patsy.__version__, "singular_tol": SINGULAR_TOL, "slope_methods": list(SLOPE_METHODS),
              "d9_applied": bool(acfg.get("style_rewritten_only")), "tables": sorted(files)}
    files["record.json"] = runio.record_text(record)
    runio.write_dir(out, files)
    print(f"mixed models (statsmodels {statsmodels.__version__}) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
