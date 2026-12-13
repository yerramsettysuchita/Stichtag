"""Compliance manifest, built at runtime (DECISIONS D25, D45): for a request whose creative or must-be-zero
judgment the rules cannot fill, the rule in force, the candidate ads, the evidence ids and, for the vision
group, which served media to look at. Groups come from a per-template rule, never from a case id:
  text      F18 and F20: the question itself names the creative or the requirement;
  metadata  F19 and F29 whose rule is about copy, caption or language and names nothing visual;
  vision    every other F19, F25 and F29 rule.
Anything missing (a rule sentence, a media file, ffprobe) raises ManifestError: the gate never turns off silently.
"""
import re
import shutil
import subprocess
from functools import lru_cache

from ..core import engine
from ..core.ledger import DATASET, build_ledger, requests
from .spec import extract_spec


class ManifestError(RuntimeError):
    pass


TEXT_TEMPLATES = {"F18_audited_floor", "F20_placement_review"}
COPY_RULE = re.compile(r"body[ -]copy|caption-only|caption to\b|\bin copy\b", re.I)
VISUAL_RULE = re.compile(r"visib|legible|readable|on screen|artwork|footage|frame|played|cover|render|hero|still|visual|"
                         r"\bshow(s|n|ing)?\b(?![^.]*\bin copy\b)|in the video", re.I)
BOILERPLATE = re.compile(r"(Cross-check this unit against the same placement sign-off\.|Signed trafficking handoff "
                         r"for both trial variants in this placement\.|The approved package uses the delivered ad and "
                         r"its associated asset, caption, and CTA\.)\s*")


def need(match, what):
    if match is None:
        raise ManifestError(f"compliance manifest: {what} not found")
    return match


def group_of(template, rule):
    if template in TEXT_TEMPLATES:
        return "text"
    return "metadata" if template != "F25_crop_production_rule" and COPY_RULE.search(rule) and not VISUAL_RULE.search(rule) \
        else "vision"


def rule_text(question, template, notes):
    """The rule in plain words: the question's own requirement, or the signed note(s) in force."""
    if template == "F20_placement_review":
        named = need(re.search(r"requires the shipped creative to use (.+?)\. ", question), "F20 named creative").group(1)
        return f"Fund only the existing ad whose creative is the one the question names: '{named}'."
    if template == "F18_audited_floor":
        floor = need(re.search(r"must be at least (\d+)%", question), "F18 floor").group(1)
        return (f"Two separate checks: the first-attempt share must be at least {floor}%, and the live-mode routing "
                "review must show zero misroutes. Fund only ads that pass both.")
    if template == "F25_crop_production_rule":
        return need(re.search(r"(A rollout ad can .+?)What can go live", question), "F25 rule").group(1).strip()
    rule = " | ".join(dict.fromkeys(BOILERPLATE.sub("", n["reason"]).strip() for n in notes))
    return need(rule or None, f"{template} signed note")


def last_frame_ms(path):
    """Start time of the clip's last video frame (segment reports can run past it, to the audio's end)."""
    if not shutil.which("ffprobe"):
        raise ManifestError("compliance manifest: ffprobe is not installed")
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames,r_frame_rate",
                          "-of", "csv=p=0", str(DATASET / path)], capture_output=True, text=True, check=True).stdout.strip()
    rate, frames = out.split(",")
    num, den = rate.split("/")
    return int((int(frames) - 1) * int(den) * 1000 / int(num))


def image_region(question):
    """F25: a signed crop changes which part of the still is served."""
    crop = re.search(r"display only the top (\d+)% of the image", question)
    if crop:
        return f"whole image, and the top {crop.group(1)}% that the signed crop keeps (the bottom {100 - int(crop.group(1))}% is removed)"
    return "whole image as served (no crop is approved)" if "must run in full" in question else "whole image as served"


def frames_for(ledger, ad_id, media, eligible):
    """Where to look: served video windows (segment reports) with sample times, or the image region."""
    out = []
    for path in media:
        if not path.endswith(".mp4"):
            out.append({"media": path, "kind": "image", "look_at": image_region(ledger.request["question"])})
            continue
        served = [(d["delivery_id"], ledger.segments[d["delivery_id"]]) for d in ledger.deliveries
                  if d["ad_id"] == ad_id and d["scope_id"] in eligible and d["delivery_id"] in ledger.segments]
        last = last_frame_ms(path)
        for delivery_id, segs in served:
            times = {t for s in segs for t in (s["segment_start_ms"], (s["segment_start_ms"] + s["segment_end_ms"]) // 2)}
            times = sorted({min(t, last) for t in times | {segs[-1]["segment_end_ms"] - 40}})
            out.append({"media": path, "kind": "video", "delivery_id": delivery_id,
                        "served_window_ms": [segs[0]["segment_start_ms"], segs[-1]["segment_end_ms"]],
                        "segments": [s["segment_report_id"] for s in segs], "last_frame_ms": last, "sample_ms": times})
        if not served:  # no segment report: the whole clip played as far as the record shows
            out.append({"media": path, "kind": "video", "served_window_ms": [0, last], "segments": [], "last_frame_ms": last,
                        "sample_ms": sorted({0, 500, 1000, last // 4, last // 2, 3 * last // 4, last})})
    return out


@lru_cache(maxsize=None)
def entry(case_id):
    """The manifest entry for one request, or None when the rules need no judgment there."""
    ledger, spec = build_ledger(case_id), extract_spec(requests()[case_id])
    if not spec.unfilled:
        return None
    eligible = {s["scope_id"] for s in ledger.scopes if str(s["eligible"]) in ("1", "True", "true")}
    ads = sorted({d["ad_id"] for d in ledger.deliveries if d["scope_id"] in eligible}, key=engine.num_key)
    versions = [(a, v) for (s, a), vs in sorted(ledger.limits.items()) if s in eligible and a in ads for v in vs]
    notes = [engine.current_limit([v for b, v in versions if b == a]) for a in ads if any(b == a for b, _ in versions)]
    notes = [n for n in notes if n and n["reason"]]
    rule = rule_text(ledger.request["question"], spec.template, notes)
    group = group_of(spec.template, rule)
    candidates = [{"ad_id": a, "cta": ledger.ads[a]["cta"], "media": ledger.ads[a]["media"],
                   "copy": ledger.ads[a]["ad_copy"]} for a in ads]
    missing = [m for c in candidates for m in c["media"] if not (DATASET / m).exists()]
    if missing:
        raise ManifestError(f"compliance manifest: media files missing for {case_id}: {missing}")
    evidence = [case_id] + [n["limit_id"] for n in notes] + ads
    if spec.template == "F18_audited_floor":
        evidence += [snaps[-1]["report_id"] for d in ledger.deliveries if d["scope_id"] in eligible
                     for snaps in ledger.secondary.get(d["delivery_id"], {}).values()]
    e = {"case_id": case_id, "template": spec.template, "group": group, "unfilled": spec.unfilled, "rule": rule,
         "candidate_ad_ids": ads, "candidates": candidates, "evidence_source_ids": evidence,
         "superseded_notes": sorted({v["limit_id"] for _, v in versions if v["reason"]} - {n["limit_id"] for n in notes},
                                    key=engine.num_key)}
    if group == "vision":
        e["frames"] = [dict(f, ad_id=c["ad_id"]) for c in candidates for f in frames_for(ledger, c["ad_id"], c["media"], eligible)]
        e["evidence_source_ids"] += [s for f in e["frames"] for s in f.get("segments", [])]
    return e


def all_entries(case_ids=None):
    """{case_id: entry} for every request that needs a judgment (raises if any entry cannot be built)."""
    ids = case_ids or list(requests())
    return {c: e for c in ids for e in [entry(c)] if e is not None}
