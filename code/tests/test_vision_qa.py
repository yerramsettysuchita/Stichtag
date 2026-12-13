"""Targeted vision questions (DECISIONS D61), offline: the vision model is mocked, ffmpeg is real."""
from stichtag.agent import llm, vision_qa
from stichtag.agent.manifest import entry


def test_votes_majority_any_and_uncertain():
    assert vision_qa.verdict(["yes", "yes", "no"], "yes", "majority") == "yes"
    assert vision_qa.verdict(["yes", "no"], "yes", "majority") == "uncertain"  # a split vote
    assert vision_qa.verdict(["unsure", "unsure", "no"], "no", "majority") == "uncertain"
    assert vision_qa.verdict(["no", "no", "yes", "no"], "yes", "any") == "yes"  # a title card seen once is enough


def test_decide_votes_per_ad_and_applies_the_signed_crop(monkeypatch):
    e = entry("case_638")  # F25: the signed crop keeps the top 76% of the storefront image
    shots = vision_qa.images_of(e, e["candidate_ad_ids"][0])
    assert shots and "(top 76%)" in shots[0][0] and shots[0][1][:2] == b"\xff\xd8"  # a JPEG of the crop
    answers = iter(["no"] * 50)

    def fake(messages, trace=None, purpose="", model=None):
        if purpose == "vision_questions":
            return {"questions": [{"id": "q1", "ask": "Is another store's address visible?", "comply_if": "no", "how": "majority"}]}, ""
        return {"answer": next(answers)}, ""
    monkeypatch.setattr(llm, "chat_json", fake)
    out = vision_qa.decide(e, [])
    assert out["compliant_ads"] == e["candidate_ad_ids"] and out["decisions"][0]["questions"][0]["votes"] == {"no": len(shots)}


def test_escalation_runs_only_on_an_empty_vision_approval_and_needs_cited_evidence(monkeypatch):  # D89
    from stichtag.agent import compliance
    monkeypatch.setattr(compliance, "verified_twice", lambda c, m=(), t=None: {"compliant_ads": [], "decisions": []})
    calls = []
    monkeypatch.setattr(vision_qa, "escalate", lambda e, t: calls.append(e["case_id"]) or
                        ({e["candidate_ad_ids"][0]: {"dense": False, "described": True, "evidence": ["[t=0 ms]"]}}, [e["candidate_ad_ids"][0]]))
    out = compliance.decide("case_93")  # a vision case with nothing approved: escalated once
    assert calls == ["case_93"] and out["compliant_ads"] == [entry("case_93")["candidate_ad_ids"][0]] and out["escalation"]["approved"]
    monkeypatch.setattr(compliance, "verified_twice", lambda c, m=(), t=None: {"compliant_ads": ["ad_131"], "decisions": []})
    assert "escalation" not in compliance.decide("case_64")  # a text case, and an approval: never escalated
    assert len(calls) == 1
