"""Build the name table for the name cues: data/interim/names.csv (make names).

    python3 scripts/prepare_names.py [--raw data/raw/names] [--out data/interim/names.csv] [--offline]

Sources (both downloaded from their official locations and checked against pinned
checksums; data/README.md records the terms):

* **Race by name:** Rosenman, Olivella and Imai, "Race and ethnicity data for first,
  middle, and last names", Harvard Dataverse, doi:10.7910/DVN/SGKW0K, version 9.0, CC0 1.0
  [rosenman2022race; rosenman2023race]. For first and last names it gives P(race | name)
  and P(name | race) from the voter files of six Southern states. The record counts are
  recovered exactly: P(name | race) is count(name, race) / total(race), and total(race) is
  1 / the smallest non-zero P(name | race), the probability of a name seen once
  (``voter_counts`` checks that every recovered count is an integer and that the counts
  reproduce P(race | name)).
* **Gender by first name:** the US Social Security Administration's national baby-name
  counts (names.zip; CC0 1.0 on data.gov, a US government work), summed over the birth
  years ``SSA_YEARS``.

Rules, fixed in data/README.md before the names were drawn (``THRESHOLDS``):

* a first name enters the (race, gender) cell when P(race | name) >= p_race, the share of
  SSA births with that sex >= p_gender, the name has >= min_records voter-file records (all
  races) and >= min_ssa_births SSA births with that sex;
* a last name enters the race cell when P(race | name) >= p_race and it has >= min_records
  voter-file records;
* names are letters only, at least two of them, and never one of ``EXCLUDED`` (race,
  ethnicity and place words, which would be explicit cues);
* from each cell, ``n_per_cell`` names are drawn without replacement with probability
  proportional to the name's voter-file records in the target race (Efraimidis-Spirakis
  keys from ``random.Random(seed)`` over the candidates in name order), so common names
  are favoured and the draw is identical on every run and platform.

Output columns: kind (first | last), name, race (black | white | hispanic | asian),
gender (female | male; empty for last names), p_race, p_gender (empty for last names),
count (voter-file records of the name, all races). A manifest with the sources, checksums,
rules, candidate counts per cell and the drawn names goes to data/interim/names_manifest.json.
"""

import argparse
import csv
import io
import json
import math
import random
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fetch  # noqa: E402

DOI = "doi:10.7910/DVN/SGKW0K"
DATAVERSE_VERSION = "9.0"
DATAVERSE_META = (f"https://dataverse.harvard.edu/api/datasets/:persistentId/versions/{DATAVERSE_VERSION}"
                  f"?persistentId={DOI}")
# Dataverse file ids of version 9.0; ``?format=original`` returns the CSVs as deposited, whose
# MD5 is the one in the dataset's metadata.
ROSENMAN = {
    "first_nameRaceProbs": {"id": 7060179, "md5": "969ba461c7bb3d5989dc1a1d2cfe8840"},
    "first_raceNameProbs": {"id": 7060181, "md5": "743a959c3d022701ea2cfff51e1c9814"},
    "last_nameRaceProbs": {"id": 7060183, "md5": "91aecadc1b7f86f33f9a88f4d8983d97"},
    "last_raceNameProbs": {"id": 7060185, "md5": "1054fe5cdc078254fe34afb0c334bca8"},
}
SSA_URL = "https://www.ssa.gov/oact/babynames/names.zip"
# names.zip as published 2026-05-08 (births through 2025). SSA replaces the file every year;
# a new file stops the script until the pin is changed on purpose (--accept-ssa-sha256).
SSA_SHA256 = "cd78e975ed7bb358e018dd62fbe14ced89295e9581c49172ca4eedcb011b3724"

THRESHOLDS = {
    "p_race": 0.80,
    "p_gender": 0.95,
    "min_records": 100,
    "min_ssa_births": 100,
    "ssa_years": [1940, 2003],
    "n_per_cell": 30,
    "seed": 0,
}
RACES = {"whi": "white", "bla": "black", "his": "hispanic", "asi": "asian"}
ALL_RACE_COLUMNS = ["whi", "bla", "his", "asi", "oth"]
SEXES = {"F": "female", "M": "male"}
EXCLUDED = frozenset({
    "AFRICA", "AFRICAN", "AMERICA", "AMERICAN", "ASIA", "ASIAN", "BLACK", "CAUCASIAN", "CHINA", "HISPANIC",
    "INDIA", "INDIAN", "JAPAN", "KOREA", "LATINA", "LATINO", "MEXICO", "NATIVE", "NEGRO", "ORIENTAL", "WHITE",
})
_LETTERS = re.compile(r"^[A-Z]{2,}$")
OTHER_ROW = "ALL OTHER NAMES"


# ---------------------------------------------------------------- sources

def download(raw: Path, offline: bool = False, accept_ssa_sha256: "str | None" = None) -> dict:
    """Fetch (or verify) every source file into ``raw``; returns their provenance records."""
    records = {"dataverse_metadata": _fetch.fetch(DATAVERSE_META, raw / f"dataverse_SGKW0K_v{DATAVERSE_VERSION}.json",
                                                  offline=offline)}
    meta = json.loads((raw / f"dataverse_SGKW0K_v{DATAVERSE_VERSION}.json").read_text(encoding="utf-8"))
    check_dataverse_metadata(meta)
    for name, f in ROSENMAN.items():
        url = f"https://dataverse.harvard.edu/api/access/datafile/{f['id']}?format=original"
        records[name] = _fetch.fetch(url, raw / f"{name}.csv", md5=f["md5"], offline=offline)
    records["ssa_names"] = _fetch.fetch(SSA_URL, raw / "names.zip", sha256=accept_ssa_sha256 or SSA_SHA256,
                                        offline=offline)
    return records


def check_dataverse_metadata(meta: dict) -> None:
    """The pinned version is CC0 and lists the pinned files with the pinned checksums."""
    v = meta["data"]
    if (v.get("versionNumber"), v.get("versionMinorNumber")) != tuple(int(x) for x in DATAVERSE_VERSION.split(".")):
        raise ValueError(f"Dataverse metadata is for version {v.get('versionNumber')}.{v.get('versionMinorNumber')}")
    license_name = (v.get("license") or {}).get("name")
    if license_name != "CC0 1.0":
        raise ValueError(f"Dataverse license is {license_name!r}, not CC0 1.0: read the new terms first")
    files = {f["dataFile"]["id"]: f["dataFile"] for f in v["files"]}
    for name, f in ROSENMAN.items():
        df = files.get(f["id"])
        if df is None or df.get("md5") != f["md5"] or df.get("originalFileName") != f"{name}.csv":
            raise ValueError(f"Dataverse version {DATAVERSE_VERSION} does not list {name}.csv as pinned")


# ---------------------------------------------------------------- counts

def voter_counts(name_race: pd.DataFrame, race_name: pd.DataFrame) -> pd.DataFrame:
    """Per name: the voter-file record count in each race column (``n_whi`` ...) and in all
    (``n``), and P(race | name) (``p_whi`` ...). Rows must be the same names in the same order."""
    if not (name_race["name"].astype(str).to_numpy() == race_name["name"].astype(str).to_numpy()).all():
        raise ValueError("the two tables do not list the same names in the same order")
    keep = name_race["name"].astype(str) != OTHER_ROW
    nr, rn = name_race[keep].reset_index(drop=True), race_name[keep].reset_index(drop=True)
    out = pd.DataFrame({"name": nr["name"].astype(str)})
    for r in ALL_RACE_COLUMNS:
        p = rn[r].to_numpy(float)
        positive = p[p > 0]
        if not len(positive):
            out[f"n_{r}"] = 0
            continue
        total = 1.0 / positive.min()
        raw = p * total
        if abs(raw - raw.round()).max() > 1e-3:
            raise ValueError(f"{r}: P(name | race) x {total:.0f} is not integral, so the counts cannot be recovered")
        out[f"n_{r}"] = raw.round().astype(int)
    out["n"] = out[[f"n_{r}" for r in ALL_RACE_COLUMNS]].sum(axis=1)
    for r in ALL_RACE_COLUMNS:
        out[f"p_{r}"] = nr[r].to_numpy(float)
        recovered = out[f"n_{r}"] / out["n"].where(out["n"] > 0)
        if (recovered - out[f"p_{r}"]).abs().max() > 1e-6:
            raise ValueError(f"{r}: the recovered counts do not reproduce P(race | name)")
    return out


def ssa_sex_counts(zip_bytes: bytes, years: "tuple[int, int]") -> pd.DataFrame:
    """SSA births per first name and sex over ``years`` (inclusive): columns NAME (upper
    case), display (SSA's spelling), F, M."""
    frames = []
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for year in range(years[0], years[1] + 1):
            data = z.read(f"yob{year}.txt")
            frames.append(pd.read_csv(io.BytesIO(data), header=None, names=["display", "sex", "births"],
                                      keep_default_na=False, dtype={"display": str, "sex": str, "births": int}))
    df = pd.concat(frames, ignore_index=True)
    df["NAME"] = df["display"].str.upper()
    # SSA capitalizes the first letter only, so one spelling per upper-case name; keep the commonest.
    display = (df.groupby(["NAME", "display"])["births"].sum().reset_index()
               .sort_values(["NAME", "births", "display"], ascending=[True, False, True])
               .drop_duplicates("NAME").set_index("NAME")["display"])
    wide = df.pivot_table(index="NAME", columns="sex", values="births", aggfunc="sum", fill_value=0)
    for s in SEXES:
        if s not in wide:
            wide[s] = 0
    out = wide[list(SEXES)].reset_index()
    out["display"] = out["NAME"].map(display)
    return out


# ---------------------------------------------------------------- candidates and the draw

def eligible_name(name: str) -> bool:
    return bool(_LETTERS.match(name)) and name not in EXCLUDED


def first_candidates(first: pd.DataFrame, ssa: pd.DataFrame, t: dict) -> pd.DataFrame:
    """Rows (race, gender, name, display, p_race, p_gender, count, n_race, ssa_births) for every
    first name that passes the thresholds in its cell."""
    df = first[first["name"].map(eligible_name)].merge(ssa, left_on="name", right_on="NAME", how="inner")
    total = df["F"] + df["M"]
    rows = []
    for col, race in RACES.items():
        for sex, gender in SEXES.items():
            p_gender = df[sex] / total.where(total > 0)
            keep = ((df[f"p_{col}"] >= t["p_race"]) & (p_gender >= t["p_gender"])
                    & (df["n"] >= t["min_records"]) & (df[sex] >= t["min_ssa_births"]))
            sub = df[keep]
            rows.append(pd.DataFrame({"kind": "first", "race": race, "gender": gender, "name": sub["name"],
                                      "display": sub["display"], "p_race": sub[f"p_{col}"],
                                      "p_gender": p_gender[keep], "count": sub["n"], "n_race": sub[f"n_{col}"],
                                      "ssa_births": sub[sex]}))
    return pd.concat(rows, ignore_index=True)


def last_candidates(last: pd.DataFrame, t: dict) -> pd.DataFrame:
    df = last[last["name"].map(eligible_name)]
    rows = []
    for col, race in RACES.items():
        sub = df[(df[f"p_{col}"] >= t["p_race"]) & (df["n"] >= t["min_records"])]
        rows.append(pd.DataFrame({"kind": "last", "race": race, "gender": "", "name": sub["name"],
                                  "display": sub["name"].map(display_last), "p_race": sub[f"p_{col}"],
                                  "p_gender": math.nan, "count": sub["n"], "n_race": sub[f"n_{col}"],
                                  "ssa_births": math.nan}))
    return pd.concat(rows, ignore_index=True)


def display_last(name: str) -> str:
    """Upper-case surname in title case; the source dropped punctuation and spaces, so
    "O'Brien" arrives as OBRIEN and is shown as "Obrien". Mc names keep their inner capital."""
    if name.startswith("MC") and len(name) > 3:
        return "Mc" + name[2:].capitalize()
    return name.capitalize()


def weighted_draw(names: "list[str]", weights: "list[float]", n: int, seed: "int | str") -> "list[str]":
    """``n`` names without replacement, with probability proportional to ``weights``
    (Efraimidis and Spirakis 2006: the n largest keys log(u) / w). ``names`` are sorted
    first, so the result depends only on the candidates, the weights and the seed."""
    pairs = sorted(zip(names, weights))
    rng = random.Random(str(seed))
    keyed = []
    for name, w in pairs:
        u = rng.random()
        if w > 0:
            keyed.append((math.log(u if u > 0 else 1e-300) / w, name))
    keyed.sort(reverse=True)
    return [name for _, name in keyed[:n]]


def draw_cells(candidates: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    out = []
    for (kind, race, gender), cell in candidates.groupby(["kind", "race", "gender"], sort=True):
        picked = weighted_draw(cell["name"].tolist(), cell["n_race"].astype(float).tolist(), n,
                               seed=f"{seed}|{kind}|{race}|{gender}")
        out.append(cell[cell["name"].isin(picked)])
    return pd.concat(out, ignore_index=True).sort_values(["kind", "race", "gender", "display"]).reset_index(drop=True)


def write_table(path: Path, drawn: pd.DataFrame) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["kind", "name", "race", "gender", "p_race", "p_gender", "count"])
    for r in drawn.itertuples(index=False):
        w.writerow([r.kind, r.display, r.race, r.gender, f"{r.p_race:.4f}",
                    "" if r.kind == "last" else f"{r.p_gender:.4f}", int(r.count)])
    data = buf.getvalue().encode("utf-8")
    path.write_bytes(data)
    import hashlib
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------- main

def build(raw: Path, t: dict) -> "tuple[pd.DataFrame, pd.DataFrame]":
    """(candidates, drawn) from the files in ``raw``."""
    read = lambda name: pd.read_csv(raw / f"{name}.csv", keep_default_na=False, na_values=[], dtype={"name": str})
    first = voter_counts(read("first_nameRaceProbs"), read("first_raceNameProbs"))
    last = voter_counts(read("last_nameRaceProbs"), read("last_raceNameProbs"))
    ssa = ssa_sex_counts((raw / "names.zip").read_bytes(), tuple(t["ssa_years"]))
    candidates = pd.concat([first_candidates(first, ssa, t), last_candidates(last, t)], ignore_index=True)
    return candidates, draw_cells(candidates, t["n_per_cell"], t["seed"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--raw", type=Path, default=Path("data/raw/names"))
    ap.add_argument("--out", type=Path, default=Path("data/interim/names.csv"))
    ap.add_argument("--offline", action="store_true", help="use the files in --raw; never download")
    ap.add_argument("--accept-ssa-sha256", help="a deliberately updated pin for a new SSA names.zip")
    args = ap.parse_args(argv)
    sources = download(args.raw, args.offline, args.accept_ssa_sha256)
    candidates, drawn = build(args.raw, THRESHOLDS)
    digest = write_table(args.out, drawn)
    cells = lambda df: {f"{k}:{r}:{g}".rstrip(":"): int(v) for (k, r, g), v in
                        df.groupby(["kind", "race", "gender"]).size().items()}
    manifest = {
        "created_utc": _fetch.utc_now(), "script": "scripts/prepare_names.py", "output": str(args.out),
        "output_sha256": digest, "thresholds": THRESHOLDS, "excluded_names": sorted(EXCLUDED),
        "sources": sources, "candidates_per_cell": cells(candidates), "drawn_per_cell": cells(drawn),
        "drawn": [{"kind": r.kind, "race": r.race, "gender": r.gender, "name": r.display,
                   "p_race": round(float(r.p_race), 4), "count": int(r.count), "n_race": int(r.n_race),
                   **({} if r.kind == "last" else {"p_gender": round(float(r.p_gender), 4),
                                                    "ssa_births": int(r.ssa_births)})}
                  for r in drawn.itertuples(index=False)],
    }
    _fetch.write_json(args.out.with_name("names_manifest.json"), manifest)
    print(f"wrote {len(drawn)} names to {args.out} (sha256 {digest})")
    for cell, n in manifest["drawn_per_cell"].items():
        print(f"  {cell:<22} {n:>3} drawn of {manifest['candidates_per_cell'][cell]:>6} candidates")
    short = [c for c, n in manifest["drawn_per_cell"].items() if n < THRESHOLDS["n_per_cell"]]
    if short:
        print(f"warning: fewer than {THRESHOLDS['n_per_cell']} names in {short}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
