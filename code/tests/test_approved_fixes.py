"""The audit fixes approved on 2026-12-13 (DECISIONS D44-D51), all offline: no model is called."""
import json
import re
from pathlib import Path

import pytest

import run_all
from stichtag.agent import agent, claims, llm, manifest, spec_llm
from stichtag.core import engine
from stichtag.quality import facts, writer
from stichtag.core.ledger import build_ledger, requests
from stichtag.core.pipeline import plan_case
from stichtag.agent.spec import extract_spec

GOLD = Path(__file__).resolve().parents[1] / "gold" / "extra_gold.json"


def pairs(row):
    return [(a["ad_variant_id"], a["allocation_usd"]) for a in row["allocations_json"]], row["unallocated_budget_usd"]


def test_engine_applies_the_must_be_zero_metric_against_gold():  # D44 (#16)
    gold = {c["case_id"]: c for c in json.loads(GOLD.read_text(encoding="utf-8"))["cases"]}
    for case_id in ("case_382", "case_429"):
        row = plan_case(case_id, spec_overrides={"zero_requirement_metric": "live_mode_misrouting_rate"})[0]
        assert pairs(row) == pairs(gold[case_id])
    ledger = build_ledger("case_382")
    entry = {"ad_variant_id": "ad_107", "scope": {"scope_id": "scope_525"}}
    assert engine.zero_ok(ledger, entry, "live_mode_misrouting_rate") and engine.zero_ok(ledger, entry, None)
    for snaps in ledger.secondary.values():  # one misroute makes the pair fail
        for s in snaps.get("live_mode_misrouting_rate", []):
            s["numerator"] = 1
    assert not engine.zero_ok(ledger, entry, "live_mode_misrouting_rate")


def test_zero_metric_needs_the_require_zero_phrase_and_grounding():  # D44 (#12)
    q, metrics = requests()["case_382"]["question"], ["first_attempt_assigned_test_link_share", "live_mode_misrouting_rate"]
    assert spec_llm.zero_metric("live_mode_misrouting_rate", q, metrics) == "live_mode_misrouting_rate"
    assert spec_llm.zero_metric("live_mode_misrouting_rate", q.replace("Require zero", "REQUIRE ZERO"), metrics)
    assert spec_llm.zero_metric("first_attempt_assigned_test_link_share", q, metrics) is None  # not in the phrase
    assert spec_llm.zero_metric("live_mode_misrouting_rate", q.replace("Require zero", "Expect few"), metrics) is None
    assert spec_llm.zero_metric("live_mode_misrouting_rate", "a settled count of zero", metrics) is None  # F11 wording


def test_runtime_manifest_uses_template_rules_and_fails_loudly(monkeypatch, tmp_path):  # D45 (#8)
    entries = manifest.all_entries()
    assert {g: sum(e["group"] == g for e in entries.values()) for g in ("text", "metadata", "vision")} == \
        {"text": 22, "metadata": 4, "vision": 40}
    source = Path(manifest.__file__).read_text(encoding="utf-8")
    assert not re.search(r"\b(case|ad|scope)_\d+", source)
    manifest.entry.cache_clear()
    monkeypatch.setattr(manifest, "DATASET", tmp_path)  # every media file is now missing
    with pytest.raises(manifest.ManifestError):
        manifest.entry("case_93")
    manifest.entry.cache_clear()


def test_claim_check_is_mandatory_when_the_detector_matches(monkeypatch):  # D46 (#15)
    for case_id, req in requests().items():  # every question of a CLAIMS.md question-level pattern is detected
        if extract_spec(req).template.split("_")[0] in ("F01", "F05", "F06", "F07", "F08", "F09", "F11", "F22", "F24"):
            assert claims.detects(req["question"]), case_id
    calls = []
    monkeypatch.setattr(claims, "check", lambda *a: calls.append(1) or {"claims": [], "contradicted_record_ids": []})
    run = agent.Run("case_37")
    assert claims.detects(run.ledger.request["question"])
    run.plan(None, None)
    assert calls == [1] and run.events[0]["forced"]


def test_fallback_reuses_the_compliance_decision_or_funds_nothing():  # D47 (#4)
    decided = [{"tool": "decide_compliance", "args": {}, "result": {"compliant_ads": ["ad_214"]}}]
    assert pairs(agent.fallback_plan("case_93", decided)[0]) == ([("ad_214", 155)], 0)
    assert pairs(agent.fallback_plan("case_93", [])[0]) == ([], 155)
    assert agent.fallback_plan("case_37", [])[0] == plan_case("case_37")[0]


def test_time_budget_falls_back_and_is_not_a_server_failure(monkeypatch):  # D47 (#7)
    llm.set_deadline(-1)
    with pytest.raises(llm.BudgetExceeded):
        llm._post({"model": "x"})
    llm.set_deadline(None)

    def slow(*a, **k):
        raise llm.BudgetExceeded("case time budget spent")
    monkeypatch.setattr(llm, "chat", slow)
    row, trace = agent.run_case("case_93")
    llm.set_deadline(None)
    assert trace["fallback"] and trace["fallback_reason"].startswith("time budget")
    assert pairs(row) == ([], 155) and not run_all.TRANSPORT.search(trace["fallback_reason"])


def test_writer_checks_ad_ids_contradicted_numbers_and_capitalised_ids():  # D50 (#10, #17)
    row = plan_case("case_37")[0]
    trace = {"claims": {"claims": [{"claim": "the deck credits 987 orders", "label": "contradicted", "source_ids": []}]}}
    f = facts.build("case_37", row, trace)
    assert "987" in f["contradicted_numbers"] and "987" not in f["numbers"]
    funded = row["allocations_json"][0]["ad_variant_id"]
    bad = dict(writer.template(row, f), rationale=f"Ad_{funded[3:]} stays funded; the deck's 987 orders would change it if settled.",
               creative_recommendations_json=[{"ad_variant_id": "ad_9999", "element": "copy", "proposed_change": "x", "reference": "y"}])
    problems = writer.verify(bad, f)
    assert any("repeats a contradicted claim" in p for p in problems)
    assert any("ad_9999 is not one of this case's ads" in p for p in problems)
    assert not any(f"number {funded[3:]} " in p for p in problems)  # "Ad_NN" is an id, not a number


def test_final_rows_must_pass_invariants_and_schema():  # D51 (#11)
    good = plan_case("case_37")[0]
    assert run_all.row_problems(good) == []
    broken = dict(good, unallocated_budget_usd=good["unallocated_budget_usd"] + 1)
    row, trace = run_all.checked("case_37", broken, {})
    assert trace["row_check"]["used"] == "fallback_plan" and run_all.row_problems(row) == []


def test_run_stops_when_a_model_digest_changes(tmp_path):  # D48 (#18 rejected; digests instead)
    seen = iter([{"m": "a"}, {"m": "b"}])
    done = run_all.run(["case_01", "case_02", "case_03"], checkpoint=tmp_path / "rows.jsonl", traces=tmp_path / "t",
                       solver=lambda c: (plan_case(c)[0], {"case_id": c}), start_digests={"m": "a"}, now_digests=lambda: next(seen))
    assert list(done) == ["case_01"]
    assert json.loads((tmp_path / "t" / "case_01.jsonl").read_text(encoding="utf-8").splitlines()[0])["model_digests"] == {"m": "a"}
    assert "model digest changed" in (tmp_path / "run_all.log").read_text(encoding="utf-8")


def test_evaluation_report_generator(tmp_path):  # D52 (#5): built now, run on the full run in Phase 3
    import importlib.util
    from stichtag.core.output import write_rows
    spec = importlib.util.spec_from_file_location("evaluator", Path(run_all.__file__).parent / "evaluation" / "main.py")
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    ids = ["case_01", "case_37", "case_93"]
    write_rows(tmp_path / "out.csv", [agent.fallback_plan(c)[0] for c in ids])
    traces = tmp_path / "traces"
    traces.mkdir()
    for c in ids:
        lines = [{"type": "case", "case_id": c, "fallback": c == "case_93", "model_digests": {"qwen3:8b": "abc123"}},
                 {"type": "llm", "model": "qwen3:8b", "prompt_eval_count": 1000, "eval_count": 200, "cached": False},
                 {"type": "writer", "writer_fallback": False, "template_violations": []}]
        (traces / f"{c}.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    text, counts = ev.evaluation_md(ev.read_rows(tmp_path / "out.csv"), traces)
    assert counts == {"PASS": 2, "REVIEW": 1} and text.count("### case_") == 3 and "Evidence:" in text
    usage = ev.usage_md(traces, 3)
    assert "| **total** | | 3 | 0 | 3,000 | 600 | 3,600 | $0.0000 | $0.0000 |" in usage and "1,200" in usage
    assert "Ollama (local)" in usage and "Steps:" in text
