"""The overnight chain's gate and lock (DECISIONS D64), without running any stage."""
import importlib.util
import json
import os
from pathlib import Path

spec = importlib.util.spec_from_file_location("overnight", Path(__file__).resolve().parents[1] / "tools_dev" / "overnight.py")
overnight = importlib.util.module_from_spec(spec)
spec.loader.exec_module(overnight)

GOOD_AGENT = {"samples_alloc_ok": 37, "blind_gold": 48, "blind_of": 50, "rules_blind_gold": 46, "correct_to_wrong": []}


def measures(vision=36, writer=35, agent=GOOD_AGENT, off=None):
    return {"tests": {"ok": True, "rules_samples_ok": True},
            "compliance": {"vision": {"agree": vision, "of": 40}},
            "writer": {"cases": 37, "pass_after_retry": writer, "samples_alloc_ok": 37},
            "agent": {"with_vision": agent, "vision_off": off or agent}}


def test_gate_picks_the_parts_that_pass():
    start, config, _ = overnight.gate(measures(), {"m": "d"})
    assert start and config == {"STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm"}
    start, config, _ = overnight.gate(measures(vision=30, writer=20), {"m": "d"})  # 75% vision, 54% writer
    assert start and config == {"STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "off", "STICHTAG_WRITER": "template"}
    worse = dict(GOOD_AGENT, correct_to_wrong=["case_93"])
    assert overnight.gate(measures(agent=worse), {"m": "d"})[1]["STICHTAG_AGENT"] == "off"
    unmeasured = dict(measures(), agent=None, writer=None)
    assert overnight.gate(unmeasured, {"m": "d"})[1] == {"STICHTAG_AGENT": "off", "STICHTAG_VISION_MODE": "questions",
                                                         "STICHTAG_WRITER": "template"}
    assert not overnight.gate(measures(), None)[0]  # models do not respond: do not start


def test_lock_allows_one_copy(tmp_path, monkeypatch):
    monkeypatch.setattr(overnight, "LOCK", tmp_path / "overnight.lock")
    assert overnight.acquire()  # no lock yet
    overnight.LOCK.write_text(json.dumps({"pid": os.getppid(), "since": 4e9}), encoding="utf-8")  # a live process
    assert not overnight.acquire()
    overnight.LOCK.write_text(json.dumps({"pid": 999999, "since": 4e9}), encoding="utf-8")  # a dead one
    assert overnight.acquire()
