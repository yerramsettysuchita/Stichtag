"""Phase 2A guards that need no model: label isolation, grounding, judgment checks, claim guard, fallback."""
from pathlib import Path

from stichtag.agent import agent, llm, spec_llm
from stichtag.core.pipeline import plan_case

PACKAGE = Path(agent.__file__).resolve().parents[1]  # stichtag/ (agent.py now lives in stichtag/agent/)


def test_dev_labels_are_never_read_at_runtime():
    """No runtime file (stichtag/, prompts included) names gold/ or any file in it (D87)."""
    sources = list(PACKAGE.rglob("*.py")) + list(PACKAGE.rglob("*.md"))
    names = ("compliance_dev_labels", "extra_gold", "independent_gold", "gold/", '"gold"', "sample_templates.json")
    assert sources and not [p for p in sources if any(n in p.read_text(encoding="utf-8") for n in names)]


def test_grounding_rejects_numbers_the_question_does_not_state():
    q = "The shared cap published and effective on 2026-09-29 was $133. Two are unresolved."
    assert spec_llm.grounded("shared_caps", [{"ads": ["ad_1"], "cap_usd": 133, "effective_on": "2026-09-29"}], q)
    assert not spec_llm.grounded("shared_caps", [{"ads": ["ad_1"], "cap_usd": 140, "effective_on": "2026-09-29"}], q)
    assert spec_llm.grounded("audit_cohort", {"known": 2, "unresolved": 2, "denominator": 133}, q)  # "Two" counts as 2
    assert not spec_llm.grounded("terms_effective_on", "2026-10-01", q)
    assert spec_llm.norm("test_setup_fee_usd", 0) is None  # the regex default $0 means "not stated"


def test_plan_allocation_checks_judgments_and_claims():
    run = agent.Run("case_93")
    run.claims = {}  # offline: no claim check
    assert run.plan(None, None)["violations"][0].startswith("compliance_unresolved")
    assert run.plan(["ad_999"], None)["violations"][0].startswith("unknown_ads")
    assert run.plan(["ad_214"], None)["violations"][0].startswith("compliance_not_decided")  # D49
    run.events.append({"tool": "decide_compliance", "args": {}, "result": {"compliant_ads": ["ad_214"]}})
    assert run.plan(["ad_214", "ad_215"], None)["violations"][0].startswith("not_approved")
    ok = run.plan(["ad_214"], None)
    assert ok["status"] == "OK" and ok["allocations"] == [{"ad_variant_id": "ad_214", "scope_id": "scope_1108", "allocation_usd": 155}]
    other = agent.Run("case_37")
    other.claims = {}
    assert other.plan(["ad_98"], None)["violations"][0].startswith("judgment_not_needed")
    other.claims = {"contradicted_record_ids": ["outcome-report_2768"]}  # pretend ad_98's own record backed a false claim
    assert any(v.startswith("claim_driven") for v in other.plan(None, None)["violations"])


def test_model_failure_falls_back_to_the_rules_plan(monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("ollama unreachable")
    monkeypatch.setattr(llm, "chat", broken)
    row, trace = agent.run_case("case_37")
    assert trace["fallback"] and "ollama unreachable" in trace["fallback_reason"]
    assert row == plan_case("case_37")[0]
