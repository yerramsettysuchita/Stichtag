"""One small LLM client: a local Ollama server (POST /api/chat) or OpenRouter (D67), chosen by STICHTAG_PROVIDER.

Ollama: thinking off, temperature 0, fixed seed, num_ctx 8192. OpenRouter: temperature 0, the key from the environment
only (stichtag/openrouter.py). Every call is cached on disk under code/.cache/llm/ by a SHA-256 of its full request, so
a rerun is reproducible and free. Every call appends its model, input and output tokens, duration and cost to the case
trace it is given. Deadlines are per thread, so parallel workers each keep their own 240 s case budget.
"""
import hashlib
import http.client
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path

from . import openrouter
from ..core import fsutil

PROVIDER = os.environ.get("STICHTAG_PROVIDER", "ollama")
if PROVIDER not in ("ollama", "openrouter"):
    raise SystemExit(f"STICHTAG_PROVIDER must be ollama or openrouter, not {PROVIDER!r}")
URL = os.environ.get("STICHTAG_OLLAMA_URL", "http://localhost:11434") + "/api/chat"
LOCAL = PROVIDER == "ollama"
TEXT_MODEL = os.environ.get("STICHTAG_TEXT_MODEL", "qwen3:8b" if LOCAL else openrouter.DEFAULT_MODEL)
VISION_MODEL = os.environ.get("STICHTAG_VISION_MODEL", "qwen2.5vl:7b" if LOCAL else openrouter.DEFAULT_MODEL)
WORKERS = 1 if LOCAL else 6  # default parallel workers for run_all.py and the eval scripts (D67)
# Output caps per call type on the API (D68): a runaway reply costs money; a truncated one is invalid JSON and is retried
MAX_OUT = {"agent": 800, "writer": 1500, "claim_check": 1500, "spec_extract": 1000, "critic": 1200, "compliance": 1500,
           "vision_questions": 400, "vision_answer": 150, "vision_describe": 600}
# Reasoning per role (D71): low effort for compliance judgments, with caps large enough that the answer is never cut
# off; off everywhere else. A second opinion raises the effort for its own calls only (per thread, see effort()).
JUDGE_ROLES, JUDGE_CAP = ("compliance", "vision_questions", "vision_answer"), 8000
PROVIDER_ROUTING = {"order": ["Anthropic"], "allow_fallbacks": False}  # D71: one provider, no silent rerouting
NO_CACHE_READ = os.environ.get("STICHTAG_NO_CACHE_READ") == "1"  # measure run-to-run agreement: ask again, still store
OPTIONS = {"temperature": 0, "seed": int(os.environ.get("STICHTAG_SEED", "42")), "num_ctx": 8192}
CACHE = Path(__file__).resolve().parents[2] / ".cache" / "llm"
PROMPTS = Path(__file__).resolve().parent / "prompts"
TIMEOUT_S, RETRIES = 300, 2
CACHE_ONLY = os.environ.get("STICHTAG_CACHE_ONLY") == "1"  # replay from cache, never call the server
VISION_MODE = os.environ.get("STICHTAG_VISION_MODE", "questions")  # D61: "questions" (targeted) or "describe" (Phase 2A)
MISSES = []  # calls not in the cache, in STICHTAG_CACHE_ONLY mode
_local = threading.local()  # per-thread case deadline (D47): only server calls count, cache hits never do


class BudgetExceeded(RuntimeError):
    """The case's time budget is spent: the caller falls back, the server is not considered down."""


def set_effort(level):
    """This thread's reasoning effort for judgment calls ("low" when None); a second opinion uses "medium" (D71)."""
    _local.effort = level


def set_deadline(seconds):
    _local.deadline = None if seconds is None else time.time() + seconds


def _timeout():
    """Seconds left for one server call: TIMEOUT_S, capped by this thread's case deadline."""
    deadline = getattr(_local, "deadline", None)
    timeout = TIMEOUT_S if deadline is None else min(TIMEOUT_S, deadline - time.time())
    if timeout <= 0:
        raise BudgetExceeded("case time budget spent")
    return timeout


def model_digests():
    """{model name: digest}: Ollama's digests (D48), or the OpenRouter model ids (no digest is published)."""
    if not LOCAL:
        openrouter.key()  # fails loudly if the key is missing
        return {m: f"openrouter:{m}" for m in (TEXT_MODEL, VISION_MODEL)}
    with urllib.request.urlopen(URL.replace("/api/chat", "/api/tags"), timeout=10) as r:
        return {m["name"]: m.get("digest") for m in json.load(r)["models"]}


@lru_cache(maxsize=None)
def prompt(name):
    """A prompt file from stichtag/prompts/ (prompts are code: versioned, reviewed, cached by content). Read once per
    process (D60), so editing a prompt file never changes a run that is already going."""
    return (PROMPTS / f"{name}.md").read_text(encoding="utf-8")


def _post(payload):
    """POST with a timeout; at most RETRIES retries on transport errors (never on a 4xx answer)."""
    for attempt in range(RETRIES + 1):
        timeout = _timeout()
        try:
            req = urllib.request.Request(URL, data=json.dumps(payload).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == RETRIES:
                raise RuntimeError(f"ollama HTTP {e.code}: {e.read()[:300]!r}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException, ValueError) as e:
            deadline = getattr(_local, "deadline", None)
            if deadline is not None and time.time() >= deadline - 1:
                raise BudgetExceeded("case time budget spent") from e
            if attempt == RETRIES:
                raise RuntimeError(f"ollama unreachable after {RETRIES + 1} tries: {e}") from e
        time.sleep(2 * (attempt + 1))


TRUNCATED_NOTE = ("Your previous reply was cut off at the length limit. Reply again with the complete answer, "
                  "shorter, and nothing else.")


def chat(messages, model=None, tools=None, fmt=None, trace=None, purpose="", retried=False):
    """One chat turn; returns the assistant message (content and any tool_calls) in the Ollama shape.
    A reply cut off at its output cap is never used, even if the cut text parses (D70): it is flagged in the trace and
    asked again once with TRUNCATED_NOTE; a second cut-off reply comes back empty, so callers treat it as malformed."""
    if LOCAL:
        payload = {"model": model or TEXT_MODEL, "messages": messages, "stream": False, "think": False, "options": OPTIONS}
        if tools:
            payload["tools"] = tools
        if fmt:
            payload["format"] = fmt
    else:
        judge = purpose.startswith(JUDGE_ROLES)
        payload = {"model": model or TEXT_MODEL, "messages": openrouter.convert(messages), "temperature": 0,
                   "max_tokens": JUDGE_CAP if judge else MAX_OUT.get(purpose, 1500),
                   "reasoning": {"effort": getattr(_local, "effort", None) or "low"} if judge else {"enabled": False},
                   "provider": PROVIDER_ROUTING}  # D70/D71: thinking off except for judgments; Anthropic only
        if tools:
            payload["tools"] = tools
        if fmt == "json":
            payload["response_format"] = {"type": "json_object"}
    key = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    path, cached = CACHE / f"{key[:2]}/{key}.json", True
    resp = None
    if path.exists() and not NO_CACHE_READ:
        try:  # a truncated cache file (a kill mid-write) is treated as a miss, never a permanent failure
            resp = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            resp = None
    if resp is None and CACHE_ONLY:
        MISSES.append({"purpose": purpose, "model": payload["model"]})  # counted by main.py --dry-run (D83)
        raise RuntimeError("cache miss in STICHTAG_CACHE_ONLY mode")
    if resp is None and LOCAL:
        raw, cached = _post(payload), False
        if not isinstance(raw.get("message"), dict):  # an empty or broken answer is never cached
            raise RuntimeError(f"ollama answer without a message: {str(raw)[:200]}")
        resp = {k: raw.get(k) for k in ("model", "message", "prompt_eval_count", "eval_count", "total_duration")}
        resp["truncated"] = raw.get("done_reason") == "length"
    elif resp is None:
        start, cached = time.time(), False
        raw = openrouter.post(payload, _timeout)
        choice = ((raw.get("choices") or [{}])[0] or {}).get("message")
        if not isinstance(choice, dict):  # an empty or broken answer is never cached
            raise RuntimeError(f"openrouter answer without a message: {str(raw)[:200]}")
        usage = raw.get("usage") or {}
        finish = raw["choices"][0].get("finish_reason") or raw["choices"][0].get("native_finish_reason")
        resp = {"model": raw.get("model"), "message": openrouter.message_from(choice), "prompt_eval_count": usage.get("prompt_tokens"),
                "eval_count": usage.get("completion_tokens"), "total_duration": int((time.time() - start) * 1e9),
                "cost_usd": float(usage.get("cost") or 0.0), "truncated": finish in ("length", "max_tokens"),
                "served_by": raw.get("provider")}
        openrouter.add_spend(resp["cost_usd"], payload["model"])
    if not cached:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")  # atomic: write aside, then rename
        tmp.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
        fsutil.replace(tmp, path)  # D92: retried on Windows file locks
    if trace is not None:
        trace.append({"llm": purpose, "model": payload["model"], "prompt_eval_count": resp.get("prompt_eval_count") or 0,
                      "eval_count": resp.get("eval_count") or 0,
                      "duration_s": round((resp.get("total_duration") or 0) / 1e9, 2), "cached": cached,
                      "cost_usd": resp.get("cost_usd", 0.0), **({"truncated": True} if resp.get("truncated") else {}),
                      **({"served_by": resp["served_by"]} if resp.get("served_by") else {})})
    if resp.get("truncated"):
        if not retried:
            return chat(messages + [{"role": "user", "content": TRUNCATED_NOTE}], model, tools, fmt, trace, purpose, retried=True)
        return {"role": "assistant", "content": ""}  # cut off twice: empty, so the caller records a malformed reply
    return resp["message"]


def chat_json(messages, trace=None, purpose="", model=None):
    """A chat turn with format=json; returns (parsed dict or None, raw text). A reply that is not a JSON object
    is flagged malformed in the trace, also when it is replayed from the cache, so reuse is never silent."""
    text = chat(messages, model=model, fmt="json", trace=trace, purpose=purpose).get("content") or ""
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text)  # some models fence JSON despite the instruction
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        value = None
    if not isinstance(value, dict):
        if trace:
            trace[-1].update(malformed=True, reply=text[:200])
        return None, text
    return value, text
