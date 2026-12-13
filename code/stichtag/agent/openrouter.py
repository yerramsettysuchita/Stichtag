"""OpenRouter provider (DECISIONS D67): the OpenAI-compatible chat endpoint, used when STICHTAG_PROVIDER=openrouter.

- The key comes only from the OPENROUTER_API_KEY environment variable. It is sent in the request header and never
  written to any file, log or trace. A missing or rejected key stops the run loudly (ProviderStop).
- Messages are converted from the Ollama shape the pipeline uses: images become image_url parts, tool calls get
  deterministic ids, and every tool result is matched to its call.
- Rate-limit and overload errors (408, 429, 5xx, 529, transport) are retried with exponential backoff, honouring Retry-After.
- Every call's cost (usage.cost) is added to code/runs/spend.json. A call that could take the total past
  STICHTAG_SPEND_LIMIT_USD (default $4.70) is refused with SpendStop, which per-item fallbacks cannot swallow.
"""
import http.client
import json
import os
import random
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "anthropic/claude-haiku-5.5"
# D78/D80: the account holds $5; refine must not stop halfway; $0.10 margin for calls the ledger may have missed
LIMIT_USD = float(os.environ.get("STICHTAG_SPEND_LIMIT_USD", "4.7"))
RESERVE_USD = 0.01  # a generous upper bound for one call, so the limit is never crossed
SPEND = Path(__file__).resolve().parents[2] / "runs" / "spend.json"
RETRYABLE, TRIES = {408, 429, 500, 502, 503, 504, 529}, 6
_lock = threading.Lock()


class SpendStop(BaseException):
    """The spend limit would be passed: the whole run stops (BaseException, so no per-item fallback catches it)."""


class ProviderStop(BaseException):
    """The key is missing or rejected, or credits are exhausted: the whole run stops with a clear message."""


def key():
    value = os.environ.get("OPENROUTER_API_KEY")
    if not value:
        raise ProviderStop("OPENROUTER_API_KEY is not set. Export it in the environment; it is never written to any file.")
    return value


def _retry(fn, tries=200):
    """Windows refuses to open or replace a file another process is replacing; wait briefly and try again (D79)."""
    for attempt in range(tries):
        try:
            return fn()
        except PermissionError:
            if attempt == tries - 1:
                raise
            time.sleep(0.02)


def spend():
    """{"total_usd", "calls", "by_model"} spent so far by every run (code/runs/spend.json)."""
    if not SPEND.exists():
        return {"total_usd": 0.0, "calls": 0, "by_model": {}}
    return _retry(lambda: json.loads(SPEND.read_text(encoding="utf-8")))


def add_spend(cost, model):
    """Add one call's cost under a thread lock and a cross-process lock file, so parallel runs never lose an update."""
    SPEND.parent.mkdir(parents=True, exist_ok=True)
    lockfile = SPEND.with_suffix(".lock")
    with _lock:
        for _ in range(500):  # cross-process: whoever creates the lock file owns the update (at most ~10 s of waiting)
            try:
                fd = os.open(lockfile, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                break
            except FileExistsError:
                if time.time() - lockfile.stat().st_mtime > 30:  # a stale lock from a killed process
                    lockfile.unlink(missing_ok=True)
                time.sleep(0.02)
        else:
            fd = None
        try:
            s = spend()
            s["total_usd"] = round(s["total_usd"] + cost, 6)
            s["calls"] += 1
            s["by_model"][model] = round(s["by_model"].get(model, 0.0) + cost, 6)
            tmp = SPEND.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(s, indent=1), encoding="utf-8")
            _retry(lambda: os.replace(tmp, SPEND))
        finally:
            if fd is not None:
                os.close(fd)
                lockfile.unlink(missing_ok=True)


def check_budget():
    total = spend()["total_usd"]
    if total + RESERVE_USD > LIMIT_USD:
        raise SpendStop(f"spend limit: ${total:.4f} spent; the next call could pass the ${LIMIT_USD:.2f} limit. Stopped.")


def convert(messages):
    """Ollama-shaped messages to OpenAI-shaped ones (images, tool call ids, tool results)."""
    out, pending = [], []
    for i, m in enumerate(messages):
        if m["role"] != "tool" and pending:  # a tool call that got no result still needs one
            out += [{"role": "tool", "tool_call_id": p, "content": "not executed"} for p in pending]
            pending = []
        if m["role"] == "tool":
            out.append({"role": "tool", "tool_call_id": pending.pop(0) if pending else f"call_{i}_0",
                        "content": m.get("content") or ""})
            continue
        content = m.get("content") or ""
        if m.get("images"):
            content = [{"type": "text", "text": content}] + [{"type": "image_url", "image_url": {
                "url": f"data:image/jpeg;base64,{img}"}} for img in m["images"]]
        msg = {"role": m["role"], "content": content}
        if m.get("tool_calls"):
            calls = []
            for j, c in enumerate(m["tool_calls"]):
                fn = c.get("function") or {}
                args = fn.get("arguments")
                calls.append({"id": f"call_{i}_{j}", "type": "function", "function": {
                    "name": fn.get("name") or "", "arguments": args if isinstance(args, str) else json.dumps(args or {})}})
            msg["tool_calls"], pending = calls, [c["id"] for c in calls]
        out.append(msg)
    return out + [{"role": "tool", "tool_call_id": p, "content": "not executed"} for p in pending]


def message_from(choice):
    """An OpenAI response message back in the Ollama shape the pipeline reads."""
    msg = {"role": "assistant", "content": choice.get("content") or ""}
    calls = []
    for c in choice.get("tool_calls") or []:
        fn = c.get("function") or {}
        try:
            args = json.loads(fn.get("arguments") or "{}")
        except json.JSONDecodeError:
            args = fn.get("arguments")
        calls.append({"function": {"name": fn.get("name"), "arguments": args}})
    if calls:
        msg["tool_calls"] = calls
    return msg


def post(payload, timeout_left):
    """The response JSON. Retries rate limits and overloads with backoff; stops the run on key or credit errors."""
    body = json.dumps(dict(payload, usage={"include": True})).encode("utf-8")
    for attempt in range(TRIES):
        check_budget()
        wait = min(60.0, 2.0 ** attempt + random.random())
        try:
            req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {key()}",
                                                                 "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout_left()) as r:
                out = json.load(r)
            if out.get("error"):
                code = (out["error"] or {}).get("code")
                if code in RETRYABLE and attempt < TRIES - 1:
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"openrouter error: {str(out['error'])[:300]}")
            return out
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise ProviderStop(f"OpenRouter rejected the key or the model (HTTP {e.code}); stopped.") from None
            if e.code == 402:  # D80: a 402 can be transient; stop only if the account itself has (almost) no credit left
                real = account_usage()
                left = None if real is None else real["total_credits"] - real["total_usage"]
                if left is None or left < 0.20 or attempt == TRIES - 1:
                    raise SpendStop(f"OpenRouter credits are exhausted (HTTP 402; ${left if left is not None else 0:.2f} left); "
                                    "stopped.") from None
                time.sleep(wait)
                continue
            if e.code not in RETRYABLE or attempt == TRIES - 1:
                raise RuntimeError(f"openrouter HTTP {e.code}: {e.read()[:300]!r}") from None
            wait = float(e.headers.get("Retry-After") or wait)
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
            if attempt == TRIES - 1:
                raise RuntimeError(f"openrouter unreachable after {TRIES} tries: {e}") from None
        time.sleep(min(wait, 60.0))
    raise RuntimeError("openrouter: no answer")


def account_usage():
    """The account's real usage and credits from OpenRouter's credits endpoint (D80), or None if it cannot be read."""
    try:
        req = urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": f"Bearer {key()}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r).get("data") or {}
        return {"total_usage": float(data.get("total_usage") or 0.0), "total_credits": float(data.get("total_credits") or 0.0)}
    except Exception:
        return None


def account_line():
    """One line: the real account usage next to the ledger total (printed before refine starts)."""
    real, ledger = account_usage(), spend()["total_usd"]
    if real is None:
        return f"OpenRouter account usage unavailable; ledger ${ledger:.4f} (stop at ${LIMIT_USD:.2f})"
    return (f"OpenRouter account usage ${real['total_usage']:.4f} of ${real['total_credits']:.2f} credits; "
            f"ledger ${ledger:.4f} (difference ${real['total_usage'] - ledger:+.4f}); stop at ledger ${LIMIT_USD:.2f}")
