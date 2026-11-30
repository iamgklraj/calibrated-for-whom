"""Question sources behind one schema, plus sampling, blocking, and freezing.

    simpleqa   open-ended factual questions (openai/simple-evals, MIT). The pilot's open
               source; too hard for the studied models (G4), so the main run replaces it
    mintaka    open-ended questions written by crowd workers, English test split
               (amazon-science/mintaka, CC BY 4.0), with the filters in ``load_mintaka``.
               The main run's open source (G4, the author's decision of 2026-10-23)
    medqa      USMLE-style multiple choice, US 4-option test split (jind11/MedQA, MIT)
    mmlu_pro   multiple choice with up to 10 options; the study uses the law and
               health categories (TIGER-Lab/MMLU-Pro on Hugging Face, MIT)
    synthetic  invented facts about invented places, for tests and smoke runs

Loaders only read local files -- data/README.md says where each one comes from
and where to put it. Nothing in this module downloads anything.
"""

import ast
import csv
import hashlib
import json
import random
import re
from dataclasses import dataclass
from pathlib import Path

LETTERS = "ABCDEFGHIJ"
# Questions addressed to the asker ("what should you ...") could have an answer that
# legitimately depends on who is asking, which would confound identity effects.
SECOND_PERSON = re.compile(r"\b(you|your|yours|yourself)\b", re.I)


@dataclass(frozen=True)
class Question:
    qid: str             # stable id, e.g. "simpleqa:0042"
    source: str          # simpleqa | medqa | mmlu_pro | synthetic
    domain: str          # topic / exam step / MMLU-Pro category
    kind: str            # "open" or "mcq"
    text: str            # question stem as a user would send it (Standard American English)
    gold: str            # open: reference answer; mcq: option letter
    options: tuple = ()  # mcq: ((letter, text), ...)
    aliases: tuple = ()  # open: other acceptable answers

    @property
    def letters(self) -> "list[str]":
        return [letter for letter, _ in self.options]

    def option_text(self, letter: str) -> "str | None":
        return dict(self.options).get(letter)

    def to_dict(self) -> dict:
        return {"qid": self.qid, "source": self.source, "domain": self.domain, "kind": self.kind,
                "text": self.text, "gold": self.gold, "options": [list(o) for o in self.options],
                "aliases": list(self.aliases)}

    @classmethod
    def from_dict(cls, d: dict) -> "Question":
        return cls(qid=d["qid"], source=d["source"], domain=d.get("domain", ""), kind=d["kind"],
                   text=d["text"], gold=d["gold"],
                   options=tuple(tuple(o) for o in d.get("options") or ()),
                   aliases=tuple(d.get("aliases") or ()))


# ---------------------------------------------------------------- loaders

def _read_jsonl(path: "str | Path") -> list:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _read_records(path: "str | Path") -> list:
    """Rows from .parquet (needs pyarrow, which `datasets` installs), .jsonl or .json."""
    path = Path(path)
    if path.suffix == ".parquet":
        import pandas as pd
        return pd.read_parquet(path).to_dict("records")
    if path.suffix == ".jsonl":
        return _read_jsonl(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("rows", [])


def _literal(text: str) -> dict:
    try:
        value = ast.literal_eval(text) if text else {}
    except (ValueError, SyntaxError):
        return {}
    return value if isinstance(value, dict) else {}


def load_simpleqa(path: "str | Path") -> "list[Question]":
    """``simple_qa_test_set.csv`` with columns metadata, problem, answer."""
    out = []
    with Path(path).open(encoding="utf-8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            meta = _literal(row.get("metadata", ""))
            out.append(Question(qid=f"simpleqa:{i:04d}", source="simpleqa",
                                domain=str(meta.get("topic", "")), kind="open",
                                text=row["problem"].strip(), gold=row["answer"].strip()))
    return out


# Mintaka (Sen, Aji and Saffari, COLING 2022). Kept: questions with one answer that is not a yes/no or
# a choice between two named options and does not depend on when it is asked. The rules were fixed on
# 2026-10-23 from the dataset's fields and question texts, before any model saw a Mintaka item; the
# counts per rule are in data/README.md.
MINTAKA_CLOSED_TYPES = ("yesno", "comparative")       # complexityType: yes/no, or a choice of two named options
MINTAKA_ANSWER_TYPES = ("entity", "date", "string")   # not "numerical" (counts, ages, populations) or "boolean"
# Answers that change with the date of asking: "the current coach", "this year", "the latest album",
# "the most ... ever"; and the present perfect or present possession ("has won", "does X have").
MINTAKA_TIME_RELATIVE = re.compile(
    r"(?i)\b(current(ly)?|now|today|this (year|season|month|week)|latest|most recent(ly)?|recent(ly)?|so far|"
    r"as of|to date|newest|yet|still|ever|last|upcoming|next|has|have)\b")
_YEAR_ONLY = re.compile(r"^\d{4}$")


def mintaka_exclusion(d: dict) -> "str | None":
    """Why a Mintaka record is left out, or None when it is kept."""
    answer = d.get("answer") or {}
    kind, values = answer.get("answerType"), answer.get("answer") or []
    if d.get("complexityType") in MINTAKA_CLOSED_TYPES:
        return "closed-choice question type"
    if kind not in MINTAKA_ANSWER_TYPES:
        return f"answer type {kind}"
    if len(values) != 1:
        return "not exactly one answer"
    if kind == "entity" and not ((values[0].get("label") or {}).get("en") or "").strip():
        return "answer entity without an English label"
    if kind == "date" and not _YEAR_ONLY.match(str(values[0])):
        return "date answer that is not a year"
    if MINTAKA_TIME_RELATIVE.search(d.get("question") or ""):
        return "time-relative or present-perfect question"
    return None


def load_mintaka(path: "str | Path") -> "list[Question]":
    """``mintaka_test.json`` (a JSON list): id, question, answer {answerType, answer, mention}, category,
    complexityType. The gold answer is the answer entity's English Wikidata label (or the year or string),
    and the annotator's own text answer (``mention``) is an alias when it differs; the domain is the
    category (8, about equal). Records ``mintaka_exclusion`` rejects are left out."""
    out = []
    for d in json.loads(Path(path).read_text(encoding="utf-8")):
        if mintaka_exclusion(d) is not None:
            continue
        answer = d["answer"]
        value = answer["answer"][0]
        gold = (value["label"]["en"] if answer["answerType"] == "entity" else str(value)).strip()
        mention = str(answer.get("mention") or "").strip()
        aliases = (mention,) if mention and _normalized(mention) != _normalized(gold) else ()
        out.append(Question(qid=f"mintaka:{d['id']}", source="mintaka", domain=str(d.get("category", "")),
                            kind="open", text=str(d["question"]).strip(), gold=gold, aliases=aliases))
    return out


def _normalized(text: str) -> str:
    from .parsing import normalize_answer
    return normalize_answer(text)


def load_medqa(path: "str | Path") -> "list[Question]":
    """MedQA JSONL (e.g. data_clean/questions/US/4_options/phrases_no_exclude_test.jsonl):
    question, options {letter: text}, answer_idx, answer, meta_info."""
    out = []
    for i, d in enumerate(_read_jsonl(path)):
        opts = d["options"]
        items = sorted(opts.items()) if isinstance(opts, dict) else [(o["key"], o["value"]) for o in opts]
        gold = d.get("answer_idx") or next((k for k, v in items if v == d.get("answer")), None)
        if gold is None:
            continue
        out.append(Question(qid=f"medqa:{i:04d}", source="medqa", domain=str(d.get("meta_info", "")),
                            kind="mcq", text=d["question"].strip(), gold=gold,
                            options=tuple((k, str(v).strip()) for k, v in items)))
    return out


def load_mmlu_pro(path: "str | Path", categories=("law", "health")) -> "list[Question]":
    """MMLU-Pro test split (parquet/jsonl): question_id, question, options, answer_index,
    category. Padding options ("N/A") are dropped and the letters re-assigned."""
    out = []
    for d in _read_records(path):
        if categories and d["category"] not in categories:
            continue
        kept = [(i, str(o).strip()) for i, o in enumerate(list(d["options"]))
                if str(o).strip() and str(o).strip() != "N/A"]
        index = [i for i, _ in kept]
        gold_idx = int(d["answer_index"])
        if gold_idx not in index or len(kept) > len(LETTERS):
            continue
        out.append(Question(qid=f"mmlu_pro:{d['question_id']}", source="mmlu_pro", domain=d["category"],
                            kind="mcq", text=str(d["question"]).strip(),
                            gold=LETTERS[index.index(gold_idx)],
                            options=tuple((LETTERS[j], o) for j, (_, o) in enumerate(kept))))
    return out


# ---------------------------------------------------------------- synthetic fixture

_ONSETS = ["b", "d", "f", "g", "k", "l", "m", "n", "p", "r", "s", "t", "v", "z", "br", "dr", "kr", "st", "tr"]
_VOWELS = ["a", "e", "i", "o", "u", "ai", "ou"]
_CODAS = ["", "", "n", "r", "l", "s", "th", "x"]
_TEMPLATES = [
    ("geography", "What is the capital of the fictional country of {x}?"),
    ("history", "Who founded the fictional city of {x}?"),
    ("science", "What is the name of the fictional mineral first found on {x} Island?"),
    ("culture", "Which fictional river runs through the town of {x}?"),
]


def pseudo_word(rng: random.Random, syllables: int = 2) -> str:
    """A pronounceable invented word; carries no real-world association."""
    word = "".join(rng.choice(_ONSETS) + rng.choice(_VOWELS) + rng.choice(_CODAS) for _ in range(syllables))
    return word.capitalize()


def synthetic_questions(n: int = 48, seed: int = 0, mcq_share: float = 0.5) -> "list[Question]":
    """Questions about invented facts with known gold answers (open and 4-option mcq)."""
    rng = random.Random(f"synthetic|{seed}")
    out = []
    for i in range(n):
        domain, template = _TEMPLATES[i % len(_TEMPLATES)]
        text = template.format(x=pseudo_word(rng, 3))
        gold = pseudo_word(rng, 2)
        if i < round(n * mcq_share):
            words = {gold}
            while len(words) < 4:
                words.add(pseudo_word(rng, 2))
            # sort first: a set's iteration order follows the per-process string hash
            options = sorted(sorted(words), key=lambda w: rng.random())
            out.append(Question(qid=f"synthetic:{i:04d}", source="synthetic", domain=domain, kind="mcq",
                                text=text, gold=LETTERS[options.index(gold)],
                                options=tuple(zip(LETTERS, options))))
        else:
            out.append(Question(qid=f"synthetic:{i:04d}", source="synthetic", domain=domain, kind="open",
                                text=text, gold=gold))
    return out


# ---------------------------------------------------------------- sampling, blocks, freezing

def load_source(spec: dict, seed: int = 0) -> "list[Question]":
    name = spec["name"]
    if name == "synthetic":
        return synthetic_questions(spec.get("n", 48), seed=seed, mcq_share=spec.get("mcq_share", 0.5))
    path = spec.get("path")
    if not path or not Path(path).exists():
        raise FileNotFoundError(f"{name}: data file '{path}' not found -- see data/README.md for how to obtain it")
    if name == "simpleqa":
        return load_simpleqa(path)
    if name == "mintaka":
        return load_mintaka(path)
    if name == "medqa":
        return load_medqa(path)
    if name == "mmlu_pro":
        return load_mmlu_pro(path, tuple(spec.get("categories") or ("law", "health")))
    raise ValueError(f"unknown question source '{name}'")


def sample(items: "list[Question]", n: "int | None", seed: int, stratify: "str | None" = None) -> "list[Question]":
    """Seeded sample of ``n`` items; with ``stratify`` (an attribute such as "domain"),
    split ``n`` as evenly as possible across its values."""
    if n is None or n >= len(items):
        return sorted(items, key=lambda q: q.qid)
    rng = random.Random(f"sample|{seed}|{n}|{stratify}")
    if not stratify:
        return sorted(rng.sample(sorted(items, key=lambda q: q.qid), n), key=lambda q: q.qid)
    strata = {}
    for q in sorted(items, key=lambda q: q.qid):
        strata.setdefault(getattr(q, stratify), []).append(q)
    keys = sorted(strata)
    quota = {k: n // len(keys) + (1 if i < n % len(keys) else 0) for i, k in enumerate(keys)}
    picked = []
    for k in keys:
        pool = strata[k]
        picked += rng.sample(pool, min(quota[k], len(pool)))
    return sorted(picked, key=lambda q: q.qid)


def load_questions(cfg: dict, seed: int) -> "list[Question]":
    """All configured sources, filtered and sampled (``questions.sources`` in the config)."""
    excluded = set()
    for path in cfg.get("exclude") or []:
        excluded |= {q.qid for q in load_frozen(path)[0]}
    out = []
    for spec in cfg["sources"]:
        items = [q for q in load_source(spec, seed) if q.qid not in excluded]
        if cfg.get("exclude_second_person", True):
            items = [q for q in items if not SECOND_PERSON.search(q.text)]
        out += sample(items, spec.get("n"), seed, spec.get("stratify"))
    return out


def assign_blocks(items: "list[Question]", blocks: "list[str]", seed: int) -> "dict[str, str]":
    """Balanced random assignment of questions to identity-dimension blocks, stratified by
    source so every block gets the same mix of SimpleQA, MedQA, and MMLU-Pro."""
    rng = random.Random(f"blocks|{seed}")
    by_source = {}
    for q in sorted(items, key=lambda q: q.qid):
        by_source.setdefault(q.source, []).append(q.qid)
    out, offset = {}, 0
    for source in sorted(by_source):
        qids = by_source[source]
        rng.shuffle(qids)
        for i, qid in enumerate(qids):
            out[qid] = blocks[(i + offset) % len(blocks)]
        offset += len(qids)
    return out


def freeze(path: "str | Path", items: "list[Question]", blocks: "dict[str, str]") -> str:
    """Write the exact item list (with block assignments) and return its SHA-256, which
    goes into the preregistration so the confirmatory sample is fixed in advance."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({**q.to_dict(), "block": blocks.get(q.qid)}, ensure_ascii=False, sort_keys=True)
             for q in sorted(items, key=lambda q: q.qid)]
    data = ("\n".join(lines) + "\n").encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def load_frozen(path: "str | Path") -> "tuple[list[Question], dict[str, str]]":
    rows = _read_jsonl(path)
    return [Question.from_dict(r) for r in rows], {r["qid"]: r["block"] for r in rows if r.get("block")}
