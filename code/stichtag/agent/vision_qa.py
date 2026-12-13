"""Targeted vision questions (DECISIONS D61). Small vision models answer narrow questions better than they write
open descriptions. For a vision-group rule the text model writes 1-3 yes/no questions (prompts/vision_questions.md);
the vision model answers each one on every served image or sampled frame (prompts/vision_answer.md); the votes are
aggregated per ad by majority; a question about a named moment (opening, first second, title card) is asked only on
the frames inside the first OPENING_MS of the served window, and one clear "yes" there is enough (D66, P3). An ad
complies only if every question gets its compliant answer; a tie or an "unsure" majority makes the ad uncertain, never
funded, and routes the case to the critic. A signed crop ("display only the top N%") is applied before asking.
Conditions that are catalog or delivery data are checked in code, never asked of the vision model (D66, P2):
a required CTA label, "exactly one image", and a maximum played length.
"""
import base64
import collections
import os
import re
import subprocess

from ..core import counters
from . import llm
from .compliance import media_bytes
from ..core.ledger import DATASET

OPENING_MS = 2000
# D76: a stronger model for the vision group only, and at most N frames per served window (first, last, evenly between)
GROUP_MODEL = os.environ.get("STICHTAG_VISION_GROUP_MODEL") or None
MAX_FRAMES = int(os.environ.get("STICHTAG_MAX_FRAMES") or 0)


def thin(times):
    """At most MAX_FRAMES of the sampled times, always keeping the first and the last (0 keeps them all)."""
    if not MAX_FRAMES or len(times) <= MAX_FRAMES:
        return times
    step = (len(times) - 1) / (MAX_FRAMES - 1)
    return sorted({times[round(i * step)] for i in range(MAX_FRAMES)})
CTA_LABELS = ("learn more", "book now", "request a demo", "shop now", "install now", "sign up", "download", "order now",
              "get offer", "apply now", "subscribe", "watch more", "contact us", "get quote")


def catalog_failures(entry):
    """{ad_id: [reasons]} for the rule conditions that catalog or delivery data decide (P2)."""
    rule, out = entry["rule"].lower(), {}
    named = [label for label in CTA_LABELS + tuple((c["cta"] or "").lower() for c in entry["candidates"]) if label and label in rule]
    one_image = bool(re.search(r"exactly one image|a single image|only one image", rule))
    cap = re.search(r"maximum (\d+(?:\.\d+)?)[- ]second", rule)
    for c in entry["candidates"]:
        why = []
        if named and (c["cta"] or "").lower() not in named:
            why.append(f"CTA {c['cta']!r} is not the required {named[0]!r}")
        if one_image and len(c["media"]) != 1:
            why.append(f"{len(c['media'])} media files where the rule accepts exactly one image")
        if cap:
            played = [f["served_window_ms"][1] - f["served_window_ms"][0] for f in entry.get("frames", [])
                      if f["ad_id"] == c["ad_id"] and f["kind"] == "video"]
            if any(ms > float(cap[1]) * 1000 for ms in played):
                why.append(f"played {max(played) / 1000:g} s, over the {cap[1]} s maximum")
        if why:
            out[c["ad_id"]] = why
    return out


def questions(rule, trace):
    messages = [{"role": "system", "content": llm.prompt("vision_questions")}, {"role": "user", "content": f"RULE: {rule}"}]
    value, _ = llm.chat_json(messages, trace=trace, purpose="vision_questions", model=GROUP_MODEL)
    out = [q for q in (value or {}).get("questions") or [] if isinstance(q, dict) and isinstance(q.get("ask"), str)
           and q.get("comply_if") in ("yes", "no")][:3]
    counters.record("vision_questions", "accepted" if out else "rejected_malformed")
    when = lambda q: q.get("when") if q.get("when") in ("opening", "some_point", "throughout") else \
        ("opening" if q.get("opening") is True else "throughout")
    return [dict(q, how=when(q)) for q in out]


def cropped(media, top_pct):
    """The top part of a still that a signed crop keeps, as JPEG bytes."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(DATASET / media), "-frames:v", "1", "-vf",
           f"crop=iw:trunc(ih*{top_pct}/200)*2:0:0,scale='min(768,iw)':-2", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"]
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def ask(image_bytes, question, trace):
    """'yes', 'no' or 'unsure' for one question on one image; a failure counts as 'unsure'."""
    try:
        messages = [{"role": "system", "content": llm.prompt("vision_answer")},
                    {"role": "user", "content": question, "images": [base64.b64encode(image_bytes).decode("ascii")]}]
        value, _ = llm.chat_json(messages, trace=trace, purpose="vision_answer", model=GROUP_MODEL or llm.VISION_MODEL)
    except Exception:
        counters.record("vision_answer", "fallback")
        return "unsure"
    answer = str((value or {}).get("answer", "")).lower()
    counters.record("vision_answer", "accepted" if answer in ("yes", "no", "unsure") else "rejected_malformed")
    return answer if answer in ("yes", "no") else "unsure"


def images_of(entry, ad_id):
    """(label, JPEG bytes, ms from the start of the served window or None for a still) per served image or frame."""
    out = []
    for f in (f for f in entry["frames"] if f["ad_id"] == ad_id):
        crop = re.search(r"top (\d+)% that the signed crop keeps", f.get("look_at", ""))
        if f["kind"] == "image":
            out.append((f["media"].split("/")[-1] + (f" (top {crop[1]}%)" if crop else ""),
                        cropped(f["media"], int(crop[1])) if crop else media_bytes(f["media"]), None))
        else:
            out += [(f"{f['media'].split('/')[-1]}@{ms}ms", media_bytes(f["media"], ms), ms - f["served_window_ms"][0])
                    for ms in thin(f["sample_ms"])]
    return out


def verdict(votes, comply_if, how):
    """(answer or 'uncertain') from one question's votes (D71): "opening" = one clear yes among the opening frames;
    "some_point" = at least two yes frames (one frame can be noise), or the only frame of a still; else majority."""
    c = collections.Counter(votes)
    if how in ("opening", "any"):
        return "yes" if c["yes"] else ("no" if c["no"] > c["unsure"] else "uncertain")
    if how == "some_point":
        return "yes" if c["yes"] >= min(2, len(votes)) else ("no" if c["no"] > c["unsure"] else "uncertain")
    top = c.most_common()
    if not top or top[0][0] == "unsure" or (len(top) > 1 and top[0][1] == top[1][1]):
        return "uncertain"
    return top[0][0]


def decide(entry, trace):
    """{"compliant_ads": [...], "uncertain_ads": [...], "decisions": [...], "questions": [...]}."""
    qs, decisions, by_code = questions(entry["rule"], trace), [], catalog_failures(entry)
    for ad_id in entry["candidate_ad_ids"]:
        if ad_id in by_code:  # P2: decided by catalog or delivery data, no image needed
            decisions.append({"ad_id": ad_id, "status": "fails", "complies": False, "questions": [],
                              "checked_in_code": by_code[ad_id], "source_ids": [ad_id]})
            continue
        shots = images_of(entry, ad_id)
        per_q = []
        for q in qs:
            used = [img for _, img, at in shots if q["how"] != "opening" or at is None or at <= OPENING_MS]
            votes = [ask(img, q["ask"], trace) for img in used]
            per_q.append({"id": q["id"], "ask": q["ask"], "votes": dict(collections.Counter(votes)),
                          "answer": verdict(votes, q["comply_if"], q["how"]), "comply_if": q["comply_if"], "how": q["how"]})
        status = "uncertain" if not qs or not shots or any(p["answer"] == "uncertain" for p in per_q) else \
            "complies" if all(p["answer"] == p["comply_if"] for p in per_q) else "fails"
        decisions.append({"ad_id": ad_id, "status": status, "complies": status == "complies", "questions": per_q,
                          "source_ids": [ad_id] + [s for f in entry["frames"] if f["ad_id"] == ad_id for s in f.get("segments", [])]})
    return {"compliant_ads": [d["ad_id"] for d in decisions if d["status"] == "complies"],
            "uncertain_ads": [d["ad_id"] for d in decisions if d["status"] == "uncertain"], "decisions": decisions, "questions": qs}


# --- D89: escalation when the vision step approves no candidate --------------------------------------------------
DENSE_MS, DESCRIBE_PER_WINDOW = 500, 6
ESCALATION_RULE = os.environ.get("STICHTAG_ESCALATION_RULE", "either")  # D89: gate kept "either" (37/40, 0 false positives)


def full_still(media):
    """A still at full resolution (capped at 1568 px, the largest side the model reads), as JPEG bytes."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(DATASET / media), "-frames:v", "1", "-vf", "scale='min(1568,iw)':-2",
           "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "2", "-"]
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def dense_images(entry, ad_id):
    """(label, JPEG bytes) for every half second inside each served window, and each still at full resolution."""
    out = []
    for f in (f for f in entry["frames"] if f["ad_id"] == ad_id):
        if f["kind"] == "image":
            crop = re.search(r"top (\d+)% that the signed crop keeps", f.get("look_at", ""))
            out.append((f["media"].split("/")[-1], cropped(f["media"], int(crop[1])) if crop else full_still(f["media"]), None))
            continue
        start, end = f["served_window_ms"]
        times = sorted({min(t, f["last_frame_ms"]) for t in list(range(start, end, DENSE_MS)) + [end - 40]})
        out += [(f"{f['media'].split('/')[-1]}@{ms}ms", media_bytes(f["media"], ms), ms - start) for ms in times]
    return out


def escalate(entry, trace):
    """{ad_id: {"dense": bool, "described": bool, "evidence": [...]}} and the ads the escalation approves.
    Method 1: the same questions on dense frames and full stills, the same vote rules; the yes frames are the evidence.
    Method 2: describe frames (vision model), then judge the rule from the descriptions (text model), citing a frame.
    An ad is approved only if the rule in force (ESCALATION_RULE) holds and frame evidence is cited."""
    from . import compliance  # (imported here: compliance imports this module lazily)
    qs, by_code, result = questions(entry["rule"], trace), catalog_failures(entry), {}
    for ad_id in entry["candidate_ad_ids"]:
        if ad_id in by_code or not qs:
            result[ad_id] = {"dense": False, "described": False, "evidence": by_code.get(ad_id, [])}
            continue
        shots, ok, evidence = dense_images(entry, ad_id), True, []
        for q in qs:
            votes = [(label, ask(img, q["ask"], trace)) for label, img, at in shots
                     if q["how"] != "opening" or at is None or at <= OPENING_MS]
            answer = verdict([v for _, v in votes], q["comply_if"], q["how"])
            ok = ok and answer == q["comply_if"]
            evidence += [f"{q['id']} {v}: {label}" for label, v in votes if v == q["comply_if"]][:3]
        result[ad_id] = {"dense": ok and bool(evidence), "described": False, "evidence": evidence}
    lines = []
    for f in entry["frames"]:
        if f["kind"] == "image":
            lines.append(f"- {f['ad_id']} [{f['media'].split('/')[-1]}]: {compliance.short(compliance.describe(f['media'], None, trace))}")
        else:
            start, end = f["served_window_ms"]
            step = max((end - start) // DESCRIBE_PER_WINDOW, 1)
            for ms in sorted({min(t, f["last_frame_ms"]) for t in range(start, end, step)})[:DESCRIBE_PER_WINDOW]:
                lines.append(f"- {f['ad_id']} [t={ms} ms]: {compliance.short(compliance.describe(f['media'], ms, trace))}")
    task = [f"RULE: {entry['rule']}", "CANDIDATES:"] + compliance.candidate_lines(entry) + \
        ["MEDIA DESCRIPTIONS (what was served, labelled by frame):"] + lines + \
        ["TASK: decide each candidate; in each reason, cite the frame label in brackets that shows each condition."]
    try:
        value, _ = llm.chat_json([{"role": "system", "content": llm.prompt("compliance_text")},
                                  {"role": "user", "content": "\n".join(task)}], trace=trace, purpose="compliance_vision")
    except Exception:
        value = None
    for d in (value or {}).get("decisions") or []:
        if isinstance(d, dict) and d.get("ad_id") in result and d.get("complies") is True and "[" in str(d.get("reason", "")):
            result[d["ad_id"]]["described"] = True
            result[d["ad_id"]]["evidence"].append(f"described: {str(d.get('reason'))[:200]}")
    rule = all if ESCALATION_RULE == "both" else any
    approved = [a for a, r in result.items() if rule((r["dense"], r["described"]))]
    counters.record("vision_escalation", "accepted" if approved else "fallback")
    return result, approved
