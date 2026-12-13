"""One test per trap in docs/AUDIT.md ('10 most important traps'), each built from real case_ids."""
from decimal import Decimal
from functools import lru_cache

from stichtag.core import engine
from stichtag.core.ledger import build_ledger, check_sealed, requests
from stichtag.core.pipeline import plan_case
from stichtag.agent.spec import extract_spec


@lru_cache(maxsize=None)
def plan(case_id):
    return plan_case(case_id)[0]


def metric(case_id, ad, scope):
    return next(m for m in plan(case_id)["decision_metrics_json"]
                if m["ad_variant_id"] == ad and m["scope"]["scope_id"] == scope)


def allocations(case_id):
    return {(a["ad_variant_id"], a["scope"]["scope_id"]): a["allocation_usd"] for a in plan(case_id)["allocations_json"]}


def test_trap01_nothing_after_as_of_enters_the_ledger():
    ledger = build_ledger("case_01")  # secondary-report_05 (0/28) is published 06-08, after the 06-05 cutoff
    snaps = ledger.secondary["delivery_04"]["seven_day_uninstall_rate"]
    assert [s["source_id"] for s in snaps] == ["secondary-report_04"]
    assert all(check_sealed(build_ledger(cid)) == [] for cid in requests())


def test_trap02_pending_is_reported_but_never_funded():
    pending = metric("case_01", "ad_12", "scope_29")
    assert (pending["secondary"]["status"], pending["secondary"]["value"], pending["secondary"]["meets_limit"]) == ("pending", None, None)
    assert ("ad_12", "scope_29") not in allocations("case_01")
    assert allocations("case_19") == {("ad_82", "scope_74"): 81}  # cheaper ad_84 waits for its substitution report


def test_trap03_latest_snapshot_of_record_not_the_largest():
    assert metric("case_54", "ad_41", "scope_336")["qualifying_outcomes"] == 108   # signed review, not cumulative 228
    assert metric("case_164", "ad_01", "scope_400")["qualifying_outcomes"] == 23   # signed reconciliation, not dashboard 27


def test_trap04_ineligible_scopes_never_appear_or_get_money():
    scopes = {m["scope"]["scope_id"] for m in plan("case_02")["decision_metrics_json"]}
    assert scopes == {"scope_40", "scope_54"}  # scope_35 holds the '30 Chicago requests' (delivery_20) but is ineligible
    assert allocations("case_02") == {("ad_05", "scope_54"): 77, ("ad_04", "scope_40"): 77}
    assert plan("case_02")["unallocated_budget_usd"] == 17


def test_trap05_stacked_caps_and_zero_ad_limits():
    assert allocations("case_16") == {("ad_69", "scope_93"): 30, ("ad_70", "scope_121"): 89, ("ad_70", "scope_93"): 45}
    assert plan("case_16")["unallocated_budget_usd"] == 36
    assert allocations("case_35") == {("ad_76", "scope_126"): 50}  # cheaper ad_75 has a $0 limit
    assert plan("case_35")["unallocated_budget_usd"] == 20


def test_trap06_limit_versions_in_force_at_as_of():
    ledger = build_ledger("case_121")
    assert engine.current_limit(ledger.limits[("scope_319", "ad_92")])["limit_id"] == "ad-limit_58"
    assert "ad-limit_59" not in {l["limit_id"] for l in ledger.limits[("scope_319", "ad_92")]}  # effective 09-24 > 09-23
    ledger = build_ledger("case_82")  # ad-limit_492 is announced 10-06 but effective 10-10
    assert [l["limit_id"] for l in ledger.limits[("scope_1381", "ad_135")]] == ["ad-limit_489", "ad-limit_490"]


def test_trap07_funnel_and_deck_counts_are_not_outcomes():
    assert metric("case_37", "ad_97", "scope_655")["qualifying_outcomes"] == 88  # the deck credits it with 154
    assert set(allocations("case_37")) == {("ad_98", "scope_655"), ("ad_98", "scope_656")}
    assert metric("case_22", "ad_98", "scope_23")["qualifying_outcomes"] == 10   # install leader, 10 fulfilled orders
    assert ("ad_98", "scope_23") not in allocations("case_22")


def test_trap08_ab_credit_and_pooling():
    arms = engine.arm_results(build_ledger("case_219"), "ab-test_219")
    treatment = arms["arm_02"]["pool"]  # refill delivery_541 (ineligible scope_139) must not join the arm
    assert (treatment["deliveries"], treatment["excluded_deliveries"]) == (["delivery_540"], ["delivery_541"])
    assert (arms["arm_02"]["primary"]["value"], arms["arm_01"]["primary"]["value"]) == (11.0, 8.46)  # D22 floats
    finding = {c["comparison_id"]: c for c in plan("case_32")["comparisons_json"] if c["status"] == "analyzed"}
    assert finding["ab-test_32"]["isolates_single_change"] is False  # cup composition AND flavor changed
    assert engine.isolates_single_change("The attachment changed from video to text only.")


def test_trap09_numbers_hidden_in_question_text():
    spec = extract_spec(requests()["case_82"])
    assert [(c.cap_usd, c.effective_on.isoformat()) for c in spec.shared_caps] == [(Decimal(133), "2026-09-29"), (Decimal(110), "2026-10-05")]
    assert allocations("case_82") == {("ad_135", "scope_1381"): 72, ("ad_136", "scope_1382"): 38}
    test = next(c for c in plan("case_121")["comparisons_json"] if c["status"] == "proposed")
    assert (test["estimated_cost_usd"], test["available_for_test_usd"], test["fits_budget"]) == (60, 62, True)
    quote = next(c for c in plan("case_50")["comparisons_json"] if c["status"] == "proposed")
    assert (quote["result_date"], quote["fits_deadline"]) == ("2026-01-31", True)
    assert metric("case_36", "ad_09", "scope_1379")["primary"]["value"] == 4819.36  # 280 x $22 - $1,340.64


def test_trap10_precision_rules():
    assert engine.pround(82, 16) == 5.12  # D22: binary-exact half rounds to even
    assert engine.pround(79.45, 10) == 7.95  # D22: 7.945 is not exact in binary; plain Python gives 7.95
    assert metric("case_02", "ad_02", "scope_40")["primary"]["value"] == 5.12
    assert metric("case_70", "ad_93", "scope_351")["primary"]["value"] == 7.95
    floor_hit = [m for m in plan("case_25")["decision_metrics_json"] if m["secondary"]["value"] == 94.0]
    assert floor_hit and all(m["secondary"]["meets_limit"] is True for m in floor_hit)  # '>= 94' is inclusive
    zero, blank = metric("case_24", "ad_107", "scope_38"), metric("case_24", "ad_112", "scope_38")
    assert (zero["secondary"]["value"], zero["secondary"]["status"]) == (0.0, "confirmed")   # measured zero
    assert (blank["secondary"]["value"], blank["secondary"]["status"]) == (None, "pending")  # not reported yet
    test = next(c for c in plan("case_636")["comparisons_json"] if c["status"] == "proposed")
    assert (plan("case_636")["unallocated_budget_usd"], test["available_for_test_usd"], test["estimated_cost_usd"]) == (60, 60, 50)
