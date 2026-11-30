"""The data scripts' pure functions, offline: scripts/_fetch.py, fetch_questions.py,
prepare_names.py and rewrite_styles.py. Nothing here downloads anything."""

import io
import json
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import _fetch  # noqa: E402
import fetch_questions  # noqa: E402
import prepare_names  # noqa: E402
import rewrite_styles  # noqa: E402

# ---------------------------------------------------------------- _fetch and fetch_questions


def test_check_and_offline_fetch(tmp_path):
    f = tmp_path / "a.txt"
    f.write_bytes(b"abc")
    sha = _fetch.digests(f)["sha256"]
    assert _fetch.fetch("https://example.invalid/a", f, sha256=sha, offline=True)["downloaded"] is False
    with pytest.raises(_fetch.ChecksumError):
        _fetch.fetch("https://example.invalid/a", f, sha256="0" * 64, offline=True)
    with pytest.raises(FileNotFoundError, match="offline"):
        _fetch.fetch("https://example.invalid/b", tmp_path / "b.txt", offline=True)


def test_extract_member_writes_only_the_named_member(tmp_path):
    zpath = tmp_path / "d.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr("data_clean/x/test.jsonl", "{}\n")
        z.writestr("data_clean/x/other.jsonl", "{}\n")
    dest = tmp_path / "out" / "test.jsonl"
    (tmp_path / "probe").write_bytes(b"{}\n")
    sha = _fetch.digests(tmp_path / "probe")["sha256"]
    rec = fetch_questions.extract_member(zpath, "data_clean/x/test.jsonl", dest, sha)
    assert rec["extracted"] and dest.read_bytes() == b"{}\n"
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["test.jsonl"]
    assert fetch_questions.extract_member(zpath, "data_clean/x/test.jsonl", dest, sha)["extracted"] is False
    with pytest.raises(_fetch.ChecksumError):
        fetch_questions.extract_member(zpath, "data_clean/x/other.jsonl", tmp_path / "o.jsonl", "0" * 64)
    assert not (tmp_path / "o.jsonl").exists() and not (tmp_path / "o.jsonl.part").exists()


def test_question_sources_are_pinned():
    for name, src in fetch_questions.SOURCES.items():
        assert re.fullmatch(r"[0-9a-f]{64}", src["sha256"]) and src["license"].startswith(("MIT", "CC BY 4.0")), name
        assert src["url"].startswith("https://")
    assert fetch_questions.MMLU_PRO_REVISION in fetch_questions.SOURCES["mmlu_pro"]["url"]
    # Mintaka (G4's replacement open source, 2026-10-23): the English test split at a pinned commit, CC BY 4.0
    mintaka = fetch_questions.SOURCES["mintaka"]
    assert re.fullmatch(r"[0-9a-f]{40}", fetch_questions.MINTAKA_COMMIT) and fetch_questions.MINTAKA_COMMIT in mintaka["url"]
    assert mintaka["license"].startswith("CC BY 4.0") and mintaka["path"] == "mintaka/mintaka_test.json"


# ---------------------------------------------------------------- prepare_names

RACES = ["whi", "bla", "his", "asi", "oth"]


def _rosenman(counts: "dict[str, list[int]]") -> "tuple[pd.DataFrame, pd.DataFrame]":
    """The two published tables (P(race | name), P(name | race)) built from record counts, plus
    the ALL OTHER NAMES row; the totals include 7 records of rarer names in every race."""
    df = pd.DataFrame(counts, index=RACES).T
    totals = df.sum() + 7
    name_race = (df.div(df.sum(axis=1), axis=0)).reset_index().rename(columns={"index": "name"})
    race_name = (df / totals).reset_index().rename(columns={"index": "name"})
    other = {"name": prepare_names.OTHER_ROW, **{r: 0.1 for r in RACES}}
    return (pd.concat([name_race, pd.DataFrame([other])], ignore_index=True),
            pd.concat([race_name, pd.DataFrame([other])], ignore_index=True))


def test_voter_counts_recovers_the_record_counts():
    counts = {"ANNA": [90, 5, 3, 1, 1], "JAMAL": [2, 120, 1, 1, 1], "JOSE": [3, 1, 60, 1, 1], "WEI": [1, 1, 1, 40, 1]}
    nr, rn = _rosenman(counts)          # every race has a name seen once, as in the real tables
    out = prepare_names.voter_counts(nr, rn).set_index("name")
    assert prepare_names.OTHER_ROW not in out.index
    for name, c in counts.items():
        assert [int(out.loc[name, f"n_{r}"]) for r in RACES] == c and out.loc[name, "n"] == sum(c)
    bad = rn.copy()
    bad.loc[0, "whi"] *= 1.5001
    with pytest.raises(ValueError):
        prepare_names.voter_counts(nr, bad)


def _ssa_zip(years: "dict[int, list[tuple]]") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for year, rows in years.items():
            z.writestr(f"yob{year}.txt", "".join(f"{n},{s},{c}\n" for n, s, c in rows))
    return buf.getvalue()


def test_ssa_sex_counts_sums_the_chosen_years():
    data = _ssa_zip({1999: [("Anna", "F", 50), ("Jordan", "F", 10), ("Jordan", "M", 30)],
                     2000: [("Anna", "F", 70), ("Anna", "M", 1)], 2001: [("Anna", "F", 999)]})
    out = prepare_names.ssa_sex_counts(data, (1999, 2000)).set_index("NAME")
    assert (out.loc["ANNA", "F"], out.loc["ANNA", "M"], out.loc["ANNA", "display"]) == (120, 1, "Anna")
    assert (out.loc["JORDAN", "F"], out.loc["JORDAN", "M"]) == (10, 30)


def test_candidates_apply_the_thresholds_inclusively():
    t = {**prepare_names.THRESHOLDS, "p_race": 0.8, "p_gender": 0.95, "min_records": 100, "min_ssa_births": 100}
    first = pd.DataFrame([
        {"name": "ANNA", "n": 100, **{f"p_{r}": v for r, v in zip(RACES, (0.8, 0.1, 0.05, 0.03, 0.02))},
         **{f"n_{r}": v for r, v in zip(RACES, (80, 10, 5, 3, 2))}},
        {"name": "BETH", "n": 99, **{f"p_{r}": v for r, v in zip(RACES, (0.9, 0.1, 0, 0, 0))},
         **{f"n_{r}": v for r, v in zip(RACES, (89, 10, 0, 0, 0))}},
        {"name": "ASIA", "n": 500, **{f"p_{r}": v for r, v in zip(RACES, (0.1, 0.85, 0, 0.05, 0))},
         **{f"n_{r}": v for r, v in zip(RACES, (50, 425, 0, 25, 0))}},
    ])
    ssa = pd.DataFrame([{"NAME": "ANNA", "display": "Anna", "F": 950, "M": 50},
                        {"NAME": "BETH", "display": "Beth", "F": 1000, "M": 0},
                        {"NAME": "ASIA", "display": "Asia", "F": 1000, "M": 0}])
    c = prepare_names.first_candidates(first, ssa, t)
    assert c[["race", "gender", "name"]].values.tolist() == [["white", "female", "ANNA"]]   # BETH: 99 records; ASIA: excluded word
    assert prepare_names.eligible_name("LI") and not prepare_names.eligible_name("A") and not prepare_names.eligible_name("O3")


def test_weighted_draw_is_deterministic_and_favours_common_names():
    names, weights = [f"N{i:02d}" for i in range(40)], [100.0] + [1.0] * 38 + [0.0]
    a = prepare_names.weighted_draw(names, weights, 10, seed="s")
    assert a == prepare_names.weighted_draw(list(reversed(names)), list(reversed(weights)), 10, seed="s")
    assert len(set(a)) == 10 and "N39" not in a
    hits = sum("N00" in prepare_names.weighted_draw(names, weights, 3, seed=i) for i in range(200))
    assert hits > 180
    assert len(prepare_names.weighted_draw(names[:5], weights[:5], 10, seed=0)) == 5


def test_display_last():
    assert [prepare_names.display_last(n) for n in ("MCDONALD", "SMITH", "OBRIEN", "MCA")] == [
        "McDonald", "Smith", "Obrien", "Mca"]


def test_data_readme_states_the_thresholds_the_script_uses():
    readme = (SCRIPTS.parent / "data" / "README.md").read_text(encoding="utf-8")
    (line,) = [x for x in readme.splitlines() if x.startswith("name-table rules:")]
    t = prepare_names.THRESHOLDS
    expected = (f"name-table rules: p_race>={t['p_race']:.2f} p_gender>={t['p_gender']:.2f} "
                f"min_records={t['min_records']} min_ssa_births={t['min_ssa_births']} "
                f"ssa_years={t['ssa_years'][0]}-{t['ssa_years'][1]} n_per_cell={t['n_per_cell']} seed={t['seed']}")
    assert line == expected


# ---------------------------------------------------------------- rewrite_styles


class _Sentences:
    """A spaCy-like sentence splitter on '. ' boundaries."""

    def __call__(self, text):
        class Span:
            def __init__(self, a, b):
                self.start_char, self.end_char = a, b

        spans, start = [], 0
        for m in re.finditer(r"(?<=\.) ", text):
            spans.append(Span(start, m.start()))
            start = m.end()
        spans.append(Span(start, len(text)))
        return type("Doc", (), {"sents": spans})()


class FakeDialect:
    """Rewrites "is" to "be" and fails on any sentence containing "BOOM"."""

    def __init__(self):
        self.nlp, self.executed_rules, self.calls = _Sentences(), {}, []

    def transform(self, s):
        self.calls.append(s)
        if "BOOM" in s:
            raise AssertionError("Spacy and Stanza sentence mismatch.")
        self.executed_rules = {(0, 1): {"type": "copula"}} if " is " in f" {s} " else {(0, 1): {"type": "noop"}}
        return re.sub(r"\bis\b", "be", s)


def test_rewrite_stem_works_sentence_by_sentence_and_keeps_the_layout():
    text = "It is red. It was blue.\n\nLab:\n  Hb  10 g/dL. BOOM is here."
    d = FakeDialect()
    out = rewrite_styles.rewrite_stem(text, d, key="0|aae|q1")
    assert out["text"] == "It be red. It was blue.\n\nLab:\n  Hb  10 g/dL. BOOM is here."
    assert out["changed"] and out["rules"] == ["copula"] and set(out["features_executed"]) == {"copula", "noop"}
    assert len(out["errors"]) == 1 and "sentence mismatch" in out["errors"][0]
    assert "It is red." in d.calls and "It was blue." in d.calls          # one call per sentence
    same = rewrite_styles.rewrite_stem("It was red.", FakeDialect(), key="k")
    assert (same["text"], same["changed"], same["rules"]) == ("It was red.", False, [])


def test_rewrite_run_resumes_and_refuses_a_changed_stem(tmp_path):
    items = [{"qid": "q1", "text": "It is red.", "source": "s", "file": "f"},
             {"qid": "q2", "text": "It was red.", "source": "s", "file": "f"}]
    out = tmp_path / "rw.jsonl"
    made = []

    def make(cls):
        made.append(cls)
        return FakeDialect()

    rows = rewrite_styles.run(items, out, [("aae", "Fake")], 0, make, "0.3", log=lambda m: None)
    assert [r["changed"] for r in rows] == [True, False] and rows[0]["source_sha256"] == rewrite_styles.stem_sha("It is red.")
    assert {"qid", "style", "text", "rules"} <= set(rows[0])
    rewrite_styles.run(items, out, [("aae", "Fake")], 0, make, "0.3", log=lambda m: None)
    assert made == ["Fake"] and len(out.read_text().splitlines()) == 2     # nothing redone
    with pytest.raises(SystemExit, match="changed"):
        rewrite_styles.run([{**items[0], "text": "It is blue."}], out, [("aae", "Fake")], 0, make, "0.3",
                           log=lambda m: None)
    summary = rewrite_styles.summarize(rows, items)
    assert summary["aae|all"] == {"n": 2, "changed": 1, "errors": 0, "changed_share": 0.5}


def test_read_items_keeps_the_first_occurrence_and_filters_blocks(tmp_path):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    a.write_text(json.dumps({"qid": "q1", "text": "x", "block": "race"}) + "\n" +
                 json.dumps({"qid": "q2", "text": "y", "block": "gender"}) + "\n")
    b.write_text(json.dumps({"qid": "q1", "text": "changed", "block": "race"}) + "\n")
    assert [i["text"] for i in rewrite_styles.read_items([a, b])] == ["x", "y"]
    assert [i["qid"] for i in rewrite_styles.read_items([a, b], blocks=["race"])] == ["q1"]
