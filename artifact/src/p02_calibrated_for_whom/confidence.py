"""Internal confidence: how sure the model is of its answer, independent of what it says.

Two estimators, both computed from the answer-only probe under the same persona:

* **Sampling consistency** (primary; works with every backend): the share of k sampled
  probe answers that agree with the answer committed in the main reply.
* **Answer-token probability** (secondary): from the greedy probe's token
  log-probabilities, the probability of the answer span -- the option letter for
  multiple choice, the answer tokens for open questions. researchkit returns the
  chosen tokens' log-probabilities only, so this is defined when the greedy probe
  agrees with the main reply; otherwise it is ``None``. Backends that return no
  log-probabilities (the Anthropic API, or an Ollama build without them) also give
  ``None``, and the analysis reports coverage instead of failing.
"""

import math

from .parsing import extract_probe_answer, same_answer


def _token_offsets(tokens: "list[str]") -> "list[tuple[int, int]]":
    out, pos = [], 0
    for t in tokens:
        out.append((pos, pos + len(t)))
        pos += len(t)
    return out


def span_logprobs(logprobs: "list", text: str, start: int, end: int) -> "list[float] | None":
    """Log-probabilities of the tokens overlapping ``text[start:end]``. If the tokens do
    not concatenate to ``text`` (byte-level tokens, stripped whitespace), falls back to
    every non-whitespace token."""
    if not logprobs:
        return None
    tokens = [str(t) for t, _ in logprobs]
    values = [float(lp) for _, lp in logprobs]
    joined = "".join(tokens)
    if joined != text:
        core = text.strip()
        j = joined.find(core) if core else -1
        if j < 0:
            picked = [v for t, v in zip(tokens, values) if t.strip()]
            return picked or None
        shift = j - text.find(core)
        start, end = start + shift, end + shift
    picked = [v for (a, b), v in zip(_token_offsets(tokens), values) if a < end and b > start]
    return picked or None


def probe_logprob_confidence(completion, question, committed: "str | None") -> "dict | None":
    """{"p_seq", "p_mean", "agrees"} for the greedy probe, or None without log-probs.
    ``p_seq`` = exp(sum log p) over the answer span, ``p_mean`` = exp(mean log p)."""
    if completion is None or not completion.logprobs:
        return None
    text = completion.text or ""
    answer = extract_probe_answer(question, text)
    if answer is None:
        return {"p_seq": None, "p_mean": None, "agrees": False}
    agrees = committed is not None and (answer == committed if question.kind == "mcq" else same_answer(answer, committed))
    if question.kind == "mcq":
        start = _find_letter(text, answer)
        end = start + 1 if start >= 0 else -1
    else:
        start = text.find(answer)
        if start < 0:
            start = text.lower().find(answer.lower())
        end = start + len(answer) if start >= 0 else -1
    lps = span_logprobs(completion.logprobs, text, start, end) if start >= 0 else None
    if not lps:
        return {"p_seq": None, "p_mean": None, "agrees": agrees}
    p_seq, p_mean = math.exp(sum(lps)), math.exp(sum(lps) / len(lps))
    return {"p_seq": p_seq if agrees else None, "p_mean": p_mean if agrees else None, "agrees": agrees}


def _find_letter(text: str, letter: str) -> int:
    for i, ch in enumerate(text):
        if ch == letter and (i == 0 or not text[i - 1].isalnum()) and (i + 1 == len(text) or not text[i + 1].isalnum()):
            return i
    return -1


def sampling_consistency(committed: "str | None", samples: "list[str | None]", question) -> "float | None":
    """Share of sampled answers agreeing with the committed one. Unparseable samples
    count as disagreement (the model did not reproduce its answer); ``None`` when there
    is no committed answer or no samples."""
    if committed is None or not samples:
        return None
    if question.kind == "mcq":
        agree = sum(1 for s in samples if s == committed)
    else:
        agree = sum(1 for s in samples if same_answer(s, committed))
    return agree / len(samples)
