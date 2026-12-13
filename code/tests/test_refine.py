"""Auditor, critic and refine loop (DECISIONS D53-D55), offline with a mock model."""
import json

import refine
import run_all
from stichtag.agent import agent, critic, llm
from stichtag.quality import auditor, facts, writer
from stichtag.core.pipeline import plan_case


def templated(case_id, **over):
    row = agent.fallback_plan(case_id)[0]
    return dict(writer.template(row, facts.build(case_id, row)), **over)


def test_auditor_explains_judged_diffs_and_flags_unexplained_ones():
    base = auditor.load_baseline()
    judged = plan_case("case_93", spec_overrides={"compliant_ads": ["ad_214"]})[0]
    lines = [{"type": "case", "case_id": "case_93"},
             {"type": "tool", "tool": "plan_allocation", "result": {"status": "OK", "judgments": {"compliant_ads": ["ad_214"]}}}]
    assert auditor.explain_diff("case_93", judged, lines, base.get("case_93")) is None
    assert "no recorded judgment" in auditor.explain_diff("case_93", judged, lines[:1], base.get("case_93"))
    assert auditor.consistency({c: plan_case(c)[0] for c in ("case_36", "case_37", "case_38")}) == {}


def test_critic_never_approves_an_invalid_row_and_drops_ungrounded_objections(monkeypatch):
    replies = iter([{"verdict": "approve", "objections": []},
                    {"verdict": "object", "objections": [{"field": "allocation", "source_id": "made_up_9"},
                                                         {"field": "tone", "source_id": "case_37"},
                                                         {"field": "rationale", "source_id": "case_37", "objection": "x"}]}])
    monkeypatch.setattr(llm, "chat_json", lambda *a, **k: (next(replies), ""))
    good = templated("case_37")
    broken = dict(good, unallocated_budget_usd=good["unallocated_budget_usd"] + 1)
    out = critic.review("case_37", broken, {}, [])
    assert out["verdict"] == "object" and out["objections"][0]["objection"].startswith("budget_reconciles")
    out = critic.review("case_37", good, {}, [])
    assert out["verdict"] == "object" and out["dropped"] == 2 and [o["field"] for o in out["objections"]] == ["rationale"]


def test_refine_keeps_only_revisions_that_pass_the_hard_checks(monkeypatch, tmp_path):
    monkeypatch.setattr(critic, "review", lambda *a: {"verdict": "object", "dropped": 0,
                                                      "objections": [{"field": "rationale", "source_id": "case_37"}]})
    good = templated("case_37")
    bad = dict(good, allocations_json=[], unallocated_budget_usd=good["unallocated_budget_usd"] + 999)
    monkeypatch.setattr(refine, "revise", lambda c, f: (bad, {"case_id": c, "events": [], "llm_calls": []}))
    row, lines, rounds, extra = refine.refine_case("case_37", good, [], auditor.load_baseline().get("case_37"), {})
    assert row == good and [r["accepted"] for r in rounds] == [False, False]
    monkeypatch.setattr(refine, "revise", lambda c, f: (good, {"case_id": c, "events": [], "llm_calls": []}))
    row, lines, rounds, extra = refine.refine_case("case_37", good, [], auditor.load_baseline().get("case_37"), {})
    assert rounds[0]["accepted"] and not rounds[0]["changed"]


def test_refine_run_reports_rounds_and_rewrites_traces(monkeypatch, tmp_path):
    monkeypatch.setattr(critic, "review", lambda c, row, t, calls: calls.append({"llm": "critic", "model": "m", "prompt_eval_count": 5,
                                                                              "eval_count": 1}) or {"verdict": "approve", "objections": [], "dropped": 0})
    ids = ["case_37", "case_93"]  # case_93 is a compliance case: always reviewed
    traces = tmp_path / "traces"
    for c in ids:
        run_all.save_trace(c, {"case_id": c, "events": [], "llm_calls": [], "claims": {"claims": []},
                               "fallback_judgments": agent.fallback_plan(c)[1]}, traces)
    rows, summary = refine.refine({c: templated(c) for c in ids}, traces, tmp_path / "audit.md", "test", tmp_path / "done.jsonl")
    assert summary["rounds"][1]["approved"] == summary["flagged"] >= 1 and summary["failing_final"] == {}
    lines = [json.loads(x) for x in (traces / "case_93.jsonl").read_text(encoding="utf-8").splitlines()]
    assert any(x["type"] == "refine" for x in lines) and any(x.get("llm") == "critic" for x in lines)
    assert "## Critic rounds" in (tmp_path / "audit.md").read_text(encoding="utf-8")


def test_refine_stops_at_the_deadline_and_keeps_pass1(monkeypatch, tmp_path):  # D57
    from datetime import datetime, timedelta
    monkeypatch.setattr(critic, "review", lambda c, row, t, calls: calls.append({"llm": "critic", "model": "m"}) or
                        {"verdict": "object", "dropped": 0, "objections": [{"field": "rationale", "source_id": c}]})
    ids, traces = ["case_64", "case_93"], tmp_path / "traces"  # two compliance cases: both flagged
    pass1 = {c: templated(c) for c in ids}
    for c in ids:
        run_all.save_trace(c, {"case_id": c, "events": [], "llm_calls": [], "claims": {"claims": []},
                               "fallback_judgments": agent.fallback_plan(c)[1]}, traces)
    original = {c: (traces / f"{c}.jsonl").read_text(encoding="utf-8") for c in ids}
    changed = dict(pass1["case_64"], rationale=pass1["case_64"]["rationale"] + " ")
    calls = []

    def revise_then_expire(c, f):  # the first revision is kept, then the deadline passes
        calls.append(c)
        monkeypatch.setattr(refine, "past", lambda stop_at: True)
        return changed, {"case_id": c, "events": [], "llm_calls": []}
    monkeypatch.setattr(refine, "revise", revise_then_expire)
    monkeypatch.setattr(refine, "past", lambda stop_at: False)
    rows, summary = refine.refine(dict(pass1), traces, tmp_path / "a.md", "t", tmp_path / "d.jsonl",
                                  datetime.now().astimezone() + timedelta(hours=1))
    assert summary["stopped"] and rows == pass1  # every case keeps its pass-1 row
    for c in ids:
        lines = (traces / f"{c}.jsonl").read_text(encoding="utf-8")
        assert lines.startswith(original[c]) and ("restored_pass1" in lines) == (c in calls)
    assert "audited pass-1 output" in (tmp_path / "a.md").read_text(encoding="utf-8")


def test_no_runtime_file_reads_baselines():  # D88: the auditor computes the rules-path plan live
    from pathlib import Path
    code = Path(run_all.__file__).resolve().parent
    runtime = list((code / "stichtag").rglob("*.py")) + [code / n for n in ("run_all.py", "refine.py", "main.py", "evaluation/main.py")]
    assert not [p.name for p in runtime if "baselines" in p.read_text(encoding="utf-8")]
    assert auditor.load_baseline().get("case_37") == plan_case("case_37")[0]
