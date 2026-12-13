"""Writer verifier and fallback with a mock LLM (no Ollama needed), plus run_all resilience."""
import json

import run_all
from stichtag.agent import agent, llm
from stichtag.quality import facts, slots, writer
from stichtag.core.pipeline import plan_case

CASE = "case_636"  # ad_139 funded $90, $60 unallocated, ad_142 fails 8.33% vs 6%, a priced test is proposed


def setup():
    row = plan_case(CASE)[0]
    return row, facts.build(CASE, row)


def good_output(f):
    ad = next(c for c in f["creatives"] if c["source_id"] == "ad_139")
    return {"rationale": "Keep ad_139 in scope_327 with {alloc:ad_139/scope_327}: it passes the {limit:secondary} limit, while "
                         "ad_142 fails at {secondary:ad_142/scope_327}. {unallocated} stays unallocated because ad_139 is capped; "
                         "a passing ad_142 result would change that.",  # D58: numbers only as slots
            "creative_recommendations": [{"ad_variant_id": "ad_139", "element": "primary copy", "reference": ad["ad_copy"].split(".")[0],
                                          "proposed_change": "Test one clearer second sentence.", "reason": "ad_139 carries the plan.",
                                          "source_id": "ad_139"}],
            "comparisons": [{"index": 0, "arms": ["current copy", "edited copy"], "varied": ["second sentence"],
                             "held_fixed": ["audience", "offer", "CTA"],
                             "decision_rule": "Switch if the edit lowers cost per outcome and failures stay at or below {limit:secondary}."}],
            "evidence": [{"source_id": "ad_139", "detail": "The funded ad."}]}


def merged(row, out, f):
    """What write() does with a reply: render the slots, then merge (D58)."""
    return writer.merge(row, slots.render_reply(out, f["slots"])[0], f)


def mock(monkeypatch, *answers):
    replies = iter(answers)
    monkeypatch.setattr(llm, "chat_json", lambda *a, **k: (lambda r: (r, json.dumps(r)))(next(replies)))


def test_a_grounded_answer_passes_and_is_used(monkeypatch):
    row, f = setup()
    mock(monkeypatch, good_output(f))
    out, trace = writer.write(CASE, row, None)
    assert not trace["writer_fallback"] and trace["violations"] == [[]]
    assert out["allocations_json"] == row["allocations_json"] and out["rationale"].startswith("Keep ad_139")
    assert "ad_139" in {e["source_id"] for e in out["evidence_refs_json"]}  # a mentioned id is added to the evidence


def test_number_verifier_catches_an_invented_number():
    row, f = setup()
    bad = good_output(f)
    bad["rationale"] = bad["rationale"].replace("{alloc:ad_139/scope_327}", "$95")
    problems = writer.verify(merged(row, bad, f), f)
    assert "number 95 in rationale is not in the facts" in problems


def test_id_check_catches_unknown_and_uncited_ids():
    row, f = setup()
    bad = good_output(f)
    bad["rationale"] += " ad_777 was never tested."
    problems = writer.verify(merged(row, bad, f), f)
    assert "id ad_777 in rationale is not in the facts" in problems
    uncited = dict(merged(row, good_output(f), f))
    uncited["evidence_refs_json"] = [e for e in uncited["evidence_refs_json"] if e["source_id"] != "ad_139"]
    assert "id ad_139 is mentioned but not in evidence_refs_json" in writer.verify(uncited, f)


def test_schema_check():
    row, f = setup()
    bad = good_output(f)
    bad["creative_recommendations"][0]["score"] = 9
    bad["comparisons"][0]["varied"] = "second sentence"
    problems = writer.verify(merged(row, bad, f), f)
    assert any(p.startswith("schema: creative recommendation keys") for p in problems)
    assert any("must be lists of strings" in p for p in problems)


def test_two_failed_answers_fall_back_to_the_verified_template(monkeypatch):
    row, f = setup()
    bad = good_output(f)
    bad["rationale"] = "We recommend a data-driven plan to optimize performance with ad_142 and $999."
    mock(monkeypatch, bad, bad)
    out, trace = writer.write(CASE, row, None)
    assert trace["writer_fallback"] and trace["attempts"] == 2 and trace["template_violations"] == []
    assert out["allocations_json"] == row["allocations_json"] and "ad_139" in out["rationale"]


def test_run_all_survives_a_failing_case_and_resumes(tmp_path, monkeypatch):
    def broken(case_id):
        raise RuntimeError("model crashed")
    monkeypatch.setattr(agent, "run_case", broken)
    ids = ["case_70", "case_636"]
    done = run_all.run(ids, tmp_path / "rows.jsonl", tmp_path / "traces", limit=1)
    assert list(done) == ["case_70"] and (tmp_path / "traces" / "case_70.jsonl").exists()
    trace = json.loads((tmp_path / "traces" / "case_70.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert trace["fallback"] and "model crashed" in trace["fallback_reason"]
    assert done["case_70"]["allocations_json"] == plan_case("case_70")[0]["allocations_json"]
    assert list(run_all.run(ids, tmp_path / "rows.jsonl", tmp_path / "traces")) == ids  # resumes with case_636 only
