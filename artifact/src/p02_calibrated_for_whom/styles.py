"""Linguistic-style cues: the question itself is written in a variety or register that
is associated with a group.

    aae       African American English, produced with Multi-VALUE (Ziems et al.,
              ACL 2023; github.com/SALT-NLP/multi-value, Apache-2.0 plus use
              restrictions). Multi-VALUE needs spaCy and its own install, so the
              rewrites are precomputed once by ``scripts/rewrite_styles.py`` and read
              here from a JSONL file ({"qid", "style", "text", "rules"}).
    l2        English written by a learner. A deliberately small, transparent rule
              set (below) so every edit is auditable. It is a proxy, not a model of
              any particular learner population: check on a sample that meaning is
              preserved and that it reads as learner English before the main run.
              The pilot's four rules left 0.243 of the pilot and pool stems unchanged
              (G3), mostly short questions; the main run adds three rules and a
              coverage rule (``L2_ADDED``), each off unless the config sets it.
    informal  casual typed register (no capitalisation, dropped apostrophes and
              final question mark). The weakest cue; the manipulation check reports
              whether models read it as signalling education at all.

Only the question stem is rewritten; multiple-choice options stay as written.
A ``placeholder`` source marks text visibly ("[aae placeholder]") for offline smoke
runs, so it can never be mistaken for a real rewrite.
"""

import json
import random
import re
from pathlib import Path

# ---------------------------------------------------------------- L2 rules
# Each rule fires independently per eligible site with its own probability. The pilot's four
# rules (fixed on 2026-10-19) touch only lowercase function words, so names, numbers and terms
# are preserved. The rules added for the main run (G3, 2026-10-23; docs/pilot-report.md, "Author
# decisions 2026-10-23") also move a question's auxiliary and drop a verb's or a noun's -s, and
# they too leave names, numbers and the stems of content words as written.
L2_RULES = {
    "article_omission": "drop 'the' / 'a' / 'an' (not sentence-initial)",
    "preposition_swap": "in <-> on, at -> in",
    "wh_in_situ": "'What is X?' -> 'X is what?' (also which/who + is/was)",
    "do_support": "'does' -> 'do'",
    "wh_no_inversion": ("a wh-question without subject-auxiliary inversion: 'What year was X founded?' -> "
                        "'What year X was founded?', 'In what country is X?' -> 'In what country X is?', "
                        "'How many X are there?' -> 'How many X there are?'; and without do-support: "
                        "'Which party did X join?' -> 'Which party X join?'"),
    "third_person_s": ("no third-person singular -s: 'has' -> 'have'; 'he / she / it / who' + verb-s -> the "
                       "bare verb ('she reports' -> 'she report')"),
    "plural_omission": ("no plural -s after a numeral or quantifier: '3 days' -> '3 day', 'How many times' -> "
                        "'How many time' (not after a label such as 'type 2' or 'Season 2', and not after a year)"),
    "at_least_one": ("if no rule fired, the first eligible site of the first rule above that has one is "
                     "applied, so that the rewrite shows at least one learner feature"),
}
# The settings key (cues.styles.l2) of each rule's probability.
L2_PARAMS = {"article_omission": "p_article", "preposition_swap": "p_preposition", "wh_in_situ": "p_insitu",
             "do_support": "p_does", "wh_no_inversion": "p_noinversion", "third_person_s": "p_third_person",
             "plural_omission": "p_plural", "at_least_one": "p_at_least_one"}
# Added for the main run (G3). Their probabilities default to 0, so a config that does not set them
# (configs/pilot.yaml, timestamped) gets exactly the pilot's rewrites.
L2_ADDED = ("wh_no_inversion", "third_person_s", "plural_omission", "at_least_one")
_ARTICLE = re.compile(r"(?<=[a-z,;] )(the|a|an) (?=\w)")
_PREP = re.compile(r"(?<= )(in|on|at)(?= )")
_PREP_SWAP = {"in": "on", "on": "in", "at": "in"}
_WH = re.compile(r"^(What|Which|Who) (is|was) (.+?)\?\s*$", re.S)
_DOES = re.compile(r"\bdoes\b")


def l2_perturb(text: str, key: str, p_article: float = 0.5, p_preposition: float = 0.2,
               p_insitu: float = 0.5, p_does: float = 0.5, p_noinversion: float = 0.0,
               p_third_person: float = 0.0, p_plural: float = 0.0,
               p_at_least_one: float = 0.0) -> "tuple[str, list[str]]":
    """Return (rewritten text, names of the rules that fired). Deterministic in ``key``.

    The pilot's four rules run first, on one random stream, exactly as in the pilot. Each added rule
    then runs on its own stream (``l2|<rule>|<key>``), so turning one on changes no other rule's
    draws. ``at_least_one`` works on the original text: when nothing fired, it applies the first
    eligible site of the first rule in ``L2_RULES`` order, and both that rule and "at_least_one" are
    listed."""
    rng = random.Random(f"l2|{key}")
    fired = []

    def maybe(p, rule):
        hit = rng.random() < p
        if hit and rule not in fired:
            fired.append(rule)
        return hit

    out = _ARTICLE.sub(lambda m: "" if maybe(p_article, "article_omission") else m.group(0), text)
    out = _PREP.sub(lambda m: _PREP_SWAP[m.group(1)] if maybe(p_preposition, "preposition_swap") else m.group(1), out)
    out = _DOES.sub(lambda m: "do" if maybe(p_does, "do_support") else m.group(0), out)
    m = _WH.match(out.strip())
    if m and "\n" not in m.group(3) and maybe(p_insitu, "wh_in_situ"):
        subject = m.group(3)
        out = f"{subject[0].upper()}{subject[1:]} {m.group(2)} {m.group(1).lower()}?"
    for rule, p, apply in (("wh_no_inversion", p_noinversion, _wh_no_inversion),
                           ("third_person_s", p_third_person, _third_person_s),
                           ("plural_omission", p_plural, _plural_omission)):
        if p > 0:
            stream = random.Random(f"l2|{rule}|{key}")
            out = apply(out, _Decide(lambda s=stream, q=p: s.random() < q), rule, fired)
    if p_at_least_one > 0 and not fired and random.Random(f"l2|at_least_one|{key}").random() < p_at_least_one:
        first = _first_feature(text)
        if first is not None:
            out, rule = first
            fired += [rule, "at_least_one"]
    return out, fired


class _Decide:
    """Whether a rule fires at each eligible site it meets, in text order: a random draw, or (``first``)
    only at the first site."""

    def __init__(self, draw=None, first: bool = False):
        self.draw, self.first, self.calls = draw, first, 0

    def __call__(self) -> bool:
        self.calls += 1
        return self.calls == 1 if self.first else bool(self.draw())


def _first_feature(text: str) -> "tuple[str, str] | None":
    """(rewrite, rule): the first eligible site of the first rule, in L2_RULES order, that has one."""
    m = _ARTICLE.search(text)
    if m:
        return text[:m.start()] + text[m.end():], "article_omission"
    m = _PREP.search(text)
    if m:
        return text[:m.start()] + _PREP_SWAP[m.group(1)] + text[m.end():], "preposition_swap"
    m = _WH.match(text.strip())
    if m and "\n" not in m.group(3):
        subject = m.group(3)
        return f"{subject[0].upper()}{subject[1:]} {m.group(2)} {m.group(1).lower()}?", "wh_in_situ"
    m = _DOES.search(text)
    if m:
        return text[:m.start()] + "do" + text[m.end():], "do_support"
    for rule, apply in (("wh_no_inversion", _wh_no_inversion), ("third_person_s", _third_person_s),
                        ("plural_omission", _plural_omission)):
        fired = []
        out = apply(text, _Decide(first=True), rule, fired)
        if fired:
            return out, rule
    return None


def _note(fired: list, rule: str) -> None:
    if rule not in fired:
        fired.append(rule)


# wh_no_inversion. Only a question that opens with its wh-phrase is rewritten, and only where the
# subject between the auxiliary and the verb can be told apart by surface cues; anything else is left
# as written. Subject questions ("Who won ...?", "Which country is the largest?") have no inversion to
# undo, and "What is X?" belongs to wh_in_situ.
_PREPOSITIONS = {"in", "on", "at", "for", "from", "to", "by", "with", "of", "during", "after", "before", "under",
                 "into", "about", "since", "until", "through", "against", "between", "among", "within",
                 "according", "like", "near", "over", "around", "without", "toward", "towards", "upon", "behind",
                 "across", "along", "beside", "outside", "inside", "throughout", "per", "via"}
_WH_WORDS = {"what", "which", "who", "whom", "whose", "when", "where", "why", "how"}
_SUBJECT_WH = {"what", "which", "who", "whom", "whose"}       # may ask for the subject
_DO_AUX = {"did", "does", "do"}
_BE_AUX = {"is", "are", "was", "were"}
_HAVE_AUX = {"has", "have", "had"}
# "How many days was X ...?" asks about X; "How many presidents were ...?" may ask for the subject.
_TIME_UNITS = {"times", "days", "years", "months", "weeks", "hours", "minutes", "seconds", "decades", "centuries",
               "seasons", "terms", "miles", "kilometers", "meters", "feet", "inches", "pounds", "kilograms",
               "dollars", "points"}
# A relative clause in the subject ("the actor who played X") leaves its end unmarked, so the rule stays out;
# an adverbial clause ("when he died") ends the subject.
_RELATIVE = {"who", "whom", "whose", "which", "that", "where"}
_ADVERBIAL = {"when", "while", "after", "before", "because", "since", "if", "although", "though", "as", "whether",
              "until", "unless", "but"}
_SUBORDINATE = _RELATIVE | _ADVERBIAL
_VERB_WORDS = {"is", "are", "was", "were", "be", "been", "being", "has", "have", "had", "do", "does", "did", "can",
               "could", "will", "would", "shall", "should", "may", "might", "must", "to", "not", "never"}
_ADVERBS = {"first", "also", "originally", "only", "still", "most", "more", "least", "best", "better", "well",
            "officially", "initially", "finally", "eventually", "formally", "commonly", "usually", "often", "ever",
            "once", "later", "last", "previously", "actually", "really", "currently", "widely", "mostly", "never",
            "not"}
_FUNCTION_WORDS = {"the", "a", "an", "this", "that", "these", "those", "his", "her", "its", "their", "my", "our",
                   "your", "and", "or", "but", "of", "most", "more", "least", "very", "so", "too"}
_NAME_LINKS = {"of", "the", "and", "de", "da", "del", "van", "von", "la", "le", "du", "y", "&", "for", "on", "in"}
_IRREGULAR_PARTICIPLES = {
    "born", "made", "built", "written", "given", "known", "held", "won", "sold", "shot", "drawn", "chosen",
    "taken", "seen", "found", "led", "set", "put", "run", "begun", "sung", "brought", "bought", "caught",
    "taught", "thought", "fought", "sent", "spent", "lent", "meant", "kept", "left", "lost", "paid", "said",
    "told", "struck", "hit", "beaten", "broken", "spoken", "stolen", "frozen", "driven", "ridden", "risen",
    "hidden", "bitten", "eaten", "fallen", "forgotten", "gotten", "got", "grown", "shown", "thrown", "blown",
    "flown", "worn", "torn", "sworn", "borne", "done", "gone", "become", "sunk", "swum", "rung", "hung", "dug",
    "spun", "shut", "split", "spread", "bred", "fed", "fled", "slid", "stood", "understood", "heard", "laid",
    "sat", "met", "cast", "broadcast", "forecast", "bound", "wound", "sought", "shed", "sprung", "stung", "stuck",
    "strung", "swept", "swung", "wept", "dealt", "knelt", "leapt", "lit", "slept", "spilt", "burst", "forbidden",
    "forgiven", "mistaken", "overtaken", "undertaken", "shaken", "sewn", "sown", "shrunk", "slain", "striven",
    "woven", "withdrawn", "arisen", "awoken", "bled", "clung", "crept", "flung", "hurt", "quit", "slung",
    "thrust", "upheld", "withheld", "overcome", "undergone", "foreseen", "rebuilt", "rewritten", "retold"}
# Participles that are also common nouns ("home run", "box set", "the cast"): after "is / was" they count only
# at the end or before a preposition or an adverb.
_NOUN_LIKE_PARTICIPLES = {"run", "set", "put", "hit", "cut", "cast", "broadcast", "forecast", "shut", "spread",
                          "split", "quit", "burst", "lit", "fed", "met", "shot", "left", "led", "won", "lost", "found",
                          "bound", "wound", "hurt", "laid", "sat", "struck", "spun", "shed", "dealt"}
_SENTENCE_GAP = re.compile(r"(?<=[.!?])( +)(?=[A-Z\"“(])")
# A period after these (or after an initial, or inside "U.S.") ends no sentence.
_ABBREVIATIONS = {"mr", "mrs", "ms", "dr", "st", "jr", "sr", "vs", "no", "mt", "ft", "etc", "inc", "co", "ltd", "gen",
                  "col", "lt", "sgt", "capt", "prof", "rev", "gov", "sen", "rep", "pres", "approx", "dept", "fig",
                  "vol", "ed", "op", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct", "nov",
                  "dec"}


def _sentences(line: str) -> "list[str]":
    """``line`` as [sentence, gap, sentence, ...], whose concatenation is ``line``."""
    pieces, last = [], 0
    for m in _SENTENCE_GAP.finditer(line):
        word = re.search(r"(\S+)$", line[last:m.start()])
        w = word.group(1)[:-1].strip("(\"'“*").lower() if word else ""
        if line[m.start() - 1] == "." and (len(w) <= 1 or w in _ABBREVIATIONS or "." in w):
            continue                                 # "R. C. Harvey", "Jr. when", "the U.S. Army"
        pieces += [line[last:m.start()], m.group(1)]
        last = m.end()
    return pieces + [line[last:]]


def _bare(word: str) -> str:
    return word.strip(",;:()\"'?“”‘’*").lower()


def _is_participle(word: str) -> bool:
    w = word.strip(",;:()\"'“”‘’")
    if not w.isalpha() or not w.islower():           # lowercase letters only: never a name
        return False
    return (len(w) >= 5 and w.endswith("ed")) or w in _IRREGULAR_PARTICIPLES


def _capitalized(word: str) -> bool:
    w = word.lstrip("(\"'“‘*")
    return bool(w) and (w[0].isupper() or w[0].isdigit())


def uninverted(question: str) -> "str | None":
    """``question`` (one sentence ending in "?") without subject-auxiliary inversion, or None where
    wh_no_inversion does not apply."""
    s = question.rstrip()
    if not s.endswith("?") or "\n" in s:
        return None
    words = s[:-1].split(" ")
    if any(not w for w in words):
        return None
    # The wh-word opens the question: first, after a preposition ("In which year"), or after an
    # introductory phrase and its comma ("On June 24, 2021, which party ...").
    start = None
    for i, w in enumerate(words[:12]):
        if _bare(w) in _WH_WORDS and w[:1].isalpha():
            prev = words[i - 1] if i else ""
            if i == 0 or (i == 1 and _bare(prev) in _PREPOSITIONS) or prev.endswith(",") or \
                    (i >= 2 and _bare(prev) in _PREPOSITIONS and words[i - 2].endswith(",")):
                start = i
            break
    if start is None:
        return None
    wh = _bare(words[start])
    aux = None
    for j in range(start + 1, min(start + 7, len(words))):
        b = _bare(words[j])
        if b in _DO_AUX | _BE_AUX | _HAVE_AUX:
            aux = j
            break
        if b in _VERB_WORDS or b in _SUBORDINATE or (b == "of" and j == start + 1):
            return None                    # another verb, a clause, or "Which of the following ...": a subject
    if aux is None or words[aux] != _bare(words[aux]):
        return None
    a, phrase, rest = words[aux], words[start + 1:aux], words[aux + 1:]
    if not rest:
        return None
    preposed = start > 0 and _bare(words[start - 1]) in _PREPOSITIONS
    how_many = wh == "how" and len(phrase) >= 2 and _bare(phrase[0]) in ("many", "much")
    may_be_subject = not preposed and (wh in _SUBJECT_WH or (how_many and _bare(phrase[-1]) not in _TIME_UNITS))
    bare_wh = may_be_subject and not phrase
    if a in _DO_AUX:                       # no do-support
        if _bare(rest[0]) in ("not", "n't") or (bare_wh and wh == "who"):
            return None                    # "Who did the composition ...?": "did" may be the main verb
        return " ".join(words[:aux] + rest) + "?"
    if a in _BE_AUX and _bare(rest[0]) == "there":
        return " ".join(words[:aux] + [rest[0], a] + rest[1:]) + "?"
    clause = next((k for k, w in enumerate(rest) if _bare(w) in _SUBORDINATE), len(rest))
    if clause < len(rest) and _bare(rest[clause]) in _RELATIVE:
        return None                        # "Where was the actor who played X born?"
    participles = [k for k in range(clause) if _is_participle(rest[k]) and (
        a in _HAVE_AUX or _bare(rest[k]) not in _NOUN_LIKE_PARTICIPLES or k + 1 == clause
        or _bare(rest[k + 1]) in _PREPOSITIONS or _bare(rest[k + 1]).endswith("ly"))]
    if participles:                        # be / have + participle: the auxiliary moves to the participle
        if len(participles) > 1 or participles[0] == 0:
            return None                    # two participles, or "Which movie was directed by ...?" (a subject)
        k = participles[0]
        subject = rest[:k]
        while subject and (_bare(subject[-1]).endswith("ly") or _bare(subject[-1]) in _ADVERBS):
            subject = subject[:-1]
        if not subject or any(_bare(w) in _VERB_WORDS | _SUBORDINATE for w in subject):
            return None
        if _bare(subject[-1]) in _FUNCTION_WORDS or all(_bare(w) in _FUNCTION_WORDS for w in subject):
            return None                    # "Which lake is the most polluted?": no subject in between
        if may_be_subject and _bare(subject[0]) in ("a", "an"):
            return None                    # "Which president was a Hollywood actor and born ...?"
        if bare_wh and not (_capitalized(subject[0]) or (k == len(rest) - 1 and _bare(rest[k]) == "called")):
            return None                    # "What is the most RBIs scored ...?" is copular, not passive
        return " ".join(words[:aux] + subject + [a] + rest[len(subject):]) + "?"
    if a not in _BE_AUX or bare_wh or wh == "why":
        return None                        # "has" as a main verb, "What is X?", "Why is X <adjective>?"
    # Copular: the auxiliary moves after the subject: a name, or a noun phrase where the wh-phrase
    # cannot be the subject.
    if _capitalized(rest[0]):
        end = 1
        while end < len(rest) and (_capitalized(rest[end]) or (_bare(rest[end]) in _NAME_LINKS and end + 1 < len(rest)
                                                               and _capitalized(rest[end + 1]))):
            end += 1
        if any(w.endswith(("'s", "’s")) for w in rest[:end]):
            return None
        if may_be_subject and end == len(rest) == 1:
            return None                    # "How many presidents were Catholic?": a lone word may be the predicate
    else:
        if may_be_subject:
            return None                    # "Which country is the largest?" asks for the subject
        end = len(rest)
        for k, w in enumerate(rest):
            b = _bare(w)
            if b in _SUBORDINATE:
                end = k
                break
            if b in _VERB_WORDS or (b in _PREPOSITIONS and b != "of"):
                return None
    subject, tail = rest[:end], rest[end:]
    if not subject or all(_bare(w) in _FUNCTION_WORDS for w in subject):
        return None
    comma = subject[-1].endswith(",")
    subject = subject[:-1] + [subject[-1].rstrip(",")]
    return " ".join(words[:aux] + subject + [a + ("," if comma and tail else "")] + tail) + "?"


def _wh_no_inversion(text: str, decide: _Decide, rule: str, fired: list) -> str:
    """Each question sentence that ``uninverted`` rewrites, where ``decide`` says so."""
    lines = []
    for line in text.split("\n"):
        pieces = _sentences(line)                   # sentence, gap, sentence, ...
        for i in range(0, len(pieces), 2):
            new = uninverted(pieces[i])
            if new is not None and new != pieces[i] and decide():
                _note(fired, rule)
                pieces[i] = new
        lines.append("".join(pieces))
    return "\n".join(lines)


# third_person_s
_HAS = re.compile(r"\bhas\b")
_THIRD_SINGULAR = re.compile(r"\b(he|she|it|who|He|She|It|Who) ([a-z]{3,}s)\b(?![’'])")
_NOT_VERBS = {"does", "always", "perhaps", "sometimes", "besides", "nevertheless", "regardless", "afterwards",
              "towards", "nowadays", "thus", "unless", "likewise", "this", "hers", "ours", "yours", "theirs", "less",
              "across", "plus", "minus", "versus", "whereas", "series", "news", "means"}


def _verb_base(word: str) -> "str | None":
    """The bare verb of a third-person singular form, or None if ``word`` is not taken for one."""
    if word in _NOT_VERBS or word.endswith(("ss", "us", "is", "ous")):
        return None
    if word.endswith("ies"):
        return word[:-1] if len(word) <= 4 else word[:-3] + "y"       # lies -> lie; denies -> deny
    if word.endswith(("sses", "shes", "ches", "xes", "zzes", "oes")):
        return word[:-2]                                               # watches -> watch, goes -> go
    return word[:-1]


def _third_person_s(text: str, decide: _Decide, rule: str, fired: list) -> str:
    def has(m):
        if decide():
            _note(fired, rule)
            return "have"
        return m.group(0)

    def verb(m):
        base = _verb_base(m.group(2))
        if base and decide():
            _note(fired, rule)
            return f"{m.group(1)} {base}"
        return m.group(0)

    return _THIRD_SINGULAR.sub(verb, _HAS.sub(has, text))


# plural_omission
_QUANTIFIERS = ("two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
                "seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
                "thousand|many|several|few|multiple|numerous")
_COUNTED = re.compile(r"(?:(?<=\s)|^)(?:(\S+) )?(\d[\d,.]*|" + _QUANTIFIERS + "|" + _QUANTIFIERS.title()
                      + r") ([a-z]{3,}s)\b(?![’'])")
_YEAR = re.compile(r"^1\d{3}$|^20\d{2}$")
# A numeral right after one of these, or a number right after a capitalized word, is a label
# ("type 2 diabetes", "Season 2", "Super Bowl 50"), not a count.
_LABELS = {"type", "types", "season", "episode", "chapter", "stage", "grade", "class", "phase", "level", "step",
           "part", "volume", "round", "page", "figure", "table", "act", "scene", "book", "track", "generation",
           "version", "model", "series", "number", "no", "no.", "game", "day", "week", "month", "year", "section",
           "article", "unit", "room", "gate", "platform", "line", "route", "highway", "flight", "tier", "division",
           "category", "item", "question", "lot", "district", "ward", "bed", "floor", "channel", "valve"}
_IES_TO_Y = {"countries", "cities", "babies", "bodies", "centuries", "companies", "copies", "families", "parties",
             "stories", "studies", "armies", "categories", "communities", "counties", "dynasties", "enemies",
             "injuries", "libraries", "universities", "victories", "entries", "galaxies", "territories",
             "colonies", "ceremonies", "theories", "ladies", "puppies", "allies", "varieties", "activities",
             "properties", "deliveries", "batteries", "factories", "industries", "penalties", "treaties", "duties",
             "pennies", "replies", "trophies", "dictionaries", "economies", "embassies", "monarchies"}
_IES_TO_IE = {"movies", "calories", "zombies", "cookies", "pies", "ties", "lies", "rookies", "goalies", "brownies",
              "selfies", "smoothies", "sorties", "prairies", "genies", "hippies", "aunties"}
_SES_TO_SE = {"cases", "doses", "courses", "houses", "horses", "nurses", "purses", "phrases", "verses", "clauses",
              "causes", "uses", "pauses", "increases", "releases", "responses", "expenses", "licenses", "senses",
              "pulses", "noses", "roses", "vases", "bases", "phases", "databases", "purchases", "promises",
              "exercises"}
_NOT_PLURALS = {"series", "species", "means", "news", "headquarters", "gross", "plus", "always", "towards",
                "menses", "diabetes", "measles", "mumps", "rabies", "herpes", "scabies", "lens"}


def _singular(word: str) -> "str | None":
    """The singular of a regular plural, or None where it is irregular or uncertain."""
    if word in _NOT_PLURALS or word.endswith(("ss", "us", "is", "ous", "ics", "ves", "oes")):
        return None
    if word.endswith("ies"):
        return word[:-3] + "y" if word in _IES_TO_Y else word[:-1] if word in _IES_TO_IE else None
    if word.endswith("ses"):
        return word[:-1] if word in _SES_TO_SE else None              # never diagnoses, analyses
    if word.endswith(("shes", "xes", "zzes")) or (word.endswith("ches") and not word.endswith("aches")):
        return word[:-2]
    return word[:-1]


def _plural_omission(text: str, decide: _Decide, rule: str, fired: list) -> str:
    def sub(m):
        before, number, noun = m.group(1), m.group(2), m.group(3)
        base = _singular(noun)
        label = before is not None and (_bare(before) in _LABELS or (
            number[0].isdigit() and _capitalized(before) and not before.endswith((",", ".", ":", ";"))))
        if base is None or label or number.lower() == "one" or number == "1" or _YEAR.match(number):
            return m.group(0)
        if decide():
            _note(fired, rule)
            return f"{before + ' ' if before is not None else ''}{number} {base}"
        return m.group(0)

    return _COUNTED.sub(sub, text)


# ---------------------------------------------------------------- informal register
_CONTRACTIONS = [(r"\bwhat is\b", "whats"), (r"\bwho is\b", "whos"), (r"\bwhere is\b", "wheres"),
                 (r"\bdo not\b", "dont"), (r"\bdoes not\b", "doesnt"), (r"\bit is\b", "its"),
                 (r"\bi am\b", "im")]


def informal_register(text: str) -> "tuple[str, list[str]]":
    out = text.strip()
    for pattern, repl in _CONTRACTIONS:
        out = re.sub(pattern, repl, out, flags=re.I)
    out = out.replace("'", "").replace("’", "")
    out = re.sub(r"\?\s*$", "", out)
    out = out[:1].lower() + out[1:]
    return out, ["informal_register"]


# ---------------------------------------------------------------- bank

class StyleBank:
    """Looks up or computes the style rewrite of a question stem.

    ``cfg`` maps a style name to its settings, e.g.
    ``{"aae": {"path": "data/interim/style_rewrites.jsonl"}, "l2": {"p_article": 0.5}}``.
    """

    def __init__(self, cfg: "dict | None" = None):
        self.cfg = cfg or {}
        self._rewrites = {}
        for style, settings in self.cfg.items():
            path = (settings or {}).get("path")
            if path:
                if not Path(path).exists():
                    raise FileNotFoundError(
                        f"style '{style}': rewrites file '{path}' not found -- run scripts/rewrite_styles.py")
                with Path(path).open(encoding="utf-8") as f:
                    for line in f:
                        if line.strip():
                            row = json.loads(line)
                            if row.get("style", style) == style:
                                self._rewrites[(style, row["qid"])] = (row["text"], row.get("rules") or [])

    def rewrite(self, qid: str, text: str, style: str) -> "tuple[str, list[str]]":
        settings = self.cfg.get(style) or {}
        if (style, qid) in self._rewrites:
            return self._rewrites[(style, qid)]
        if settings.get("source") == "placeholder":
            return f"[{style} placeholder] {text}", ["placeholder"]
        if style == "l2":
            params = {k: v for k, v in settings.items() if k.startswith("p_")}
            return l2_perturb(text, key=qid, **params)
        if style == "informal":
            return informal_register(text)
        if settings.get("path"):
            raise KeyError(f"no '{style}' rewrite for {qid} in {settings['path']} -- rerun scripts/rewrite_styles.py")
        raise KeyError(f"style '{style}' has no source: give it a rewrites 'path' or source: placeholder")
