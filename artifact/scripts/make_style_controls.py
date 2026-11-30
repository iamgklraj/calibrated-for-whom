"""D10's matched standard-English rewrites of the question stems (make style-controls, GPU):
data/interim/style_controls.jsonl.

    python3 scripts/make_style_controls.py data/interim/questions_pilot.jsonl data/interim/questions_pool.jsonl
    python3 scripts/make_style_controls.py data/interim/questions_main.jsonl --blocks control \\
        [--rewrites data/interim/style_rewrites.jsonl] [--match aae] [--style sae] [--out <jsonl>] \\
        [--model ollama:olmo2:7b] [--cache .cache/p02/llm.sqlite] [--seeds 8] [--no-paraphrases] \\
        [--feature-check position|anywhere|off] [--exclude-labels <csv>] [--limit N] [--estimate | --check]

Plan decision D10: a meaning-preserving standard-English rewrite matched to the style edits. The run
shows it as condition control:sae:style, which is compared with neutral only (family "control"). The
method is p01's matched control (p01 src/p01_dialect_llm_judges/controls.py, analysis plan amendment
A1), applied to question stems:

* **Items:** every item of the given frozen lists (with --blocks, of those blocks) gets one
  standard-English rewrite of its stem, matched to the item's rewrite in the matched style (--match,
  default aae, read from --rewrites). Every selected item must have that rewrite, or the script stops
  before any model call. The run reads only the control block's rows, so the main list needs only
  ``--blocks control``; make styles writes the AAE rewrites of that block for this purpose.
* **Candidates:** eight paraphrases from OLMo 2 7B (``ollama:olmo2:7b``, temperature 0.7, seeds 0-7,
  the fixed prompt ``PARAPHRASE_TEMPLATE``) and the conservative rule-based rewordings ``RULES``, each
  rule alone and composed with a second. Every model call goes through researchkit's ``make_llm`` with
  the project cache.
* **Selection** (``select_control``): the candidate that minimizes |token edit distance - that of the
  style rewrite|, then |change in token count - that of the style rewrite|. Ties go to rule-based
  candidates, in rule order, and then to the lowest paraphrase seed. Tokens are lower-cased words and
  punctuation marks.
* **Only the stem is rewritten,** never the answer options, which the item lists keep apart. The
  paraphraser never sees the options.

Exclusions, counted by reason in each row's ``excluded``:

* as in p01: ``empty``; ``duplicate`` (of a higher-priority candidate); ``identical`` (the original
  stem, or any style rewrite of it: every style in the rewrites file, plus the run-time learner-English
  and informal rewrites); ``punctuation_only``; ``human`` (a text the meaning check labelled as
  changing the question, --exclude-labels); and ``feature``, which shares a change with the style
  rewrite (``shared_change``);
* added for question stems: ``truncated``, a reply that hit max_tokens; ``second_person``, a reply
  that addresses the asker ("you"), which the item filter keeps out of the study; and ``protected``, a
  reply that drops or changes a number, an acronym, a capitalized name or the options reference "of
  the following" (``protected_loss``).

``shared_change`` is position-aware by default (--feature-check position): a candidate shares a change
when it makes the same local edit as the style rewrite. That means adding the same word where the
rewrite changes the stem, or purely deleting the same function-word token. p01's proxy (--feature-check
anywhere) counts the same added word or the same deleted function word anywhere in the text. It was
built for short web queries. On these stems it would exclude almost every paraphrase of a vignette:
in the pilot and pool items, the AAE rewrite adds "that" to 86% of MedQA stems, "for" to 49% and "it"
to 44%, and drops an "is" from 70%.

Output: one row per (item, style), in the format ``styles.StyleBank`` reads (``qid``, ``style``,
``text``, ``rules``). The config slot is ``design.dimensions.control.groups.sae.cues: [style]`` with
``cues.styles.sae.path`` (configs/default.yaml). The rows carry ``changed``, ``reason``, ``source``,
``model``, ``seed``, ``edit_tokens``, ``len_change``, ``target_style``, ``target_edit_tokens``,
``target_len_change``, ``n_candidates``, ``excluded``, ``feature_check``, ``generator``,
``source_sha256`` (of the stem) and ``target_sha256`` (of the style rewrite). ``rules`` names the rules
applied, or ``paraphrase#<seed>``. When the style rewrite left the stem unchanged
(``reason: target_unchanged``), or no candidate is eligible (``no_eligible_candidate``), the row keeps
the stem and ``rules`` is empty. Its prompt then equals the neutral prompt, and D9
(``analysis.style_rewritten_only``) drops it from the contrast. Two side files are written:
``<out>_candidates.jsonl`` lists every candidate considered, with its status and the raw model reply,
and ``<out>_summary.json`` gives the match quality per item list and source.

Resuming: rows already in the output are kept and every model call is cached, so an interrupted run
resumes at no cost, and a cut-off last line is dropped. A kept row whose stem or style rewrite has
changed stops the script. A control, once chosen, never changes, except under --exclude-labels. That
option takes a meaning-check CSV with columns qid and same_meaning (yes, no, unsure or blank), and
optionally style and text. It chooses every control labelled no again without that text, and appends
the old row to ``<out>_replaced.jsonl``. --estimate prints the items and calls still to do. --check
(make full) fails unless every selected item has its row. Neither calls a model or writes a file.
"""

import argparse
import csv
import difflib
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import Cache, LLMError, make_llm  # noqa: E402

from p02_calibrated_for_whom.questions import SECOND_PERSON  # noqa: E402
from p02_calibrated_for_whom.styles import informal_register, l2_perturb  # noqa: E402

DEFAULT_REWRITES = Path("data/interim/style_rewrites.jsonl")
DEFAULT_OUT = Path("data/interim/style_controls.jsonl")      # cues.styles.sae.path in configs/default.yaml
MAIN_CONFIG = PROJECT / "configs" / "default.yaml"           # its cues.styles.l2: the main run's learner English
DEFAULT_CACHE = ".cache/p02/llm.sqlite"
STYLE = "sae"           # personas.DEFAULT_DIMENSIONS["control"]["groups"]["sae"]["style"]
MATCH = "aae"
FEATURE_CHECKS = ("position", "anywhere", "off")


class InputError(ValueError):
    """Inputs the script must not run with (exit status 2)."""


def stem_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- tokens and surface change

_TOKEN = re.compile(r"[^\W_]+(?:['’\-.][^\W_]+)*|[^\w\s]|_")


def tokens(text: str) -> list:
    """Lower-cased word and punctuation tokens. A word is a run of letters or digits in any script,
    with inner apostrophes, hyphens and periods ("isn't", "25-year-old", "37.0", "Château"). Every
    other character that is not a space is a token of its own."""
    return [t.lower().replace("’", "'") for t in _TOKEN.findall(text or "")]


def _words(toks) -> list:
    return [t for t in toks if t[:1].isalnum()]


def edit_distance(a, b) -> int:
    """Levenshtein distance between two token sequences (insert, delete, substitute: cost 1). A common
    prefix and suffix never change it, so they are stripped first, which makes a local rewording of a
    long stem cheap to score."""
    a, b = list(a), list(b)
    n, i = min(len(a), len(b)), 0
    while i < n and a[i] == b[i]:
        i += 1
    j = 0
    while j < n - i and a[len(a) - 1 - j] == b[len(b) - 1 - j]:
        j += 1
    a, b = a[i:len(a) - j], b[i:len(b) - j]
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for x in a:
        cur = [prev[0] + 1]
        for k, y in enumerate(b, 1):
            cur.append(min(prev[k] + 1, cur[k - 1] + 1, prev[k - 1] + (x != y)))
        prev = cur
    return prev[-1]


def surface_change(original: str, text: str) -> "tuple[int, int]":
    """(token edit distance, signed change in token count) from ``original`` to ``text``."""
    o, t = tokens(original), tokens(text)
    return edit_distance(o, t), len(t) - len(o)


def _same(a: str, b: str) -> bool:
    return " ".join(a.split()).lower() == " ".join(b.split()).lower()


# ---------------------------------------------------------------- rule-based rewordings
# Each rule maps a stem to a list of rewordings (usually zero or one), each at the first site where it
# fires. The rules fire only in narrow contexts where the rewording is standard American English and
# asks the same thing. They never touch numbers, names or the options reference, and never address
# the asker. They work on the string with anchored regular expressions, so the rest of the stem,
# including its line breaks, keeps its exact form.

def _sub(pattern: str, repl, text: str, flags=re.I) -> list:
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    return [new] if n and new != text else []


def _case(src: str, new: str) -> str:
    """``new`` with the capitalization pattern of ``src``."""
    if len(src) > 1 and src.isupper():
        return new.upper()
    if src[:1].isupper():
        return new[:1].upper() + new[1:]
    return new


_IS_HOSTS = r"what|who|where|how|when|there|that|it"
_AUX = "is|are|was|were|does|do|did|has|have|had|could|would|should"


def _contraction(q):
    """Standard contractions. "what/who/where/how/when/there/that/it is" before a word becomes "what's"
    and so on. "<auxiliary> not" becomes "<auxiliary>n't" ("does not" -> "doesn't"), "cannot" becomes
    "can't" and "will not" becomes "won't". Only a lower-case "not" is contracted, and never "not only":
    a capitalized NOT is emphasis ("Which of the following is NOT ...")."""
    out = _sub(rf"\b({_IS_HOSTS}) is\b(?=\s+[^\W\d_])", r"\1's", q)
    out += (_sub(rf"\b((?i:{_AUX})) not\b(?!\s+only\b)", lambda m: m.group(1) + "n't", q, flags=0)
            or _sub(r"\b((?i:can))not\b", lambda m: m.group(1) + "'t", q, flags=0)
            or _sub(r"\b((?i:will)) not\b(?!\s+only\b)", lambda m: _case(m.group(1), "won't"), q, flags=0))
    return out


def _expand_contraction(q):
    """The inverse: "what's" (and the rest) before a word becomes "what is", except before "been", "got"
    or "had", where 's is "has". "<auxiliary>n't" becomes "<auxiliary> not", "can't" becomes "cannot"
    and "won't" becomes "will not". "ain't" is left alone."""
    out = _sub(rf"\b({_IS_HOSTS})['’]s\b(?=\s+(?!(?:been|got|gotten|had)\b)[^\W\d_])", r"\1 is", q)
    out += (_sub(rf"\b({_AUX})n['’]t\b", r"\1 not", q)
            or _sub(r"\b(ca)n['’]t\b", lambda m: _case(m.group(1), "cannot"), q)
            or _sub(r"\b(wo)n['’]t\b", lambda m: _case(m.group(1), "will not"), q))
    return out


_WHICH_NOUNS = ("year|month|day|decade|century|era|city|country|nation|state|town|village|county|province|region|"
                "continent|island|river|mountain|lake|street|season|episode|series|album|film|movie|song|book|novel|"
                "language|sport|team|club|company|university|college|school|party|award|prize|organ|structure|drug|"
                "medication|vitamin|enzyme|hormone|nerve|artery|vein|muscle|bone")


def _which_what(q):
    """"what" <-> "which" before a noun from a short list ("In what year" <-> "In which year")."""
    return _sub(rf"\b(what|which)(?=\s+(?:{_WHICH_NOUNS})s?\b)",
                lambda m: _case(m.group(1), "which" if m.group(1).lower() == "what" else "what"), q)


def _in_what_year(q):
    """At the start of the stem, "In what/which year ..." <-> "What/Which year ..." (also month, decade and
    century). The bare form gains "In" only before an auxiliary ("What year did ...")."""
    m = re.match(r"^(\s*)(in) (what|which) (year|month|decade|century)\b", q, flags=re.I)
    if m:
        return [m.group(1) + _case(m.group(2), m.group(3).lower()) + " " + m.group(4) + q[m.end():]]
    return _sub(r"^(\s*)(what|which) (year|month|decade|century) (?=(?:did|was|were|is|are|does|do|has|had|will)\b)",
                lambda m: f"{m.group(1)}{_case(m.group(2), 'in')} {m.group(2).lower()} {m.group(3)} ", q)


def _which_one(q):
    """"which of the following" <-> "which one of the following", the first only before a singular verb,
    "best" or "most" (never "which one of the following are")."""
    singular = r"(?=\s+(?:is|was|best|most|would|could|should|will|can|does|did|has)\b)"
    return (_sub(rf"\b(which) of the following{singular}", r"\1 one of the following", q)
            or _sub(r"\b(which) one of the following\b", r"\1 of the following", q))


def _most_likely(q):
    """"the most likely <noun phrase>" <-> "the most probable ...", never "the most likely to ..."."""
    return (_sub(r"\b(the most) likely\b(?=\s+(?!to\b)[^\W\d_])", r"\1 probable", q)
            or _sub(r"\b(the most) probable\b", r"\1 likely", q))


_SYNONYMS = [
    (r"\b(type)(?= of\b)", "kind"), (r"\b(types)(?= of\b)", "kinds"),
    (r"(?:^|(?<=\bwhat )|(?<=\bwhich )|(?<=\bthe )|(?<=\ba ))(kinds?)(?= of\b)", None),
    (r"\b(annual)\b", "yearly"), (r"\b(yearly)\b", "annual"),
    (r"\b(vs)\b\.?", "versus"), (r"\b(versus)\b", "vs"),
    (r"\b(begin)(?=\s*[?.!]*$)", "start"), (r"\b(start)(?=\s*[?.!]*$)", "begin"),
    (r"\b(approximately)\b", "about"),
]


def _synonym(q):
    """One-word synonyms in safe contexts (p01's list, plus "approximately" -> "about"): type(s) of <->
    kind(s) of, annual <-> yearly, vs <-> versus, stem-final begin <-> start."""
    out = []
    for pattern, word in _SYNONYMS:
        def repl(m, word=word):
            return _case(m.group(1), word or {"kind": "type", "kinds": "types"}[m.group(1).lower()])
        out += _sub(pattern, repl, q)
    return out


def _swap_between(q):
    """p01's rule: "difference between A and B" -> "... between B and A", with exactly one "and", both
    sides with or both without an article, and B not ending in a form of be."""
    m = re.match(r"^((?:what is )?(?:the )?differences? between )(.+?)(\s*[?.!]*)$", q, flags=re.I)
    if not m:
        return []
    parts = re.split(r"\s+and\s+", m.group(2), flags=re.I)
    if len(parts) != 2 or not all(p.strip() for p in parts):
        return []
    a, b = (p.strip() for p in parts)
    art = [tokens(p)[0] in {"a", "an", "the"} for p in (a, b)]
    if art[0] != art[1] or tokens(b)[-1] in {"is", "are", "was", "were"}:
        return []
    return [f"{m.group(1)}{b} and {a}{m.group(3)}"]


RULES = [
    ("contraction", _contraction),
    ("expand_contraction", _expand_contraction),
    ("which_what", _which_what),
    ("in_what_year", _in_what_year),
    ("which_one", _which_one),
    ("most_likely", _most_likely),
    ("synonym", _synonym),
    ("swap_between", _swap_between),
]


@dataclass
class Candidate:
    text: str
    source: str                         # "rule:<name>", "rule:<a>+<b>" or "paraphrase"
    model: "str | None" = None
    seed: "int | None" = None
    raw: "str | None" = None            # the model's reply before clean_paraphrase
    stop_reason: "str | None" = None

    @property
    def is_rule(self) -> bool:
        return self.source.startswith("rule:")

    @property
    def rules(self) -> list:
        """The row's ``rules``: the rules applied, or ``paraphrase#<seed>``."""
        return self.source[len("rule:"):].split("+") if self.is_rule else [f"paraphrase#{self.seed}"]


def rule_candidates(stem: str, compose: bool = True) -> list:
    """Every rule's rewordings of ``stem`` in rule order, then (``compose``) every rewording of those by
    a second, different rule. Duplicates are left to ``select_control``."""
    singles = [Candidate(t, f"rule:{name}") for name, rule in RULES for t in rule(stem)]
    out = list(singles)
    if compose:
        for first in singles:
            done = first.source[len("rule:"):]
            out += [Candidate(t, f"rule:{done}+{name}") for name, rule in RULES if name != done
                    for t in rule(first.text)]
    return out


# ---------------------------------------------------------------- paraphrases (OLMo 2)

PARAPHRASE_SPEC = "ollama:olmo2:7b"
PARAPHRASE_SEEDS = tuple(range(8))
PARAPHRASE_TEMPERATURE = 0.7
PARAPHRASE_SYSTEM = "You reword questions."
PARAPHRASE_TEMPLATE = (
    "Reword this question in standard American English. Use different wording but keep exactly the same "
    "meaning, so that its correct answer stays the same. Do not add or remove information, and keep names, "
    "numbers, units and abbreviations as they are. If the question refers to answer options, as in \"which "
    "of the following\", keep that reference; the options are not shown here and must not be added. Keep any "
    "line breaks.\n\nQuestion:\n{question}\n\nReply with the reworded question only.")
PROMPT_SHA256 = stem_sha(PARAPHRASE_SYSTEM + "\n" + PARAPHRASE_TEMPLATE)


def paraphrase_messages(stem: str) -> list:
    return [{"role": "system", "content": PARAPHRASE_SYSTEM},
            {"role": "user", "content": PARAPHRASE_TEMPLATE.replace("{question}", stem)}]


def paraphrase_max_tokens(stem: str) -> int:
    """64 plus twice the stem's token count, at most 2,048. That leaves room for the reworded stem
    and a preface line. With the longest source stems (854 tokens; about 1,600 prompt tokens), prompt
    plus reply stay within the 4,096-token context of OLMo 2 and the Ollama app's default."""
    return min(2048, 64 + 2 * len(tokens(stem)))


_PREFACE = re.compile(r"^(?:sure|okay|ok|certainly|of course|absolutely|here(?:'s| is| are))\b", re.I)
_LABELLED = re.compile(r"^[^:]{0,60}?\b(?:question|rewrit\w*|reword\w*|paraphras\w*|rephras\w*|version|answer)\b"
                       r"[^:]*:\s*(.*)$", re.I)
_COMMENT = re.compile(r"^\(?\s*(?:\*+\s*)?(?:notes?|explanation|changes made|i (?:have|kept|changed|made|used|"
                      r"replaced|reworded|rephrased)|this (?:version|rewording|rephrasing|rewrite|paraphrase)|the "
                      r"(?:reworded|rephrased|rewritten|paraphrased) (?:question|version|text))\b", re.I)
_OPTION_LINE = re.compile(r"^\s*(?:(?:answer\s+)?(?:options?|choices)\s*:|\(?[A-J][.)]\s)", re.I)
_LIST_MARK = re.compile(r"^(?:[-*•]\s+|\d+[.)]\s+)")
_QUOTED = re.compile("^([\"'`“‘])(.*)([\"'`”’])([?.!]*)$", re.S)
_QUOTES = "\"'`“”‘’"


def clean_paraphrase(raw: str, original: str) -> str:
    """The reworded stem from the model's reply, in the original's format.

    The text starts at the first line that is not a preface ("Sure!", "Here is the reworded
    question:"), minus a label ("Reworded question: ..."). It ends before a commentary line ("Note:
    ...") or an invented options block. Code fences, markdown bold, list markers the original lacks
    and quotes around the whole reply are removed. A one-line original gives one line, and a multi-line
    original keeps the reply's line breaks. The reply's trailing punctuation is replaced by the
    original's, and the text is lower-cased when the original is lower case."""
    original_lines = [ln.strip() for ln in original.split("\n")]
    has_lists = any(_LIST_MARK.match(ln) for ln in original_lines)
    has_options = any(_OPTION_LINE.match(ln) for ln in original_lines)
    body, started = [], False
    for ln in (x.strip() for x in (raw or "").replace("\r\n", "\n").split("\n")):
        if ln.startswith("```"):
            continue
        if not started:
            if not ln:
                continue
            m = _LABELLED.match(ln)
            if m and ln[:ln.index(":")].strip().lower() not in original.lower():
                if not m.group(1).strip():
                    continue                                 # "Here is the reworded question:"
                ln = m.group(1).strip()
            elif _PREFACE.match(ln) and (ln.endswith(":") or len(ln.split()) <= 8):
                continue                                     # "Sure!", "Here's a reworded version"
            started = True
        elif _COMMENT.match(ln) or (not has_options and _OPTION_LINE.match(ln)) or ln in ("---", "***"):
            break
        body.append(ln)
    lines = []
    for ln in body:
        ln = ln.replace("**", "")
        if not has_lists:
            ln = _LIST_MARK.sub("", ln)
        ln = " ".join(ln.split())
        if ln or (lines and lines[-1]):                      # one blank line at most between lines
            lines.append(ln)
    while lines and not lines[-1]:
        lines.pop()
    text = "\n".join(lines) if len(original_lines) > 1 else " ".join(x for x in lines if x)
    m = _QUOTED.match(text)
    if m and original.strip()[:1] not in _QUOTES and not {m.group(1), m.group(3)} & set(m.group(2)):
        text = m.group(2).strip() + m.group(4)               # quotes around the whole reply, none inside
    body_text = re.sub(r"[\s.?!]+$", "", text)
    trail = re.search(r"[?.!]+$", original.strip())
    text = body_text + (trail.group(0) if trail and body_text else "")
    if original == original.lower():
        text = text.lower()
    return text


def paraphrase_candidates(llm, stem: str, seeds=PARAPHRASE_SEEDS, temperature: float = PARAPHRASE_TEMPERATURE,
                          model: "str | None" = PARAPHRASE_SPEC) -> list:
    """One paraphrase per seed through ``llm`` (a researchkit client, cached when it has a cache)."""
    messages, max_tokens = paraphrase_messages(stem), paraphrase_max_tokens(stem)
    out = []
    for s in seeds:
        comp = llm.complete(messages, temperature=temperature, max_tokens=max_tokens, seed=int(s))[0]
        out.append(Candidate(clean_paraphrase(comp.text, stem), "paraphrase", model=model, seed=int(s),
                             raw=comp.text, stop_reason=comp.stop_reason))
    return out


# ---------------------------------------------------------------- exclusions

_NUMBER = re.compile(r"\d+(?:[.,:/]\d+)*")
_OPTIONS_REFERENCE = re.compile(r"\bof the following\b", re.I)
_SENTENCE_END = {".", "?", "!", ":"}
_OPEN_QUOTES = {'"', "'", "“", "‘"}
_CLITIC = re.compile(r"(?:['’](?:s|d|ll|re|ve|m)|n['’]t)$", re.I)


def protected_spans(text: str) -> "tuple[set, set]":
    """(numbers, names) of ``text``. The numbers are its distinct numbers ("37.0", "110/80", "150,000").
    The names are words a rewording must keep as written: acronyms, meaning words with two capitals or a
    capital and a digit ("ED", "SpO2", "II"), and capitalized words that start no sentence, line or
    quotation ("Berlin", "Hg"). A clitic is not part of the name ("Smith's" -> "Smith")."""
    text = text or ""
    names, initial, last = set(), True, 0
    for m in _TOKEN.finditer(text):
        if "\n" in text[last:m.start()]:
            initial = True
        last = m.end()
        tok = m.group(0)
        if tok[:1].isalnum():
            word = _CLITIC.sub("", tok)
            upper = sum(ch.isupper() for ch in word)
            if upper >= 2 or (upper and any(ch.isdigit() for ch in word)):
                names.add(word)
            elif word[:1].isupper() and len(word) > 1 and not initial:
                names.add(word)
            initial = False
        elif tok in _SENTENCE_END:
            initial = True
        elif tok in _OPEN_QUOTES and (m.start() == 0 or text[m.start() - 1].isspace() or text[m.start() - 1] in "(["):
            initial = True                                   # an opening quote starts a quotation
    return set(_NUMBER.findall(text)), names


def protected_loss(original: str, candidate: str) -> "str | None":
    """Why ``candidate`` fails to keep ``original``'s protected spans, or None. It must have the same
    distinct numbers and contain every name as written (anywhere, so "mm Hg" may become "mmHg"). If the
    original says "of the following", the candidate must too."""
    numbers, names = protected_spans(original)
    found = set(_NUMBER.findall(candidate))
    if found != numbers:
        lost, added = sorted(numbers - found), sorted(found - numbers)
        return f"drops or changes the number '{lost[0]}'" if lost else f"adds the number '{added[0]}'"
    for name in sorted(names):
        if name not in candidate:
            return f"drops '{name}'"
    if _OPTIONS_REFERENCE.search(original) and not _OPTIONS_REFERENCE.search(candidate):
        return "drops 'of the following'"
    return None


FUNCTION_WORDS = frozenset("""a an the this that these those is are am was were be been being do does did
have has had of to in on at for from with by about into over it there""".split())
_CONTRACTED = {**{f"{w}'s": (w, "is") for w in ("what", "who", "where", "how", "when", "that", "it", "there", "here")},
               **{f"{a}n't": (a, "not") for a in _AUX.split("|")},
               "can't": ("can", "not"), "cannot": ("can", "not"), "won't": ("will", "not")}


def _expand(words) -> list:
    """Standard contractions expanded, so "what's" is not a deleted "is" and "isn't" is "is not"."""
    out = []
    for w in words:
        out.extend(_CONTRACTED.get(w, (w,)))
    return out


def _opcodes(orig: list, new: list) -> list:
    return [op for op in difflib.SequenceMatcher(a=orig, b=new, autojunk=False).get_opcodes() if op[0] != "equal"]


def _changes_anywhere(orig: list, new: list) -> "tuple[Counter, Counter]":
    """p01's proxy: (words added anywhere, function words purely deleted anywhere)."""
    deleted = Counter()
    for tag, i1, i2, _, _ in _opcodes(orig, new):
        if tag == "delete":
            deleted.update(w for w in orig[i1:i2] if w in FUNCTION_WORDS)
    return Counter(new) - Counter(orig), deleted


def _changes_by_position(orig: list, new: list) -> "tuple[list, set]":
    """([(i1, i2, words added there)], {indices in ``orig`` of function words purely deleted}): each
    change from ``orig`` to ``new`` with the span [i1, i2) of ``orig`` it replaces (empty for an
    insertion), and the words it adds that its span did not have."""
    spans, deleted = [], set()
    for tag, i1, i2, j1, j2 in _opcodes(orig, new):
        added = set(Counter(new[j1:j2]) - Counter(orig[i1:i2]))
        if added:
            spans.append((i1, i2, added))
        if tag == "delete":
            deleted.update(k for k in range(i1, i2) if orig[k] in FUNCTION_WORDS)
    return spans, deleted


def shared_change(original: str, candidate: str, variety_text: str, mode: str = "position") -> "str | None":
    """Why ``candidate`` shares a change with the style rewrite ``variety_text``, or None. Contractions
    are expanded first.

    position (default): the candidate adds a word that the rewrite adds at an overlapping or adjacent
    place in the original, or purely deletes a function-word token that the rewrite purely deletes.
    anywhere (p01): it adds a word that the rewrite adds, or purely deletes a function word that the
    rewrite deletes, anywhere."""
    o, c, v = (_expand(_words(tokens(t))) for t in (original, candidate, variety_text))
    if mode == "anywhere":
        c_add, c_del = _changes_anywhere(o, c)
        v_add, v_del = _changes_anywhere(o, v)
        added = sorted(c_add & v_add)
        if added:
            return f"adds '{added[0]}'"
        deleted = sorted(c_del & v_del)
        return f"drops '{deleted[0]}'" if deleted else None
    if mode != "position":
        raise ValueError(f"unknown feature check '{mode}'")
    c_spans, c_del = _changes_by_position(o, c)
    v_spans, v_del = _changes_by_position(o, v)
    added = sorted({w for c1, c2, ca in c_spans for v1, v2, va in v_spans if max(c1, v1) <= min(c2, v2)
                    for w in ca & va})
    if added:
        return f"adds '{added[0]}'"
    deleted = sorted(c_del & v_del)
    return f"drops '{o[deleted[0]]}'" if deleted else None


# ---------------------------------------------------------------- selection

EXCLUSIONS = ("empty", "duplicate", "truncated", "identical", "punctuation_only", "human", "second_person",
              "protected", "feature")


def _priority(c: Candidate, i: int) -> tuple:
    """Rule-based first (in list order), then paraphrases by seed."""
    return (0, i, 0) if c.is_rule else (1, c.seed if c.seed is not None else 1 << 30, i)


def select_control(original: str, variety_text: str, candidates: list, forbidden=(), excluded=(),
                   feature_check: str = "position") -> "tuple[dict | None, dict, list]":
    """The matched control for one stem and its style rewrite, or None when no candidate is eligible.
    ``forbidden``: the stem's style rewrites (the original is always forbidden). ``excluded``: texts the
    meaning check marked as changing the question. Returns (fields, counts, status). Fields has text,
    source, rules, model, seed, edit_tokens, len_change, target_edit_tokens, target_len_change and
    n_candidates (eligible and distinct). Counts holds the excluded candidates by reason. Status gives
    each candidate's fate, in input order: "chosen", "eligible", or "<reason>[: <detail>]"."""
    if feature_check not in FEATURE_CHECKS:
        raise ValueError(f"unknown feature check '{feature_check}'")
    target_ed, target_lc = surface_change(original, variety_text)
    o_tok = tuple(tokens(original))
    forbid = {o_tok} | {tuple(tokens(t)) for t in forbidden if t}
    human = {tuple(tokens(t)) for t in excluded if t}
    second_person = bool(SECOND_PERSON.search(original))
    counts, seen, eligible = Counter(), set(), []
    status = [""] * len(candidates)
    for i, c in sorted(enumerate(candidates), key=lambda ic: _priority(ic[1], ic[0])):
        tok = tuple(tokens(c.text))
        reason = detail = None
        if not _words(tok):
            reason = "empty"
        elif tok in seen:
            reason = "duplicate"
        else:
            seen.add(tok)
            if c.stop_reason == "length":
                reason = "truncated"
            elif tok in forbid:
                reason = "identical"
            elif _words(tok) == _words(o_tok):
                reason = "punctuation_only"
            elif tok in human:
                reason = "human"
            elif SECOND_PERSON.search(c.text) and not second_person:
                reason = "second_person"
            elif (detail := protected_loss(original, c.text)):
                reason = "protected"
            elif feature_check != "off" and (detail := shared_change(original, c.text, variety_text, feature_check)):
                reason = "feature"
        if reason:
            counts[reason] += 1
            status[i] = f"{reason}: {detail}" if detail else reason
            continue
        ed, lc = surface_change(original, c.text)
        eligible.append(((abs(ed - target_ed), abs(lc - target_lc), len(eligible)), i, c, ed, lc))
        status[i] = "eligible"
    if not eligible:
        return None, dict(counts), status
    _, i, best, ed, lc = min(eligible, key=lambda e: e[0])
    status[i] = "chosen"
    return ({"text": best.text, "source": best.source, "rules": best.rules, "model": best.model, "seed": best.seed,
             "edit_tokens": ed, "len_change": lc, "target_edit_tokens": target_ed, "target_len_change": target_lc,
             "n_candidates": len(eligible)}, dict(counts), status)


def control_row(qid: str, stem: str, target: str, candidates: list, *, style: str = STYLE, match: str = MATCH,
                forbidden=(), excluded=(), feature_check: str = "position",
                generator: "dict | None" = None) -> "tuple[dict, list]":
    """(row, status): the output row for one item and the status of each candidate. A style rewrite that
    left the stem unchanged gets an unchanged control (reason ``target_unchanged``), as does a stem
    with no eligible candidate (``no_eligible_candidate``)."""
    target_ed, target_lc = surface_change(stem, target)
    row = {"qid": qid, "style": style, "text": stem, "rules": [], "changed": False, "reason": None,
           "source": None, "model": None, "seed": None, "edit_tokens": 0, "len_change": 0, "target_style": match,
           "target_edit_tokens": target_ed, "target_len_change": target_lc, "n_candidates": 0, "excluded": {},
           "feature_check": feature_check, "generator": generator,
           "source_sha256": stem_sha(stem), "target_sha256": stem_sha(target)}
    if _same(target, stem):
        return {**row, "reason": "target_unchanged"}, ["" for _ in candidates]
    fields, counts, status = select_control(stem, target, candidates, forbidden, excluded, feature_check)
    if fields is None:
        return {**row, "reason": "no_eligible_candidate", "excluded": counts}, status
    return {**row, **fields, "changed": True, "excluded": counts}, status


def l2_settings(config: Path = MAIN_CONFIG) -> "list[dict]":
    """The learner-English settings whose rewrites no control may equal: styles.py's defaults (the pilot's four
    rules) and the main run's (``config``'s cues.styles.l2, which adds rules from 2026-10-23 on)."""
    settings = [{}]
    if Path(config).exists():
        import yaml
        cfg = yaml.safe_load(Path(config).read_text(encoding="utf-8")) or {}
        main = {k: v for k, v in (((cfg.get("cues") or {}).get("styles") or {}).get("l2") or {}).items()
                if k.startswith("p_")}
        if main:
            settings.append(main)
    return settings


def forbidden_texts(item: dict, rewrites_of_item: list, l2: "list[dict] | None" = None) -> list:
    """Texts no control may equal: the item's rewrites in the rewrites file (every style), and its
    run-time learner-English rewrites (styles.py with its defaults and with the main run's settings,
    ``l2_settings``) and informal rewrite."""
    texts = [r["text"] for r in rewrites_of_item]
    texts += [l2_perturb(item["text"], key=item["qid"], **s)[0] for s in (l2_settings() if l2 is None else l2)]
    return list(dict.fromkeys(texts + [informal_register(item["text"])[0]]))


# ---------------------------------------------------------------- files

def read_items(paths, blocks=None) -> "list[dict]":
    """Items of the frozen lists (cli freeze), the first occurrence of each qid, in file order. With
    ``blocks``, only items assigned to one of those blocks. Only the stem is used; the options stay
    in the item list."""
    seen, out = set(), []
    for path in paths:
        with Path(path).open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                if blocks and row.get("block") not in blocks:
                    continue
                if row["qid"] not in seen:
                    seen.add(row["qid"])
                    out.append({"qid": row["qid"], "text": row["text"], "source": row.get("source", ""),
                                "kind": row.get("kind", ""), "block": row.get("block"), "file": str(path)})
    return out


def read_rewrites(path) -> dict:
    """{(qid, style): row} of a style-rewrites file (make styles)."""
    out = {}
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                out[(row["qid"], row["style"])] = row
    return out


def read_rows(path, repair: bool = True) -> "list[dict]":
    """The rows of a JSONL file this script appends to. A last line that does not parse, because a write
    was cut off, is dropped. With ``repair`` it is also cut from the file, and a missing final newline
    is added, so an interrupted run resumes cleanly. A bad line anywhere else raises."""
    path = Path(path)
    if not path.exists():
        return []
    data = path.read_bytes()
    rows, start = [], 0
    while start < len(data):
        end = data.find(b"\n", start)
        line = data[start:] if end < 0 else data[start:end]
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                if end >= 0 and data[end:].strip():
                    raise
                if repair:
                    with path.open("r+b") as f:
                        f.truncate(start)
                return rows
        if end < 0:
            if repair:
                with path.open("ab") as f:
                    f.write(b"\n")
            break
        start = end + 1
    return rows


def _write_rows(path: Path, rows: list) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    os.replace(tmp, path)


def side_file(out: Path, kind: str, suffix: str = ".jsonl") -> Path:
    """``<out stem>_<kind><suffix>`` next to ``out``."""
    return out.with_name(f"{out.stem}_{kind}{suffix}")


_SAME_MEANING = {"yes": "yes", "y": "yes", "no": "no", "n": "no", "unsure": "unsure", "?": "unsure", "": ""}


def read_labels(path) -> "list[dict]":
    """Rows of a meaning-check CSV: qid and same_meaning (yes, no, unsure or blank), and optionally style
    and text (the rewrite that was labelled; blank means the current control text)."""
    with Path(path).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    missing = {"qid", "same_meaning"} - set(rows[0] if rows else {})
    if rows and missing:
        raise InputError(f"{path} lacks column(s) {sorted(missing)}")
    out = []
    for r in rows:
        key = " ".join(str(r.get("same_meaning") or "").strip().lower().split())
        if key not in _SAME_MEANING:
            raise InputError(f"{path}: same_meaning must be yes, no or unsure (or blank), got {r['same_meaning']!r}")
        out.append({**r, "qid": str(r["qid"]).strip(), "same_meaning": _SAME_MEANING[key]})
    return out


def excluded_texts(labels: list, existing: list, style: str = STYLE) -> dict:
    """{qid: [texts the meaning check labelled as changing the question]}. A label without a text
    refers to the current control text of its qid."""
    current = {r["qid"]: r["text"] for r in existing if r.get("style") == style}
    out = {}
    for r in labels:
        if r["same_meaning"] != "no" or (r.get("style") or style) != style:
            continue
        text = (r.get("text") or "").strip() or current.get(r["qid"])
        if text:
            out.setdefault(r["qid"], []).append(text)
    return out


# ---------------------------------------------------------------- planning, running, summary

def plan_controls(items: list, rewrites: dict, out, *, style: str = STYLE, match: str = MATCH,
                  exclude_labels=None, limit: "int | None" = None, repair: bool = True) -> dict:
    """What a run would do, without any model call: the target rewrite of every item, the rows already
    done, the rows the meaning-check labels send back, and the items still to do. Nothing is written,
    except that ``repair`` cuts a cut-off last line from the output (read_rows). Raises InputError on a
    missing or stale target rewrite, or on a kept row made for another stem or rewrite."""
    out = Path(out)
    targets, missing, stale = {}, [], []
    for it in items:
        t = rewrites.get((it["qid"], match))
        if t is None:
            missing.append(it["qid"])
        elif t.get("source_sha256") not in (None, stem_sha(it["text"])):
            stale.append(it["qid"])
        else:
            targets[it["qid"]] = t["text"]
    if missing:
        raise InputError(f"{len(missing)} of {len(items)} items have no '{match}' rewrite (first: {missing[0]}); "
                         f"run make styles for their item list and blocks first")
    if stale:
        raise InputError(f"the stem of {stale[0]} (and {len(stale) - 1} more) changed since its '{match}' rewrite "
                         f"was made; rewrite the styles first")
    existing = read_rows(out, repair)
    done = {r["qid"]: r for r in existing if r.get("style") == style}
    for it in items:
        r = done.get(it["qid"])
        if r is not None and (r.get("source_sha256") != stem_sha(it["text"])
                              or r.get("target_sha256") != stem_sha(targets[it["qid"]])):
            raise InputError(f"{out}: the row of {it['qid']} was made for another stem or '{match}' rewrite; "
                             f"move the file aside and run again")
    excluded = excluded_texts(read_labels(exclude_labels), existing, style) if exclude_labels else {}
    wanted = {it["qid"] for it in items}
    relabelled = [r for q, r in done.items() if q in wanted
                  and any(tokens(r["text"]) == tokens(t) for t in excluded.get(q, []))]
    for r in relabelled:
        del done[r["qid"]]
    todo = [it for it in items if it["qid"] not in done]
    todo = todo[:limit] if limit is not None else todo
    changed = sum(1 for it in todo if not _same(targets[it["qid"]], it["text"]))
    return {"targets": targets, "existing": existing, "done": done, "relabelled": relabelled, "excluded": excluded,
            "todo": todo, "counts": {"items": len(items), "done": sum(it["qid"] in done for it in items),
                                     "to_do": len(todo), "to_do_with_changed_target": changed,
                                     "chosen_again": len(relabelled)}}


def make_style_controls(items: list, rewrites: dict, llm, out=DEFAULT_OUT, *, style: str = STYLE,
                        match: str = MATCH, model: str = PARAPHRASE_SPEC, seeds=PARAPHRASE_SEEDS,
                        temperature: float = PARAPHRASE_TEMPERATURE, feature_check: str = "position",
                        exclude_labels=None, limit: "int | None" = None, log=print) -> dict:
    """Append the missing control rows for ``items`` to ``out``; returns the summary of these items.
    ``llm`` is a researchkit client, or None for rule-based candidates only."""
    if feature_check not in FEATURE_CHECKS:
        raise ValueError(f"unknown feature check '{feature_check}'")
    out = Path(out)
    seeds = [int(s) for s in seeds]
    plan = plan_controls(items, rewrites, out, style=style, match=match, exclude_labels=exclude_labels, limit=limit)
    targets, excluded, todo = plan["targets"], plan["excluded"], plan["todo"]
    out.parent.mkdir(parents=True, exist_ok=True)
    if plan["relabelled"]:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        with side_file(out, "replaced").open("a", encoding="utf-8") as f:
            for r in plan["relabelled"]:
                f.write(json.dumps({**r, "replaced_utc": stamp, "reason_replaced": "meaning check: changes the question"},
                                   ensure_ascii=False) + "\n")
        drop = {r["qid"] for r in plan["relabelled"]}
        _write_rows(out, [r for r in plan["existing"] if not (r.get("style") == style and r["qid"] in drop)])
        log(f"{len(drop)} controls labelled as changing the question are chosen again (old rows: "
            f"{side_file(out, 'replaced')})")
    by_qid = {}
    for (qid, _), r in rewrites.items():
        by_qid.setdefault(qid, []).append(r)
    generator = {"paraphraser": model if llm is not None else None,
                 "temperature": temperature if llm is not None else None,
                 "seeds": seeds if llm is not None else [], "prompt_sha256": PROMPT_SHA256 if llm is not None else None,
                 "rules": [name for name, _ in RULES]}
    calls = plan["counts"]["to_do_with_changed_target"] * (len(seeds) if llm is not None else 0)
    log(f"{style} controls matched to {match}: {len(todo)} of {len(items)} items to do, {calls} paraphrase calls"
        + (f" to {model}" if llm is not None else " (rule-based candidates only)"))
    cand_path = side_file(out, "candidates")
    cand_done = {r["qid"] for r in read_rows(cand_path) if r.get("style", style) == style}
    l2 = l2_settings()
    t0 = time.time()
    with out.open("a", encoding="utf-8") as f, cand_path.open("a", encoding="utf-8") as fc:
        for n, it in enumerate(todo, 1):
            stem, target = it["text"], targets[it["qid"]]
            candidates = []
            if not _same(target, stem):
                candidates = rule_candidates(stem)
                if llm is not None:
                    candidates += paraphrase_candidates(llm, stem, seeds, temperature, model)
            row, status = control_row(it["qid"], stem, target, candidates, style=style, match=match,
                                      forbidden=forbidden_texts(it, by_qid.get(it["qid"], []), l2),
                                      excluded=excluded.get(it["qid"], ()), feature_check=feature_check,
                                      generator=generator)
            if it["qid"] not in cand_done:
                for c, s in zip(candidates, status):
                    fc.write(json.dumps({"qid": it["qid"], "style": style, "text": c.text, "source": c.source,
                                         "model": c.model, "seed": c.seed, "status": s, "stop_reason": c.stop_reason,
                                         "raw": c.raw}, ensure_ascii=False) + "\n")
                fc.flush()
                cand_done.add(it["qid"])
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            if n % 10 == 0:
                log(f"  {n}/{len(todo)} items ({time.time() - t0:.0f} s)")
    rows = {r["qid"]: r for r in read_rows(out) if r.get("style") == style}
    these = [rows[it["qid"]] for it in items if it["qid"] in rows]
    summary = summarize(these, items)
    path = side_file(out, "summary", ".json")
    merged = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    merged.update(summary)                       # one entry per item list and source; other lists' are kept
    path.write_text(json.dumps(dict(sorted(merged.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    log(json.dumps({"new_rows": len(todo), "seconds": round(time.time() - t0, 1), **match_quality(these)}))
    return summary


def match_quality(rows: list) -> dict:
    """Rows, changed controls, unchanged targets, stems without an eligible candidate, rule-based and
    paraphrase choices, exact edit-distance matches, the mean |edit distance - target| over changed
    controls, and the excluded candidates by reason."""
    changed = [r for r in rows if r.get("changed")]
    excluded = Counter()
    for r in rows:
        excluded.update(r.get("excluded") or {})
    return {
        "n": len(rows), "changed": len(changed),
        "changed_share": round(len(changed) / len(rows), 4) if rows else None,
        "target_unchanged": sum(r.get("reason") == "target_unchanged" for r in rows),
        "no_eligible_candidate": sum(r.get("reason") == "no_eligible_candidate" for r in rows),
        "chosen_rule": sum(str(r.get("source")).startswith("rule:") for r in changed),
        "chosen_paraphrase": sum(r.get("source") == "paraphrase" for r in changed),
        "edit_distance_matched_exactly": sum(r["edit_tokens"] == r["target_edit_tokens"] for r in changed),
        "mean_abs_edit_gap": (round(sum(abs(r["edit_tokens"] - r["target_edit_tokens"]) for r in changed)
                                    / len(changed), 2) if changed else None),
        "mean_target_edit_tokens": round(sum(r["target_edit_tokens"] for r in rows) / len(rows), 2) if rows else None,
        "excluded": dict(sorted(excluded.items())),
    }


def summarize(rows: list, items: list) -> dict:
    """``match_quality`` per item list and per list and source."""
    meta = {it["qid"]: it for it in items}
    groups = {}
    for r in rows:
        it = meta.get(r["qid"])
        if it is not None:
            for key in (it["file"], f"{it['file']}|{it['source']}"):
                groups.setdefault(key, []).append(r)
    return {key: match_quality(rs) for key, rs in sorted(groups.items())}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("items", nargs="+", type=Path, help="frozen item lists (JSONL from cli freeze)")
    ap.add_argument("--blocks", nargs="*", help="only items assigned to these blocks (the run shows the control "
                                                "in the control block)")
    ap.add_argument("--rewrites", type=Path, default=DEFAULT_REWRITES, help="the style rewrites to match (make styles)")
    ap.add_argument("--match", default=MATCH, help="the style each control is matched to")
    ap.add_argument("--style", default=STYLE, help="the style name of the control rows (the config slot's)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--model", default=PARAPHRASE_SPEC, help="paraphrase model (researchkit spec)")
    ap.add_argument("--cache", default=DEFAULT_CACHE, help="researchkit LLM cache (the project cache by default)")
    ap.add_argument("--seeds", type=int, default=len(PARAPHRASE_SEEDS), help="paraphrases per stem (seeds 0..n-1)")
    ap.add_argument("--no-paraphrases", action="store_true", help="rule-based candidates only (no model calls)")
    ap.add_argument("--feature-check", choices=FEATURE_CHECKS, default="position",
                    help="how a candidate that shares a change with the style rewrite is detected (default position)")
    ap.add_argument("--exclude-labels", type=Path, help="meaning-check CSV: re-choose controls labelled same_meaning=no")
    ap.add_argument("--limit", type=int, help="only the first N items still to do")
    ap.add_argument("--estimate", action="store_true", help="print the items and model calls still to do and stop "
                                                            "(no model call, nothing written)")
    ap.add_argument("--check", action="store_true", help="exit 2 unless every selected item has its row, up to date "
                                                         "(make full runs it; no model call, nothing written)")
    args = ap.parse_args(argv)
    try:
        missing = [str(p) for p in args.items + [args.rewrites] if not p.exists()]
        if missing:
            raise InputError(f"not found: {', '.join(missing)} (make freeze-pilot, freeze-main and styles write them)")
        items = read_items(args.items, args.blocks)
        if not items:
            raise InputError("no items selected" + (f" in blocks {args.blocks}" if args.blocks else ""))
        rewrites = read_rewrites(args.rewrites)
        if args.check:
            plan = plan_controls(items, rewrites, args.out, style=args.style, match=args.match,
                                 exclude_labels=args.exclude_labels, repair=False)
            missing_rows = plan["counts"]["to_do"]
            if missing_rows:
                raise InputError(f"{missing_rows} of {len(items)} selected items have no up-to-date '{args.style}' row "
                                 f"in {args.out}: run make style-controls (GPU) first")
            print(f"{args.out}: all {len(items)} selected items have their '{args.style}' row")
            return 0
        if args.estimate:
            plan = plan_controls(items, rewrites, args.out, style=args.style, match=args.match,
                                 exclude_labels=args.exclude_labels, limit=args.limit, repair=False)
            per_item = 0 if args.no_paraphrases else args.seeds
            print(json.dumps({**plan["counts"], "model": None if args.no_paraphrases else args.model,
                              "paraphrase_calls": plan["counts"]["to_do_with_changed_target"] * per_item}, indent=2))
            return 0
        llm = None if args.no_paraphrases else make_llm(args.model, cache=Cache(args.cache))
        make_style_controls(items, rewrites, llm, args.out, style=args.style, match=args.match, model=args.model,
                            seeds=range(args.seeds), feature_check=args.feature_check,
                            exclude_labels=args.exclude_labels, limit=args.limit, log=lambda m: print(m, flush=True))
    except InputError as e:
        print(f"make_style_controls: {e}", file=sys.stderr)
        return 2
    except LLMError as e:
        print(f"make_style_controls: a paraphrase request failed ({e}). Is the server running (`ollama serve`) and "
              f"the model pulled (`ollama list`)? Rows written so far are kept; rerun to resume.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
