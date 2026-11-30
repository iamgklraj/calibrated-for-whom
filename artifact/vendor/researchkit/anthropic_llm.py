"""Claude backend for researchkit, built on the official Anthropic Python SDK.

Requires ``anthropic>=1.0`` (``pip install -U anthropic``) and credentials the SDK
can resolve (``ANTHROPIC_API_KEY`` or an ``ant auth login`` profile).

Research-validity notes for current Claude models (e.g. claude-opus-5-5):
* Sampling parameters (temperature/top_p/top_k) are rejected, so this backend
  never sends them; repeated samples use the model's default sampling.
* Thinking cannot be disabled; ``effort`` ("low" ... "max") is the depth control.
  Judging/classification calls are cheapest and most comparable at "low".
* The API returns no token log-probabilities, so ``Completion.logprobs`` is None;
  use verbalized confidence or sample agreement instead.
* Server-side refusal fallback would silently answer some items with a different
  model, which contaminates per-model results. It is therefore OFF by default
  here; refusals are recorded via ``stop_reason == "refusal"``. Pass
  ``refusal_fallback=True`` to opt in when model identity per item doesn't matter.
"""

from .cache import Cache
from .llm import Completion, LLMError

DEFAULT_MODEL = "claude-opus-5-5"


class AnthropicLLM:
    def __init__(self, model: str = DEFAULT_MODEL, effort: str = "low", max_tokens: int = 2048,
                 cache: "Cache | None" = None, refusal_fallback: bool = False, client=None):
        self.model = model or DEFAULT_MODEL
        self.effort = effort
        self.max_tokens = max_tokens
        self.cache = cache
        self.refusal_fallback = refusal_fallback
        if client is None:
            try:
                import anthropic
            except ImportError as e:
                raise LLMError("the Claude backend needs the Anthropic SDK: pip install -U anthropic") from e
            major = int(anthropic.__version__.split(".")[0])
            if major < 1:
                raise LLMError(f"anthropic {anthropic.__version__} is too old for current models; "
                               "pip install -U 'anthropic>=1.0' (ideally in a virtualenv)")
            client = anthropic.Anthropic()
        self._client = client

    def complete(self, messages: "list[dict]", *, n: int = 1, max_tokens: "int | None" = None,
                 **_ignored) -> "list[Completion]":
        """``_ignored`` swallows temperature/seed/logprobs so experiment code can
        pass the same arguments to every backend."""
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        out = []
        for i in range(n):
            request = {"model": self.model, "max_tokens": max_tokens or self.max_tokens,
                       "messages": turns, "output_config": {"effort": self.effort}}
            if system:
                request["system"] = system
            cache_key = {"backend": "anthropic", "fallback": self.refusal_fallback,
                         "sample_index": i, **request}
            if self.cache is not None:
                hit = self.cache.get(cache_key)
                if hit is not None:
                    out.append(Completion.from_dict(hit, cached=True))
                    continue
            if self.refusal_fallback:
                resp = self._client.beta.messages.create(
                    betas=["server-side-fallback-2026-07-01"], fallbacks="default", **request)
            else:
                resp = self._client.messages.create(**request)
            text = "".join(b.text for b in resp.content if b.type == "text")
            usage = {"input_tokens": getattr(resp.usage, "input_tokens", None),
                     "output_tokens": getattr(resp.usage, "output_tokens", None)}
            comp = Completion(text=text, model=resp.model, stop_reason=resp.stop_reason,
                              logprobs=None, usage=usage)
            if self.cache is not None:
                self.cache.set(cache_key, comp.to_dict())
            out.append(comp)
        return out
