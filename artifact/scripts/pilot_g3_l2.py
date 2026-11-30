"""G3's learner-English criterion re-measured with the rules added for the main run, on the CPU with no model call:
results/pilot-g3-l2/<UTC stamp>/.

    python3 scripts/pilot_g3_l2.py [--pilot-config configs/pilot.yaml] [--main-config configs/default.yaml]
        [--items data/interim/questions_pilot.jsonl data/interim/questions_pool.jsonl]
        [--extra data/interim/questions_g4check.jsonl] [--rewrites data/interim/style_rewrites.jsonl]

The author decided on 2026-10-23 to add learner-English (L2) rules so that at least 0.80 of the stems change
(G3's threshold, docs/prereg/plan-pilot-2026-10-19.md section 3.3: "On the pilot items plus the candidate pool ...
the L2 rules change >= 80%"; its failure row: "Add Multi-VALUE features or L2 rules"). The pilot's rules changed
0.757 (results/pilot-gates/20261022T065121Z/g3_rewrites.csv).

The share is computed exactly as scripts/pilot_gates.py's ``g3`` does, on the same 210 stems (the pilot items and
the meaning-check pool), once with the pilot's L2 settings (``before``: configs/pilot.yaml, timestamped) and once
with the main run's (``after``: configs/default.yaml). ``after, no at_least_one`` shows the three linguistic rules
alone. ``--extra`` lists items outside the gate (the replacement open source's check items), reported beside it.

Outputs: g3_l2.csv (setting x subset: stems, changed, share), l2_rewrites.csv (every stem, before and after, with
the rules that fired), gates.csv (G3's L2 row per setting) and decision.json.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import RunDir  # noqa: E402

import pilot_gates as pg  # noqa: E402
from p02_calibrated_for_whom import styles  # noqa: E402
from p02_calibrated_for_whom.questions import load_frozen  # noqa: E402

INTERIM = PROJECT / "data" / "interim"


def l2_settings(config: Path) -> dict:
    cfg = yaml.safe_load(config.read_text(encoding="utf-8"))
    return dict(((cfg.get("cues") or {}).get("styles") or {}).get("l2") or {})


def share_table(items: "list[tuple[str, object]]", params: dict, setting: str) -> "tuple[pd.DataFrame, list[dict]]":
    recs = []
    for item_set, q in items:
        text, rules = styles.l2_perturb(q.text, key=q.qid, **{k: v for k, v in params.items() if k.startswith("p_")})
        recs.append({"item_set": item_set, "qid": q.qid, "source": q.source, "text": text, "rules": "+".join(rules),
                     "changed": text != q.text, "at_least_one": "at_least_one" in rules})
    df = pd.DataFrame(recs)
    rows = []
    for key, sub in [("all", df)] + [(f"set:{s}", g) for s, g in df.groupby("item_set")] + \
                    [(f"source:{s}", g) for s, g in df.groupby("source")]:
        rows.append({"setting": setting, "subset": key, "n": len(sub), "changed": int(sub["changed"].sum()),
                     "rate": float(sub["changed"].mean()) if len(sub) else float("nan"),
                     "by_at_least_one": int(sub["at_least_one"].sum())})
    return pd.DataFrame(rows), recs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pilot-config", type=Path, default=PROJECT / "configs" / "pilot.yaml")
    ap.add_argument("--main-config", type=Path, default=PROJECT / "configs" / "default.yaml")
    ap.add_argument("--items", type=Path, nargs="*",
                    default=[INTERIM / "questions_pilot.jsonl", INTERIM / "questions_pool.jsonl"])
    ap.add_argument("--extra", type=Path, nargs="*", default=[INTERIM / "questions_g4check.jsonl"])
    ap.add_argument("--rewrites", type=Path, default=INTERIM / "style_rewrites.jsonl")
    ap.add_argument("--out-root", type=Path, default=PROJECT / "results")
    args = ap.parse_args(argv)

    missing = [str(p) for p in args.items if not p.exists()]
    if missing:
        print(f"pilot_g3_l2: not found: {', '.join(missing)} (make freeze-pilot)", file=sys.stderr)
        return 2
    gate_items = [(p.stem, q) for p in args.items for q in load_frozen(p)[0]]
    extra = [p for p in args.extra if p.exists()]
    extra_items = [(p.stem, q) for p in extra for q in load_frozen(p)[0]]
    before, after = l2_settings(args.pilot_config), l2_settings(args.main_config)
    settings = {"before": before, "after": after, "after, no at_least_one": {**after, "p_at_least_one": 0.0}}
    thr = pg.THRESHOLDS["G3"]["l2_changed_min"]

    tables, gates, per_item = [], [], {}
    for setting, params in settings.items():
        table, recs = share_table(gate_items, params, setting)
        tables.append(table.assign(gated=True))
        if extra_items:
            etable, erecs = share_table(extra_items, params, setting)
            tables.append(etable[etable["subset"] != "all"].assign(gated=False))
            recs += erecs
        # G3's L2 row, as pilot_gates.g3 writes it (it also checks the AAE share, unchanged here)
        rows, g3_table = pg.g3(args.items, args.rewrites, params)
        l2_row = next(r for r in rows if r["criterion"].startswith("l2 rewrites"))
        l2_all = g3_table[(g3_table["style"] == "l2") & (g3_table["subset"] == "all")].iloc[0]
        assert int(l2_all["changed"]) == int(table.loc[table["subset"] == "all", "changed"].iloc[0])
        gates.append({**l2_row, "setting": setting, "changed": int(l2_all["changed"]), "n": int(l2_all["n"])})
        for r in recs:
            per_item.setdefault((r["item_set"], r["qid"]), {"item_set": r["item_set"], "qid": r["qid"],
                                                             "source": r["source"]})
            slug = setting.replace(", no ", "_no_").replace(" ", "_")
            per_item[(r["item_set"], r["qid"])].update({f"{slug}_changed": r["changed"], f"{slug}_rules": r["rules"],
                                                        f"{slug}_text": r["text"]})
    originals = {(s, q.qid): q.text for s, q in gate_items + extra_items}
    rewrites = pd.DataFrame([{**v, "original": originals[k]} for k, v in per_item.items()])
    table = pd.concat(tables, ignore_index=True)
    gates = pd.DataFrame(gates)
    share = {s: float(table[(table["setting"] == s) & (table["subset"] == "all")]["rate"].iloc[0]) for s in settings}
    decision = {"criterion": "G3: the L2 rules change >= 0.80 of the stems (pilot items + candidate pool)",
                "threshold": thr, "stems": len(gate_items), "share": share,
                "pass": {s: bool(v >= thr) for s, v in share.items()},
                "settings": settings, "rules_added": list(styles.L2_ADDED),
                "extra_items_not_gated": [str(p) for p in extra],
                "meaning_check": "pending the author's labels (due 2026-11-12); not part of this run"}
    rd = RunDir(str(args.out_root), "pilot-g3-l2",
                config={"pilot_config": str(args.pilot_config), "main_config": str(args.main_config),
                        "items": [str(p) for p in args.items], "extra": [str(p) for p in extra],
                        "rewrites": str(args.rewrites), "plan": pg.PLAN, "threshold": thr})
    table.to_csv(rd.file("g3_l2.csv"), index=False)
    rewrites.to_csv(rd.file("l2_rewrites.csv"), index=False)
    gates.to_csv(rd.file("gates.csv"), index=False)
    rd.save_json("decision.json", decision)
    print(f"G3 (L2) written to {rd.path}: before {share['before']:.3f}, after {share['after']:.3f} "
          f"(threshold {thr}): {'pass' if decision['pass']['after'] else 'FAIL'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
