"""Placeholder writing (DECISIONS D58): the model writes slots, code renders the numbers."""
from stichtag.quality import facts, slots, writer
from stichtag.core.pipeline import plan_case


def sheet(case_id):
    row = plan_case(case_id)[0]
    return row, facts.build(case_id, row)


def test_rendered_numbers_match_the_facts_exactly():
    row, f = sheet("case_636")
    s = f["slots"]
    assert s["secondary:ad_139/scope_327"] == "5%" and s["secondary:ad_142/scope_327"] == "8.33%"
    assert s["primary:ad_139/scope_327"] == "$4.21" and s["limit:secondary"] == "6%" and s["budget"] == "$150"
    m = next(x for x in f["metrics"] if x["ad"] == "ad_142")
    assert s["primary:ad_142/scope_327"] == slots.money(m["primary"]["value"]) and s["test_cost"] == "$50"
    _, f1 = sheet("case_01")
    assert f1["slots"]["window:video-segment_02"] == "00:03–00:04" and f1["slots"]["arm_primary:ab-test_01/arm_01"] == "$6"
    assert slots.money(-35.25) == "-$35.25" and slots.pct(12.5) == "12.5%" and slots.money(3.8) == "$3.80"


def test_unknown_slot_and_typed_number_are_violations():
    _, f = sheet("case_636")
    out, problems = slots.render_reply({"rationale": "Keep ad_139 at {alloc:ad_139/scope_327}; {cpo:ad_999/scope_1} and 7.3% hurt."},
                                       f["slots"])
    assert any("unknown slot {cpo:ad_999/scope_1}" in p for p in problems)
    assert any("typed number '7.3'" in p for p in problems) and len(problems) == 2
    assert out["rationale"].startswith("Keep ad_139 at $90;")


def test_writer_renders_slots_and_passes_the_verifier(monkeypatch):
    row, f = sheet("case_636")
    reply = {"rationale": "Keep ad_139 at {alloc:ad_139/scope_327} in scope_327: it passes the {limit:secondary} limit at "
                          "{secondary:ad_139/scope_327}, while ad_142 fails at {secondary:ad_142/scope_327}. {unallocated} stays "
                          "unallocated because the cap is reached; a settled result below the limit would change this.",
             "creative_recommendations": [{"ad_variant_id": "ad_139", "element": "copy", "proposed_change": "Name the check.",
                                           "reference": "Try the release-notes workflow in the GitHub Copilot app.",
                                           "reason": "It is the approved copy.", "source_id": "ad_139"}],
             "comparisons": [{"index": 0, "arms": ["current", "edit"], "decision_rule":
                              "Switch if cost per outcome is lower and the failure rate stays <= {limit:secondary}."}]}
    monkeypatch.setattr(writer.llm, "chat_json", lambda *a, **k: (reply, "{}"))
    new, trace = writer.write("case_636", row, {})
    assert not trace["writer_fallback"], trace["violations"]
    assert "$90" in new["rationale"] and "8.33%" in new["rationale"] and "{" not in new["rationale"]


def test_copied_ad_copy_and_product_names_are_not_typed_numbers():  # D81
    s = {"alloc:ad_1/scope_1": "$90"}
    copy = "QuietComfort Headphones (2nd Gen). Limited-edition Coastal Collection."
    assert slots.check(copy, s, quoted=[copy]) == []
    assert slots.check("See Quick Share on the Galaxy Z Fold8.", s) == []
    assert slots.check("It costs 7.3 per order.", s, quoted=[copy]) != []  # a computed number still needs a slot
