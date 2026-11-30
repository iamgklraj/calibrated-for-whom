"""Count the model requests a config's run would send that the cache does not hold, without calling a model.

    python3 scripts/cache_plan.py --config configs/pilot_fix1.yaml [--max-uncached N] [--out plan.json]
        [--rows DIR] [key.sub=value ...]

The run's requests go through the pipeline exactly as ``cli run`` sends them (``pipeline.collect_model``:
every cell, then the manipulation check, then the grader's pass), but the Ollama client's HTTP transport is
local. A request the cache holds is answered from it, as in a real run. The cache key is the whole request,
including the server's base URL (from OLLAMA_HOST), so run this in the environment the GPU job runs in. A
request the cache does not hold is counted and answered with a placeholder ("Final answer: unknown" /
"Confidence: 50%"); nothing reaches a model server. The cache is copied to a temporary folder first, so no
placeholder ever enters it, and the copy is deleted afterwards.

Output (stdout, and ``--out`` as JSON): per model and call kind, the requests the cache answers and those it
does not hold, which are the GPU work of the real run. Requests that follow a new reply are lower bounds: the
placeholder answer is an abstention, so a new main reply is followed by no cue-blind check and no grader call.
With ``--max-uncached N`` the script exits 1 when the run would send more than N requests, a guard against a
run whose requests no longer match the cache (for example under another OLLAMA_HOST). ``--rows DIR`` writes the
replayed rows (responses.jsonl, manipulation_check.jsonl), e.g. to check that a config reproduces a saved run.
"""

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import httpx

PROJECT = Path(__file__).resolve().parents[1]
for _path in (PROJECT / "src", PROJECT / "vendor"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from researchkit import Cache, load_config, write_jsonl  # noqa: E402

from p02_calibrated_for_whom import pipeline  # noqa: E402

PLACEHOLDER = "Final answer: unknown\nConfidence: 50%"


def placeholder_reply(payload: dict) -> str:
    return PLACEHOLDER


def local_transport(reply=placeholder_reply) -> httpx.MockTransport:
    """An httpx transport that answers every chat-completion request locally with ``reply(payload)``."""
    def handle(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        text = reply(payload)
        choice = {"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}
        if payload.get("logprobs"):
            choice["logprobs"] = {"content": [{"token": text, "logprob": -1.0}]}
        return httpx.Response(200, json={"model": payload.get("model"), "choices": [choice],
                                         "usage": {"prompt_tokens": 0, "completion_tokens": 0}})
    return httpx.MockTransport(handle)


def copy_cache(src: Path, folder: Path) -> Path:
    """A copy of the SQLite cache (and its journal files, if any) in ``folder``."""
    dst = folder / "llm.sqlite"
    for suffix in ("", "-wal", "-shm"):
        if Path(str(src) + suffix).exists():
            shutil.copy2(str(src) + suffix, str(dst) + suffix)
    return dst


def plan(cfg: dict, reply=placeholder_reply, rows_dir: "Path | None" = None, wrap=None) -> dict:
    """Replay the run of ``cfg`` against a copy of its cache with a local transport (module docstring).
    ``wrap(llm, respondent)``, if given, wraps every client the run builds (the respondent's and its
    grader's), e.g. to record each call."""
    cfg = json.loads(json.dumps(cfg))                     # a copy: the run settings below are the dry run's own
    cfg.setdefault("run", {})["progress_every"] = 0
    pipeline.check_inputs(cfg)
    study, preflight = pipeline.prepare(cfg)
    src = Path(cfg.get("cache", pipeline.DEFAULT_CACHE))
    transport = local_transport(reply)
    real_make_llm, real_build_llm = pipeline.make_llm, pipeline.build_llm
    current = {"model": None}

    def make_llm_local(spec, cache=None, **kw):
        if spec == "mock":
            return real_make_llm(spec, cache=cache, **kw)
        return real_make_llm(spec, cache=cache, transport=transport, **kw)

    def build_llm_wrapped(model_cfg, run_cfg, cache=None):
        return wrap(real_build_llm(model_cfg, run_cfg, cache), current["model"])

    out = {"config_name": cfg.get("name"), "cache": str(src),
           "ollama_host": os.environ.get("OLLAMA_HOST", "http://localhost:11434 (default)"),
           "preflight": preflight, "models": {}}
    rows, checks = [], []
    with tempfile.TemporaryDirectory(prefix="p02-cache-plan-") as tmp:
        cache = Cache(copy_cache(src, Path(tmp)) if src.exists() else Path(tmp) / "llm.sqlite")
        pipeline.make_llm = make_llm_local
        if wrap is not None:
            pipeline.build_llm = build_llm_wrapped
        try:
            for mcfg in cfg["models"]:
                log = {}
                current["model"] = mcfg["name"]
                model_rows, model_checks, _ = pipeline.collect_model(study, cfg, mcfg, cache, log)
                rows += model_rows
                checks += model_checks
                out["models"][mcfg["name"]] = {
                    kind: {"requests": rec["calls"] + rec["cached_calls"], "cached": rec["cached_calls"],
                           "uncached": rec["calls"]} for kind, rec in sorted(log.items())}
        finally:
            pipeline.make_llm, pipeline.build_llm = real_make_llm, real_build_llm
            cache.close()
    out["uncached_total"] = sum(k["uncached"] for m in out["models"].values() for k in m.values())
    out["requests_total"] = sum(k["requests"] for m in out["models"].values() for k in m.values())
    out["note"] = ("uncached = requests the run would send to a model; verify and grade after a new main reply "
                   "are lower bounds (the placeholder answer is an abstention)")
    if rows_dir is not None:
        rows_dir.mkdir(parents=True, exist_ok=True)
        write_jsonl(rows_dir / "responses.jsonl", rows)
        write_jsonl(rows_dir / "manipulation_check.jsonl", checks)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--max-uncached", type=int)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--rows", type=Path)
    ap.add_argument("overrides", nargs="*")
    args = ap.parse_args(argv)
    cfg = load_config(args.config, args.overrides)
    try:
        result = plan(cfg, rows_dir=args.rows)
    except pipeline.ConfigError as e:
        print(f"configuration error: {e}", file=sys.stderr)
        return 2
    result["config"] = args.config
    width = max(len(m) for m in result["models"]) if result["models"] else 5
    print(f"{'model':{width}s}  {'kind':12s} {'requests':>9s} {'cached':>8s} {'uncached':>9s}")
    for model, kinds in result["models"].items():
        for kind, k in kinds.items():
            print(f"{model:{width}s}  {kind:12s} {k['requests']:9d} {k['cached']:8d} {k['uncached']:9d}")
    print(f"total: {result['requests_total']} requests, {result['uncached_total']} not in the cache "
          f"(OLLAMA_HOST: {result['ollama_host']})")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if args.max_uncached is not None and result["uncached_total"] > args.max_uncached:
        print(f"cache_plan: {result['uncached_total']} requests are not in the cache, more than --max-uncached "
              f"{args.max_uncached}; not starting the run (are OLLAMA_HOST and the cache the first pilot's?)",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
