"""The OpenRouter provider and parallel workers (DECISIONS D67), dry: the network is never called."""
import json
import urllib.request

import pytest

import run_all
from stichtag.agent import llm, openrouter
from stichtag.core.pipeline import plan_case


@pytest.fixture(autouse=True)
def no_network(monkeypatch, tmp_path):
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: pytest.fail("network call in a dry test"))
    monkeypatch.setattr(openrouter, "SPEND", tmp_path / "spend.json")
    monkeypatch.setenv("OPENROUTER_API_KEY", "dry-test-key")


def test_messages_convert_with_images_tool_ids_and_results():
    msgs = [{"role": "user", "content": "look", "images": ["QUJD"]},
            {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "a", "arguments": {"x": 1}}},
                                                                {"function": {"name": "b", "arguments": "{}"}}]},
            {"role": "tool", "tool_name": "a", "content": "done"}]
    out = openrouter.convert(msgs)
    assert out[0]["content"][1]["image_url"]["url"] == "data:image/jpeg;base64,QUJD"
    assert [c["id"] for c in out[1]["tool_calls"]] == ["call_1_0", "call_1_1"] and out[1]["tool_calls"][0]["function"]["arguments"] == '{"x": 1}'
    assert out[2]["tool_call_id"] == "call_1_0" and out[3] == {"role": "tool", "tool_call_id": "call_1_1", "content": "not executed"}
    back = openrouter.message_from({"content": None, "tool_calls": [{"function": {"name": "a", "arguments": '{"x": 2}'}}]})
    assert back == {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "a", "arguments": {"x": 2}}}]}


def test_missing_key_and_spend_limit_stop_loudly(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY")
    with pytest.raises(openrouter.ProviderStop):
        openrouter.key()
    assert openrouter.LIMIT_USD == 4.7  # D80: $4.80 less a $0.10 margin
    openrouter.SPEND.write_text(json.dumps({"total_usd": 4.695, "calls": 1, "by_model": {}}), encoding="utf-8")
    with pytest.raises(openrouter.SpendStop):
        openrouter.check_budget()
    assert issubclass(openrouter.SpendStop, BaseException) and not issubclass(openrouter.SpendStop, Exception)


def test_chat_records_tokens_and_cost_caches_and_never_writes_the_key(monkeypatch, tmp_path):
    monkeypatch.setattr(llm, "LOCAL", False)
    monkeypatch.setattr(llm, "CACHE", tmp_path / "cache")
    calls = []
    monkeypatch.setattr(openrouter, "post", lambda payload, t: calls.append(payload) or {
        "model": "m", "choices": [{"message": {"content": '```json\n{"ok": true}\n```'}}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 7, "cost": 0.00002}})
    trace = []
    value, _ = llm.chat_json([{"role": "user", "content": "hi"}], trace=trace, model="anthropic/claude-haiku-5.5")
    again, _ = llm.chat_json([{"role": "user", "content": "hi"}], trace=trace, model="anthropic/claude-haiku-5.5")
    assert value == again == {"ok": True} and len(calls) == 1  # the second answer came from the cache
    assert trace[0]["prompt_eval_count"] == 100 and trace[0]["cost_usd"] == 0.00002 and trace[1]["cached"]
    assert calls[0]["response_format"] == {"type": "json_object"} and calls[0]["temperature"] == 0
    assert openrouter.spend()["total_usd"] == 0.00002
    stored = " ".join(p.read_text(encoding="utf-8") for p in (tmp_path / "cache").rglob("*.json"))
    assert "dry-test-key" not in stored and "dry-test-key" not in json.dumps(trace)


def test_parallel_workers_checkpoint_exactly_once_and_stop_on_spend(tmp_path):
    ids = ["case_36", "case_37", "case_38", "case_41", "case_43", "case_44"]
    solver = lambda c: (plan_case(c)[0], {"case_id": c})
    done = run_all.run(ids[:4], checkpoint=tmp_path / "rows.jsonl", traces=tmp_path / "t", solver=solver, workers=3)
    lines = (tmp_path / "rows.jsonl").read_text(encoding="utf-8").splitlines()
    assert sorted(done) == sorted(ids[:4]) and len(lines) == 4

    def broke(c):
        raise openrouter.SpendStop("spend limit reached")
    done = run_all.run(ids, checkpoint=tmp_path / "rows.jsonl", traces=tmp_path / "t", solver=broke, workers=3)
    assert sorted(done) == sorted(ids[:4])  # nothing new checkpointed; case_43 and case_44 wait for the resume
    assert "spend limit reached" in (tmp_path / "run_all.log").read_text(encoding="utf-8")


def test_a_reply_cut_off_at_its_cap_is_never_parsed_and_is_retried(monkeypatch, tmp_path):  # D70
    monkeypatch.setattr(llm, "LOCAL", False)
    monkeypatch.setattr(llm, "CACHE", tmp_path / "cache")
    replies = iter([("length", '{"questions": []}'), ("stop", '{"questions": [{"id": "q1"}]}'),  # cut-off text that parses
                    ("length", '{"a": 1, "b": ['), ("max_tokens", '{"a": 1}')])
    sent = []

    def post(payload, t):
        finish, text = next(replies)
        sent.append(payload)
        return {"model": "m", "choices": [{"message": {"content": text}, "finish_reason": finish}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 400, "cost": 0.0001}}
    monkeypatch.setattr(openrouter, "post", post)
    trace = []
    value, _ = llm.chat_json([{"role": "user", "content": "q"}], trace=trace, purpose="vision_questions")
    assert value == {"questions": [{"id": "q1"}]}  # the retry's answer, never the cut-off one
    assert trace[0]["truncated"] and sent[1]["messages"][-1]["content"] == llm.TRUNCATED_NOTE
    assert sent[0]["reasoning"] == {"effort": "low"} and sent[0]["max_tokens"] == llm.JUDGE_CAP  # D71: judgment role
    assert sent[0]["provider"] == {"order": ["Anthropic"], "allow_fallbacks": False}
    value, _ = llm.chat_json([{"role": "user", "content": "other"}], trace=trace, purpose="writer")
    assert value is None and trace[-1]["malformed"]  # cut off twice: malformed, so the caller retries or falls back
    assert sent[2]["reasoning"] == {"enabled": False}  # D71: no reasoning for the writer


def test_a_transient_402_is_retried_while_credit_remains(monkeypatch):  # D80
    import io
    import urllib.error
    calls = []

    def urlopen(req, timeout=None):
        calls.append(1)
        if len(calls) == 1:
            raise urllib.error.HTTPError(req.full_url, 402, "Payment Required", {}, io.BytesIO(b"{}"))
        return io.BytesIO(json.dumps({"choices": [{"message": {"content": "ok"}}], "usage": {}}).encode())
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(openrouter, "account_usage", lambda: {"total_credits": 5.0, "total_usage": 2.5})
    monkeypatch.setattr(openrouter.time, "sleep", lambda s: None)
    assert openrouter.post({"model": "m", "messages": []}, lambda: 10)["choices"][0]["message"]["content"] == "ok"
    calls.clear()
    monkeypatch.setattr(openrouter, "account_usage", lambda: {"total_credits": 5.0, "total_usage": 4.9})
    with pytest.raises(openrouter.SpendStop):
        openrouter.post({"model": "m", "messages": []}, lambda: 10)
