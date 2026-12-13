"""The agent tool surface: JSON in and out, and propose_allocation reports the exact violation."""
import json

from stichtag.core.ledger import build_ledger, requests
from stichtag.core.pipeline import plan_case
from stichtag.agent.spec import extract_spec
from stichtag.agent.manifest import all_entries
from stichtag.agent.tools import Tools


def tools(case_id, **spec_overrides):
    ledger = build_ledger(case_id)
    return Tools(ledger, extract_spec(ledger.request).model_copy(update=spec_overrides))


def item(ad, scope, usd):
    return {"ad_variant_id": ad, "scope_id": scope, "allocation_usd": usd}


def test_every_tool_returns_json_and_engine_plans_pass_the_gate():
    for case_id in requests():
        row, _, _ = plan_case(case_id)
        t, ledger = tools(case_id), build_ledger(case_id)
        out = [t.get_brief(), t.list_eligible_scopes(), t.get_compliance_evidence(case_id)]
        out += [t.get_metrics(s["scope_id"]) for s in out[1]]
        out += [t.get_ab_test(c) for c in t.comparison_ids()] + [t.get_video_segments(d) for d in ledger.segments]
        verdict = t.propose_allocation([item(a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"])
                                        for a in row["allocations_json"]])
        json.dumps(out + [verdict])  # raises if any tool leaks a Decimal or other non-JSON value
        if case_id not in all_entries():
            assert verdict == {"status": "OK"}, (case_id, verdict)
        else:  # the creative judgment is still open, so the gate may only report that
            assert all(v.startswith("compliance_unresolved") for v in verdict.get("violations", [])), case_id


def test_propose_allocation_names_each_violation():
    assert tools("case_02").propose_allocation([item("ad_02", "scope_35", 30)])["violations"] == [
        "no_ineligible_scope: ad_02/scope_35", "no_pending_or_unavailable_funded: ad_02/scope_35"]
    assert tools("case_01").propose_allocation([item("ad_12", "scope_29", 50)])["violations"] == [
        "no_pending_or_unavailable_funded: ad_12/scope_29"]
    assert tools("case_35").propose_allocation([item("ad_75", "scope_126", 20)])["violations"] == [
        "within_ad_limit: ad_75/scope_126 20 > ad-limit_07 0.0"]
    assert tools("case_02").propose_allocation([item("ad_05", "scope_54", 150), item("ad_04", "scope_40", 77)])["violations"] == [
        "within_scope_cap: scope_54 150 > 77.0", "within_budget: 227 > budget 171"]
    assert "shared_cap: ad_135, ad_136 get 118 > 110" in tools("case_82").propose_allocation(
        [item("ad_135", "scope_1381", 80), item("ad_136", "scope_1382", 38)])["violations"]


def test_compliance_gate_and_evidence():
    plan = [item("ad_214", "scope_1108", 155)]
    assert tools("case_93").propose_allocation(plan)["violations"][0].startswith("compliance_unresolved: compliant_ads")
    assert tools("case_93", compliant_ads=["ad_214"]).propose_allocation(plan) == {"status": "OK"}
    assert tools("case_93", compliant_ads=["ad_214"]).propose_allocation([item("ad_215", "scope_1108", 155)])["violations"] == [
        "compliance: ad_215 is not in the compliant set ['ad_214']"]
    evidence = tools("case_93").get_compliance_evidence("case_93")
    assert (evidence["group"], evidence["candidate_ad_ids"]) == ("vision", ["ad_214", "ad_215"])
    assert tools("case_01").get_compliance_evidence("case_01") == {"case_id": "case_01", "in_manifest": False}
    assert "error" in tools("case_01").get_compliance_evidence("case_93")  # sealed to its own request
