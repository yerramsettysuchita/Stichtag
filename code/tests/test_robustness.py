"""One bad model answer, a failing tool or a dead server fails only its own item (D41). Mock LLM, no Ollama."""
import json

import run_all
from stichtag.agent import agent, claims, compliance, llm, spec_llm
from stichtag.core import counters
from stichtag.quality import writer
from stichtag.core.ledger import build_ledger
from stichtag.core.pipeline import plan_case
from stichtag.agent.spec import extract_spec

# The two malformed shapes qwen3:8b really produced for shared caps in the Phase 2A spec run.
GARBLED_KEY = [{"ads": ["ad_135", "ad_136"], "cap_usd": 133, "effective_on": "2026-09-29"},
               {"ads": ["ad_135", "ad_136"], "cap_us,": 110, "effective_on": "2026-10-05"}]
ARRAYS = [["ad_135", "ad_136", "133", "2026-09-29"], ["ad_135", "ad_136", "110", "2026-10-05"]]


def replies(monkeypatch, *answers, target="chat_json"):
    it = iter(answers)
    if target == "chat_json":
        monkeypatch.setattr(llm, "chat_json", lambda *a, **k: (lambda r: (r if isinstance(r, dict) else None, json.dumps(r)))(next(it)))
    else:
        monkeypatch.setattr(llm, "chat", lambda *a, **k: next(it))


def test_spec_survives_the_real_malformed_answers(monkeypatch):
    ledger = build_ledger("case_82")
    counters.reset()
    replies(monkeypatch, {"shared_caps": GARBLED_KEY}, {"shared_caps": ARRAYS})
    r = spec_llm.extract(ledger.request, extract_spec(ledger.request), spec_llm.metrics_of(ledger))
    assert {"field": "shared_caps", "value": GARBLED_KEY, "why": "malformed"} in r["rejected"]
    assert counters.report()["spec_field"]["rejected_malformed"] == 1  # shared_caps; the regex value is kept


def test_vision_and_compliance_survive_failures(monkeypatch):
    assert "unavailable" in compliance.describe("media/missing/no-such-file.mp4", 1000)["visible"]  # ffmpeg fails
    replies(monkeypatch, {"decisions": "yes"}, {"decisions": [{"ad_id": 5}, "ad_214", {"ad_id": "ad_214", "complies": True, "source_ids": "x"}]})
    assert compliance.judge("case_64")["compliant_ads"] == []
    assert compliance.judge("case_64")["compliant_ads"] == []  # ad_214 is not a candidate here
    monkeypatch.setattr(llm, "chat_json", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("ollama down")))
    out = compliance.judge("case_64")
    assert out["compliant_ads"] is None and "ollama down" in out["error"]


def test_claim_check_survives_wrong_types(monkeypatch):
    ledger = build_ledger("case_37")
    replies(monkeypatch, {"claims": ["text", {"label": 3}, {"label": "contradicted", "source_ids": "outcome-report_2773"}]})
    out = claims.check(ledger, "F01_deck_claim")
    assert out["claims"][0]["label"] == "unverifiable" and out["contradicted_record_ids"] == []
    monkeypatch.setattr(llm, "chat_json", lambda *a, **k: (_ for _ in ()).throw(TimeoutError("slow")))
    assert "slow" in claims.check(ledger, "F01_deck_claim")["error"]


def test_agent_survives_unknown_tools_bad_arguments_and_failing_tools(monkeypatch):
    call = lambda name, args: {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": name, "arguments": args}}]}
    monkeypatch.setattr(agent.spec_llm, "extract", lambda *a, **k: (_ for _ in ()).throw(KeyError("cap_usd")))
    monkeypatch.setattr(agent.claims, "check", lambda *a: {"claims": [], "contradicted_record_ids": []})
    monkeypatch.setattr(agent.compliance, "decide", lambda *a: {"needed": True, "compliant_ads": ["ad_214"]})
    replies(monkeypatch, call("delete_everything", {}), call("extract_spec", "{not json"), call("plan_allocation", {"compliant_ads": "ad_214"}),
            {"role": "assistant", "content": "", "tool_calls": [{"oops": 1}]}, call("decide_compliance", {}),
            call("plan_allocation", {"compliant_ads": ["ad_214"]}), target="chat")
    row, trace = agent.run_case("case_93")
    results = [e["result"] for e in trace["events"] if not e.get("forced")]
    assert "unknown tool" in results[0]["error"] and "failed" in results[1]["error"]
    assert results[2]["violations"][0].startswith("bad_arguments") and not trace["fallback"]
    assert row["allocations_json"][0]["ad_variant_id"] == "ad_214"


def test_agent_falls_back_when_ollama_is_down(monkeypatch):
    monkeypatch.setattr(llm, "chat", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("ollama unreachable after 3 tries")))
    row, trace = agent.run_case("case_02")
    assert trace["fallback"] and "unreachable" in trace["fallback_reason"] and row == plan_case("case_02")[0]


def test_writer_survives_wrong_types(monkeypatch):
    row = plan_case("case_636")[0]
    bad = {"rationale": ["not", "text"], "comparisons": [{"index": 0, "varied": [1, 2], "held_fixed": None}], "evidence": [{"source_id": ["x"]}]}
    replies(monkeypatch, bad, "not an object")
    out, trace = writer.write("case_636", row)
    assert trace["writer_fallback"] and trace["template_violations"] == [] and out["allocations_json"] == row["allocations_json"]


def test_cache_marks_a_reused_malformed_answer_and_never_caches_an_empty_one(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setattr(llm, "_post", lambda payload: {"message": {"role": "assistant", "content": "not json"}})
    for expect_cached in (False, True):
        trace = []
        assert llm.chat_json([{"role": "user", "content": "x"}], trace=trace)[0] is None
        assert trace[0]["malformed"] and trace[0]["cached"] is expect_cached
    monkeypatch.setattr(llm, "_post", lambda payload: {"done": True})
    try:
        llm.chat([{"role": "user", "content": "y"}])
        raise AssertionError("an answer without a message must raise")
    except RuntimeError:
        pass
    assert len(list(tmp_path.rglob("*.json"))) == 1  # only the first (malformed but well-formed HTTP) answer


def test_run_all_drops_a_torn_checkpoint_line(tmp_path):
    cp = tmp_path / "rows.jsonl"
    cp.write_text(json.dumps({"case_id": "case_70", "row": {"x": 1}}) + "\n" + '{"case_id": "case_636", "ro', encoding="utf-8")
    done = run_all.load_checkpoint(cp)
    assert list(done) == ["case_70"] and cp.read_text(encoding="utf-8").endswith("}\n")


def test_run_all_stops_when_the_model_server_is_down(tmp_path):
    down = lambda case_id: ({"case_id": case_id}, {"case_id": case_id, "fallback": True, "events": [], "llm_calls": [],
                                                   "fallback_reason": "agent error: RuntimeError('ollama unreachable after 3 tries')"})
    done = run_all.run(["case_02", "case_70", "case_636", "case_93"], tmp_path / "rows.jsonl", tmp_path / "traces", solver=down)
    assert done == {} and not (tmp_path / "rows.jsonl").exists()  # nothing checkpointed, run stopped
    assert "stopping" in (tmp_path / "run_all.log").read_text(encoding="utf-8")


def test_an_engine_failure_still_yields_a_valid_empty_row(monkeypatch):
    monkeypatch.setattr(agent, "run_case", lambda c: (_ for _ in ()).throw(RuntimeError("agent")))
    monkeypatch.setattr(agent, "fallback_plan", lambda *a: (_ for _ in ()).throw(ZeroDivisionError("engine")))
    row, trace = run_all.solve("case_70")
    assert row["allocations_json"] == [] and row["unallocated_budget_usd"] == 125 and trace["fallback"]
    assert trace["row_check"]["used"] == "empty" and run_all.row_problems(row) == []


def test_a_truncated_cache_file_is_a_miss(tmp_path, monkeypatch):
    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setattr(llm, "_post", lambda payload: {"message": {"role": "assistant", "content": "{}"}})
    llm.chat([{"role": "user", "content": "z"}])
    cached = next(tmp_path.rglob("*.json"))
    cached.write_text('{"message": {"rol', encoding="utf-8")  # a kill mid-write in an older version
    trace = []
    llm.chat([{"role": "user", "content": "z"}], trace=trace)
    assert trace[0]["cached"] is False and json.loads(cached.read_text(encoding="utf-8"))["message"]["content"] == "{}"


def test_replace_survives_a_transient_windows_file_lock(tmp_path, monkeypatch):  # D92: the flaky failure, reproduced
    from stichtag.core import fsutil
    real, fails = fsutil.os.replace, iter([True, True])  # two injected locks; a real lock after them is also retried

    def locked(src, dst):
        if next(fails, False):
            raise PermissionError(5, "Access is denied")
        return real(src, dst)
    monkeypatch.setattr(fsutil.os, "replace", locked)
    monkeypatch.setattr(fsutil.time, "sleep", lambda s: None)
    cp = tmp_path / "rows.jsonl"
    cp.write_text(json.dumps({"case_id": "case_70", "row": {"x": 1}}) + "\n" + '{"case_id": "case_636", "ro', encoding="utf-8")
    assert list(run_all.load_checkpoint(cp)) == ["case_70"]  # the torn line is dropped despite two lock errors
    assert cp.read_text(encoding="utf-8").count("\n") == 1
    monkeypatch.setattr(fsutil.os, "replace", lambda s, d: (_ for _ in ()).throw(PermissionError(5, "Access is denied")))
    try:
        fsutil.replace(tmp_path / "a", tmp_path / "b", tries=3)
        raise AssertionError("a lock that never clears must still raise")
    except PermissionError:
        pass
