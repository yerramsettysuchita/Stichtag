"""One test per non-confirmed status, each from a real case that three fresh subagents also labelled (D63)."""
from stichtag.core.pipeline import plan_case


def metric(case_id, ad, scope):
    return next(m for m in plan_case(case_id)[0]["decision_metrics_json"] if (m["ad_variant_id"], m["scope"]["scope_id"]) == (ad, scope))


def test_projected_block_forecast_case_54():  # 3/3 subagent votes: projected
    p = metric("case_54", "ad_41", "scope_336")["primary"]
    assert p["status"] == "projected" and p["value"] == 11


def test_unavailable_settled_zero_case_55():  # 3/3 votes: unavailable (final count settled at 0 by the cutoff)
    p = metric("case_55", "ad_46", "scope_338")["primary"]
    assert p["status"] == "unavailable" and p["value"] is None


def test_partial_window_worst_case_case_642():  # user decision D13/case_642: partial_window; 3/3 votes said pending
    s = metric("case_642", "ad_191", "scope_1462")["secondary"]
    assert s["status"] == "partial_window" and s["value"] == 2.0 and s["meets_limit"] is True
