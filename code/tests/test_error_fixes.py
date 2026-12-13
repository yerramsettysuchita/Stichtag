"""The fixes from docs/ERROR_ANALYSIS.md (DECISIONS D66), offline: no model is called."""
import re
from pathlib import Path

from stichtag.agent import agent, compliance, llm, vision_qa
from stichtag.quality import facts, slots, writer
from stichtag.agent.manifest import entry
from stichtag.core.pipeline import plan_case

PROMPTS = Path(llm.__file__).resolve().parent / "prompts"


def test_p1_media_names_only_for_identification():
    assert "football-season-app" in " ".join(compliance.candidate_lines(entry("case_61")))  # F20: names shown
    assert "media files" not in " ".join(compliance.candidate_lines(entry("case_305")))  # vision: never names


def test_p2_catalog_conditions_are_checked_in_code():
    assert "CTA" in vision_qa.catalog_failures(entry("case_103"))["ad_54"][0]
    assert "exactly one image" in vision_qa.catalog_failures(entry("case_188"))["ad_33"][0]
    assert "over the 4 s maximum" in vision_qa.catalog_failures(entry("case_249"))["ad_193"][0]
    assert "ad_192" not in vision_qa.catalog_failures(entry("case_249"))


def test_p3_majority_and_opening_window(monkeypatch):
    assert vision_qa.verdict(["no", "no", "no", "no", "no", "yes", "yes"], "yes", "majority") == "no"  # weak yeses lose
    e, asked = entry("case_216"), []

    def fake(messages, trace=None, purpose="", model=None):
        if purpose == "vision_questions":
            return {"questions": [{"id": "q1", "ask": "Does the image contain the text 'X'?", "comply_if": "yes", "opening": True}]}, ""
        asked.append(1)
        return {"answer": "no"}, ""
    monkeypatch.setattr(llm, "chat_json", fake)
    vision_qa.decide(e, [])
    frames = sum(1 for f in e["frames"] for ms in f["sample_ms"] if ms - f["served_window_ms"][0] <= vision_qa.OPENING_MS)
    assert len(asked) == frames < sum(len(f["sample_ms"]) for f in e["frames"])  # only the opening frames were asked


def test_p4_undecided_after_a_decision_uses_the_approvals():
    run = agent.Run("case_75")
    run.claims = {}
    run.events.append({"tool": "decide_compliance", "args": {}, "result": {"compliant_ads": []}})
    out = run.plan(None, None)
    assert out["status"] == "OK" and out["allocations"] == [] and out["judgments"] == {"compliant_ads": []}


def test_p5_arm_slots_accept_the_pair_pattern():
    row = plan_case("case_01")[0]
    s = facts.build("case_01", row)["slots"]
    assert s["spend:ab-test_01/arm_01"] == s["arm_spend:ab-test_01/arm_01"] == "$72"


def test_p6_units_and_comparison_rules_are_not_false_positives():
    assert slots.check("It drew {clicks:video-segment_02} CTA clicks per 100 playbacks.", {"clicks:video-segment_02": "36"}) == []
    assert writer.numbers_in("5.28 clicks per 100 playbacks") == [writer.Decimal("5.28")]
    row = plan_case("case_636")[0]
    f = facts.build("case_636", row)
    cand = writer.template(row, f)
    cand["comparisons_json"] = [dict(c, decision_rule="Switch if the edit's cost per outcome < the current ad's and the "
                                     "failure rate stays <= 6% once both arms settle.") for c in cand["comparisons_json"]]
    assert not [p for p in writer.verify(cand, f) if p.startswith("decision_rule")]


def test_q1_to_q3_prompts_are_generic():
    banned = re.compile(r"sku|trim|financial services|edition|panchvati|laptop|swoosh|train rider|telugu|street address|"
                        r"dark finish|ad_139|ad_142|scope_327", re.I)
    assert not [p.name for p in PROMPTS.glob("*.md") if banned.search(p.read_text(encoding="utf-8"))]
    assert "has_video_segments" in writer.prompt_facts(facts.build("case_636", plan_case("case_636")[0]))
    assert "identify" in llm.prompt("compliance_identify").lower()


def test_empty_approval_is_verified_twice_and_the_critic_settles(monkeypatch):  # D72
    from stichtag.agent import critic
    answers = iter([[], ["ad_132"]])
    efforts = []
    monkeypatch.setattr(compliance, "judge", lambda c, m=(), t=None: efforts.append(llm._local.__dict__.get("effort")) or
                        {"needed": True, "group": "text", "compliant_ads": next(answers), "decisions": []})
    monkeypatch.setattr(critic, "settle", lambda e, f, s, t: {"compliant_ads": ["ad_132"], "reason": "second has evidence"})
    out = compliance.verified_twice("case_64")
    assert out["compliant_ads"] == ["ad_132"] and out["verified_twice"]["outcome"].startswith("the two judgments disagreed")
    assert efforts == [None, "medium"]  # the second opinion runs at medium effort
    answers = iter([[], []])
    assert compliance.verified_twice("case_64")["verified_twice"]["outcome"] == "confirmed: no ad complies"
    answers = iter([["ad_131"]])
    assert "verified_twice" not in compliance.verified_twice("case_64")  # an approval is not re-judged


def test_metadata_conditions_in_code_and_language_only_for_the_model():  # D71
    _, failed, language = compliance.metadata_checks(entry("case_570"))
    assert "caption" in failed["ad_13"][0] and language is None
    rule, failed, language = compliance.metadata_checks(entry("case_388"))
    assert failed == {} and "English body copy" in language and "media as served" not in rule


def test_some_point_needs_two_frames_and_a_still_needs_one():  # D71
    assert vision_qa.verdict(["no", "yes", "no", "yes", "no"], "yes", "some_point") == "yes"
    assert vision_qa.verdict(["no", "yes", "no", "no"], "yes", "some_point") == "no"
    assert vision_qa.verdict(["yes"], "yes", "some_point") == "yes"
