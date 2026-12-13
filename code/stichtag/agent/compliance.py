"""Creative-compliance judgments for the 66 manifest cases (DECISIONS D25, D34).

Text and metadata groups: the text model judges each candidate from the rule (signed note in force or the
question) and the catalog rows. Vision group: the vision model first describes every served image and sampled
video frame (cached by content), then the text model judges from those descriptions plus the rule.
The model only labels ads; the engine still decides the money.
"""
import base64
import json
import os
import re
import subprocess

from ..core import counters
from . import llm
from ..core.ledger import DATASET
from .tools import manifest_entry


def media_bytes(media, ms=None):
    """A still (at most 768 px wide) or one video frame at ms (448 px wide), as JPEG bytes."""
    scale = "scale='min(768,iw)':-2"  # D71: video frames at up to 768 px too (448 px made small on-screen text unreadable)
    seek = [] if ms is None else ["-ss", f"{ms / 1000:.3f}"]
    cmd = ["ffmpeg", "-v", "error", *seek, "-i", str(DATASET / media), "-frames:v", "1", "-vf", scale,
           "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"]
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def describe(media, ms=None, trace=None):
    """The vision model's description of one image or frame (JSON from compliance_vision.md). A failed frame
    (ffmpeg, transport, malformed reply) degrades to a marked note for that frame only."""
    try:
        image = base64.b64encode(media_bytes(media, ms)).decode("ascii")
        messages = [{"role": "system", "content": llm.prompt("compliance_vision")},
                    {"role": "user", "content": "Describe this image.", "images": [image]}]
        value, raw = llm.chat_json(messages, trace=trace, purpose="vision_describe", model=llm.VISION_MODEL)
    except Exception as exc:
        counters.record("vision", "fallback")
        return {"visible": f"[description unavailable: {str(exc)[:120]}]"}
    counters.record("vision", "accepted" if value else "rejected_malformed")
    return value or {"visible": raw[:300]}


def short(d):
    """One line per description: what is visible, its text, product, people, places (any field type tolerated)."""
    as_list = lambda v: [str(x) for x in v] if isinstance(v, list) else ([str(v)] if v else [])
    parts = [str(d.get("visible") or ""), "text: " + " | ".join(as_list(d.get("on_screen_text"))) if d.get("on_screen_text") else "",
             f"product: {d['product']}" if d.get("product") else "", f"people: {d['people']}" if d.get("people") else "",
             "places: " + ", ".join(as_list(d.get("addresses_or_store_names"))) if d.get("addresses_or_store_names") else ""]
    return "; ".join(p for p in parts if p)[:600]


def media_lines(entry, trace):
    """MEDIA DESCRIPTIONS block for a vision case: every served image and sampled frame, per candidate."""
    lines = []
    for f in entry["frames"]:
        if f["kind"] == "image":
            lines.append(f"- {f['ad_id']} image {f['media'].split('/')[-1]} ({f['look_at']}): {short(describe(f['media'], None, trace))}")
        else:
            lines.append(f"- {f['ad_id']} video served {f['served_window_ms'][0]}-{f['served_window_ms'][1]} ms "
                         f"(segments {', '.join(f['segments'])}):")
            lines += [f"    t={ms} ms: {short(describe(f['media'], ms, trace))}" for ms in f["sample_ms"]]
    return lines


IDENTIFY = "F20_placement_review"  # the question names the creative: an identification task (D66, Q1)


def candidate_lines(entry):
    """One line per candidate. Only the identification task also sees media file names (D66, P1): in the vision group
    what is visible always wins over a file name, which can mislead (case_305 and case_409)."""
    out = []
    for c in entry["candidates"]:
        kind = "no media (caption only)" if not c["media"] else \
            f"{len(c['media'])} video" if c["media"][0].endswith(".mp4") else f"{len(c['media'])} image(s)"
        names = f"; media files: {', '.join(m.split('/')[-1] for m in c['media'])}" if entry["template"] == IDENTIFY and c["media"] else ""
        out.append(f"- {c['ad_id']} (source_id {c['ad_id']}): CTA {c['cta']!r}; media: {kind}{names}; copy: {c['copy']!r}")
    return out


# D73: per compliance group, "model" (judge) or "rules" (no creative restriction, as the rules path); set by the gate
POLICY = dict(x.split("=") for x in os.environ.get("STICHTAG_COMPLIANCE_POLICY", "").split(",") if "=" in x)
META_BOILERPLATE = re.compile(r"Check the media as served\.\s*A preview master is available for production reference\.\s*")
LANGUAGE = re.compile(r"[^.]*\b(English|Telugu|Hindi|Marathi|Tamil|Kannada|Bengali|Gujarati|Malayalam|Punjabi|Spanish|French|"
                      r"German|Portuguese|Arabic|Chinese|Japanese|Korean)\b[^.]*\b(copy|caption)\b[^.]*\.?", re.I)


def metadata_checks(entry):
    """(rule without vision boilerplate, {ad_id: reasons it fails}, language sentence or None) for the metadata group:
    button label and caption-only conditions are decided in code from the catalog; only copy language goes to a model."""
    from . import vision_qa
    rule = META_BOILERPLATE.sub("", entry["rule"]).strip()
    failed = vision_qa.catalog_failures(dict(entry, rule=rule))
    if re.search(r"caption-only|no attached image or video", rule, re.I):
        for c in entry["candidates"]:
            if c["media"]:
                failed.setdefault(c["ad_id"], []).append(f"{len(c['media'])} media file(s) where the rule allows only a caption")
    language = LANGUAGE.search(rule)
    return rule, failed, language.group(0).strip() if language else None


def judge(case_id, metrics=(), trace=None):
    """One judgment: {"compliant_ads": [...]} or {"zero_requirement_metric": ...} with reasons and cited source_ids."""
    entry = manifest_entry(case_id)
    if entry is None:
        return {"needed": False, "reason": "no creative rule applies to this request"}
    allowed = set(entry["evidence_source_ids"]) | {s for f in entry.get("frames", []) for s in f.get("segments", [])}
    rule_ids = [s for s in entry["evidence_source_ids"] if s.startswith(("ad-limit_", "case_"))]
    head = [f"RULE (sources {', '.join(rule_ids)}): {entry['rule']}"]
    if entry["superseded_notes"]:
        head.append(f"SUPERSEDED NOTES (do not apply): {', '.join(entry['superseded_notes'])}")
    media = []
    if entry["group"] == "vision" and llm.VISION_MODE == "off":  # D64: vision judgments failed the gate: never fund
        return {"needed": True, "group": "vision", "rule": entry["rule"], "compliant_ads": [],
                "uncertain_ads": list(entry["candidate_ad_ids"]), "decisions": [], "media": [],
                "reason": "vision judgments are disabled by the gate; no vision-gated ad is funded"}
    if entry["group"] == "vision" and llm.VISION_MODE == "questions":  # D61: targeted yes/no questions with votes
        from . import vision_qa  # (imported here: vision_qa uses media_bytes from this module)
        try:
            r = vision_qa.decide(entry, trace)
        except Exception as exc:
            counters.record("compliance", "fallback")
            return {"needed": True, "group": "vision", "error": f"vision questions failed: {str(exc)[:200]}",
                    "compliant_ads": None, "zero_requirement_metric": None, "decisions": [], "media": []}
        counters.record("compliance", "accepted", len(r["decisions"]))
        return {"needed": True, "group": "vision", "rule": entry["rule"], **r, "media": []}
    by_code = []
    if entry["group"] == "metadata":  # D71: catalog conditions in code; only a copy-language condition reaches the model
        rule, failed, language = metadata_checks(entry)
        passing = [a for a in entry["candidate_ad_ids"] if a not in failed]
        by_code = [{"ad_id": a, "complies": False, "reason": "; ".join(w), "checked_in_code": True, "source_ids": [a]}
                   for a, w in failed.items()]
        if not language or not passing:
            by_code += [{"ad_id": a, "complies": True, "reason": "every catalog condition of the rule holds (checked in code)",
                         "checked_in_code": True, "source_ids": [a]} for a in passing]
            counters.record("compliance", "accepted", len(by_code))
            return {"needed": True, "group": "metadata", "rule": rule, "compliant_ads": passing, "decisions": by_code, "media": []}
        task = [f"RULE (sources {', '.join(rule_ids)}): {language}", "CANDIDATES:"] + \
            candidate_lines(dict(entry, candidates=[c for c in entry["candidates"] if c["ad_id"] in passing])) + \
            ["TASK: decide each candidate; return the decisions JSON."]
    elif "zero_requirement_metric" in entry["unfilled"]:
        task = head + [f"METRICS: {json.dumps(list(metrics))}",
                       "TASK: pick the metric that measures the requirement that must be zero; return the metric JSON."]
    else:
        media = media_lines(entry, trace) if entry["group"] == "vision" else []
        task = head + ["CANDIDATES:"] + candidate_lines(entry)
        if media:
            task += ["MEDIA DESCRIPTIONS (what was served):"] + media
        task.append("TASK: decide each candidate; return the decisions JSON.")
    system = llm.prompt("compliance_identify" if entry["template"] == IDENTIFY else "compliance_text")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": "\n".join(task)}]
    try:
        value, _ = llm.chat_json(messages, trace=trace, purpose=f"compliance_{entry['group']}")
    except Exception as exc:  # this case's judgment fails alone; the gate keeps it unresolved
        counters.record("compliance", "fallback")
        return {"needed": True, "group": entry["group"], "error": f"compliance judge failed: {str(exc)[:200]}",
                "compliant_ads": None, "zero_requirement_metric": None, "decisions": [], "media": media}
    value = value or {}
    if "zero_requirement_metric" in entry["unfilled"]:
        metric = value.get("metric") if isinstance(value.get("metric"), str) and value.get("metric") in metrics else None
        counters.record("compliance", "accepted" if metric else "rejected_malformed" if not value else "rejected_grounding")
        return {"needed": True, "group": entry["group"], "zero_requirement_metric": metric, "reason": str(value.get("reason") or "")}
    raw = value.get("decisions") if isinstance(value.get("decisions"), list) else []
    decisions = [d for d in raw if isinstance(d, dict) and d.get("ad_id") in entry["candidate_ad_ids"]]
    counters.record("compliance", "rejected_malformed", len(raw) - len(decisions) + (not raw))
    counters.record("compliance", "accepted", len(decisions))
    for d in decisions:  # keep only source_ids that exist in this case's evidence
        ids = d.get("source_ids") if isinstance(d.get("source_ids"), list) else []
        d["source_ids"] = [s for s in ids if isinstance(s, str) and s in allowed]
    decisions = [d for d in decisions if d["ad_id"] not in {b["ad_id"] for b in by_code}] + by_code
    return {"needed": True, "group": entry["group"], "rule": entry["rule"],
            "compliant_ads": sorted({d["ad_id"] for d in decisions if d.get("complies") is True}, key=lambda a: int(a[3:])),
            "decisions": decisions, "media": media}  # media: for the writer's fact sheet, not sent to the agent


ESCALATE = os.environ.get("STICHTAG_VISION_ESCALATION", "on") == "on"  # D89


def decide(case_id, metrics=(), trace=None):
    """The compliance judgment. In the vision group, a final approval of no candidate is escalated once (D89): denser
    frames and full stills with the same questions, and describe-then-judge; recorded under "escalation"."""
    result, entry = verified_twice(case_id, metrics, trace), manifest_entry(case_id)
    if not (ESCALATE and entry is not None and entry["group"] == "vision" and llm.VISION_MODE == "questions"
            and result.get("compliant_ads") == [] and entry["candidate_ad_ids"]):
        return result
    from . import vision_qa
    try:
        detail, approved = vision_qa.escalate(entry, trace)
    except Exception as exc:  # a failed escalation keeps the cautious answer
        return dict(result, escalation={"error": str(exc)[:200]})
    result = dict(result, escalation={"rule": vision_qa.ESCALATION_RULE, "ads": detail, "approved": approved})
    return dict(result, compliant_ads=approved) if approved else result


def verified_twice(case_id, metrics=(), trace=None):
    """The compliance judgment, verified twice when it would leave money unallocated (D72: "high-impact decisions are
    verified twice"). If no ad is approved while candidates exist, one independent re-judgment runs at medium
    reasoning effort; if the two disagree, the critic settles it with both judgments and the evidence."""
    entry = manifest_entry(case_id)
    if entry is not None and POLICY.get(entry["group"]) == "rules":  # D73: the gate chose the rules path for this group
        return {"needed": True, "group": entry["group"], "rule": entry["rule"], "compliant_ads": list(entry["candidate_ad_ids"]),
                "decisions": [], "media": [], "reason": f"policy: the rules path decides the {entry['group']} group (D73)"}
    first = judge(case_id, metrics, trace)
    if first.get("compliant_ads") != [] or entry is None or not entry["candidate_ad_ids"]:
        return first
    llm.set_effort("medium")
    try:
        second = judge(case_id, metrics, trace)
    finally:
        llm.set_effort(None)
    check = {"first": [], "second": second.get("compliant_ads")}
    if not second.get("compliant_ads"):
        outcome = "confirmed: no ad complies" if second.get("compliant_ads") == [] else "second judgment failed; first kept"
        return dict(first, verified_twice=dict(check, outcome=outcome))
    from .critic import settle  # (imported here: critic imports the writer and the fact sheet)
    chosen = settle(entry, first, second, trace)
    return dict(first, compliant_ads=chosen["compliant_ads"],
                verified_twice=dict(check, outcome="the two judgments disagreed; the critic decided", critic=chosen))
