"""Grounded, verified writer (DECISIONS D38). The model writes only text fields from the fact sheet; the engine
row keeps every number, amount and flag. verify() checks numbers, ids, schema and the rationale rules; one retry
with the exact violations, then a deterministic template from the same facts (writer_fallback=true).
"""
import json
import os
import re
import time
from decimal import Decimal

from . import facts as fact_sheet
from ..core import counters
from ..agent import llm
from . import slots

ID = re.compile(r"\b(?:case|scope|ad|delivery|outcome-report|secondary-report|ad-limit|ab-test|video-segment|campaign)_\d+\b",
                re.I)  # "Ad_139" at a sentence start is the id ad_139, not the number 139
TIMESTAMP = re.compile(r"\d\d:\d\d(?:\.\d+)?")
GENERIC = re.compile(r"data-driven|optimi[sz]e performance|best results|leverage|based on the data|it is recommended", re.I)
CREATIVE_KEYS = {"ad_variant_id", "element", "proposed_change", "reference", "reason", "source_id"}
ANALYZED_KEYS = {"status", "comparison_id", "arms", "varied", "held_fixed", "finding"}
PROPOSED_KEYS = {"status", "comparison_id", "arms", "varied", "held_fixed", "decision_rule"}
ENGINE_TEST_KEYS = {"estimated_cost_usd", "available_for_test_usd", "fits_budget", "fits_deadline", "sample_size_per_arm", "result_date"}
PRIMARY_WORDS = {"cost_per_outcome": ("cost", "cheaper", "lower", "below", "less", "<"),  # D66, P6: "<" states it too
                 "net_value": ("net", "value", "contribution", "higher", ">"),
                 "max_confirmed_outcomes": ("more", "outcomes", "orders", "count", "higher", ">")}


def texts(row):
    """Every generated text in a row, as (field, text)."""
    out = [("rationale", row["rationale"])]
    for c in row["creative_recommendations_json"]:
        out += [(f"creative.{k}", str(c.get(k) or "")) for k in ("element", "proposed_change", "reference", "reason")]
    for c in row["comparisons_json"]:
        out += [(f"comparison.{k}", " ".join(map(str, c[k])) if isinstance(c.get(k), list) else str(c.get(k) or ""))
                for k in ("arms", "varied", "held_fixed", "finding", "decision_rule")]
    return out + [("evidence.detail", str(e.get("detail", ""))) for e in row["evidence_refs_json"] if isinstance(e, dict)]


def numbers_in(text):
    bare = slots.FILE.sub(" ", slots.UNIT.sub(" ", TIMESTAMP.sub(" ", re.sub(r"\barm_\d+\b", " ", ID.sub(" ", text)))))
    return [Decimal(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", bare) if n.replace(",", "").replace(".", "", 1).isdigit()]


def schema_problems(row):
    out = []
    for c in row["creative_recommendations_json"]:
        if not isinstance(c, dict) or set(c) - CREATIVE_KEYS or not {"ad_variant_id", "element", "proposed_change"} <= set(c):
            out.append(f"schema: creative recommendation keys {sorted(c) if isinstance(c, dict) else c}")
        elif c["ad_variant_id"] is not None and not re.fullmatch(r"ad_\d+", str(c["ad_variant_id"])):
            out.append(f"schema: ad_variant_id {c['ad_variant_id']!r}")
    for c in row["comparisons_json"]:
        need = ANALYZED_KEYS if c.get("status") == "analyzed" else PROPOSED_KEYS
        extra = set(c) - need - (ENGINE_TEST_KEYS if c.get("status") == "proposed" else set())
        if c.get("status") not in ("analyzed", "proposed") or not need <= set(c) or extra:
            out.append(f"schema: comparison {c.get('comparison_id')} missing {sorted(need - set(c))} extra {sorted(extra)}")
        elif any(not (isinstance(c[k], list) and all(isinstance(x, str) for x in c[k])) for k in ("arms", "varied", "held_fixed")):
            out.append(f"schema: comparison {c.get('comparison_id')} arms/varied/held_fixed must be lists of strings")
    out += [f"schema: evidence item {e}" for e in row["evidence_refs_json"] if set(e) != {"source_id", "detail"}]
    return out


def verify(row, f):
    """All violations of the writer rules for one candidate row (empty list = pass)."""
    allowed, banned = {Decimal(n) for n in f["numbers"]}, {Decimal(n) for n in f.get("contradicted_numbers", [])}
    out = schema_problems(row)
    for field, text in texts(row):
        out += [f"number {n} in {field} repeats a contradicted claim" if n in banned else
                f"number {n} in {field} is not in the facts" for n in numbers_in(text) if n not in allowed]
        out += [f"timestamp {t} in {field} is not in the facts" for t in TIMESTAMP.findall(text) if t not in f["timestamps"]]
        out += [f"id {i} in {field} is not in the facts" for i in ID.findall(text) if i.lower() not in f["ids"]]
    out += [f"creative recommendation ad {c['ad_variant_id']} is not one of this case's ads" for c in row["creative_recommendations_json"]
            if isinstance(c, dict) and c.get("ad_variant_id") is not None and c["ad_variant_id"] not in f.get("case_ads", [])]
    cited = {e["source_id"] for e in row["evidence_refs_json"]}
    mentioned = {i.lower() for _, t in texts(row) for i in ID.findall(t)} | {c.get("source_id") for c in row["creative_recommendations_json"]} - {None}
    out += [f"id {i} is mentioned but not in evidence_refs_json" for i in sorted(mentioned - cited)]
    r, funded = row["rationale"], {a["ad"] for a in f["allocations"]}
    if not 60 <= len(r) <= 450:
        out.append(f"rationale length {len(r)} characters (want 60-450): shorten it to about 350 by naming only the deciding numbers")
    out += [f"rationale does not name funded {a}: write {a} as plain text (a slot renders only the number)"
            for a in sorted(funded) if a not in r.lower()]
    if Decimal(str(f["unallocated_usd"])) > 0 and Decimal(str(f["unallocated_usd"])) not in numbers_in(r):
        out.append(f"rationale does not say why ${f['unallocated_usd']} stays unallocated: add a sentence with {{unallocated}} and the reason")
    for sentence in re.split(r"(?<=[.!?])\s+", r):
        for ad in re.findall(r"\b(?:fund|use|book|reserve|keep|put)\b[^.]{0,40}?\b(ad_\d+)", sentence, re.I):
            if ad not in funded and not re.search(r"\b(not|no|instead|rather|over|than|nothing|fails?|failed|excluded)\b",
                                                  sentence, re.I):  # D72: "Fund nothing: ad_X fails ..." is no contradiction
                out.append(f"rationale contradicts the allocation: suggests {ad}, which got no money")
    if GENERIC.search(r):
        out.append("rationale uses a generic phrase")
    if not re.search(r"\b(if|unless|once|until|would)\b", r, re.I):
        out.append("rationale does not say what result would change the plan: add a sentence starting with 'If'")
    if f["asks_for"]["creative_recommendation"] and not any((c.get("reference") or "").strip() for c in row["creative_recommendations_json"]):
        out.append("a creative recommendation with a reference (timestamp, image detail or copy line) is required")
    limit = re.search(r"(\d+(?:\.\d+)?)%", f["request"]["secondary_limit"]).group(1)
    for c in (c for c in row["comparisons_json"] if c.get("status") == "proposed"):
        rule = c.get("decision_rule", "")
        if Decimal(limit) not in numbers_in(rule) or not any(w in rule.lower() for w in PRIMARY_WORDS[f["request"]["objective"]]):
            out.append("decision_rule must state the primary condition and the secondary limit")
    return out


def merge(row, out, f):
    """The writer's text placed into the engine row; engine numbers, ids and flags are never taken from the model."""
    new = dict(row, rationale=str(out.get("rationale") or ""))
    new["creative_recommendations_json"] = [c for c in out.get("creative_recommendations") or [] if isinstance(c, dict)]
    text_of = {c.get("index"): c for c in out.get("comparisons") or [] if isinstance(c, dict)}
    comps = []
    for i, c in enumerate(row["comparisons_json"]):
        keep = {k: v for k, v in c.items() if k in ANALYZED_KEYS | PROPOSED_KEYS | ENGINE_TEST_KEYS}
        w = text_of.get(i, {})
        fields = ("finding",) if c["status"] == "analyzed" else ("arms", "varied", "held_fixed", "decision_rule")  # D58: records keep varied/held_fixed
        comps.append(dict(keep, **{k: w[k] for k in fields if k in w}))
    new["comparisons_json"] = comps
    details = {}  # D58: evidence details stay the engine's (exact, from the records); the model writes none
    evidence = [{"source_id": e["source_id"], "detail": str(details.get(e["source_id"]) or e["detail"])} for e in row["evidence_refs_json"]]
    have = {e["source_id"] for e in evidence}
    wanted = {i for _, t in texts(new) for i in ID.findall(t)} | {c.get("source_id") for c in new["creative_recommendations_json"]}
    evidence += [{"source_id": i, "detail": str(details.get(i) or "Record cited in the text above.")}
                 for i in sorted(wanted - have - {None}) if i in f["ids"]]
    new["evidence_refs_json"] = evidence
    return new


def template(row, f):
    """Deterministic text from the same fact sheet (the fallback)."""
    parts = []
    for a in f["allocations"][:3]:
        m = next(x for x in f["metrics"] if x["ad"] == a["ad"] and x["scope"] == a["scope"])
        parts.append(f"Fund {a['ad']} in {a['region']} ({a['scope']}) with ${a['usd']}: {m['primary']['name'].replace('_', ' ')} "
                     f"{m['primary']['value']}, {m['secondary']['name'].replace('_', ' ')} {m['secondary']['value']}%.")
    out = next((m for m in f["metrics"] if not m["funded"]), None)
    if out:
        parts.append(f"{out['ad']} in {out['region']} gets nothing: {out['excluded_because']}.")
    if Decimal(str(f["unallocated_usd"])) > 0:
        why = "no other placement qualifies" if not f["allocations"] else "the funded placements are capped and no other qualifies"
        parts.append(f"${f['unallocated_usd']} stays unallocated because {why}.")
    parts.append("A settled pending result or a limit breach would change the plan.")
    text = " ".join(parts)
    while len(text) > 450 and len(parts) > 2:
        parts.pop(-3 if len(parts) > 3 else 0)
        text = " ".join(parts)
    new = dict(row, rationale=text, comparisons_json=[{k: v for k, v in c.items() if k != "isolates_single_change"}
                                                      for c in row["comparisons_json"]])
    new["creative_recommendations_json"] = template_creative(f) if f["asks_for"]["creative_recommendation"] else []
    return merge(new, {"rationale": text, "creative_recommendations": new["creative_recommendations_json"]}, f)


def template_creative(f):
    funded = {a["ad"] for a in f["allocations"]}
    segs = sorted(f["segments"], key=lambda s: (s["ad"] not in funded, -(s["cta_per_100"] or 0)))
    if segs:
        s = segs[0]
        return [{"ad_variant_id": s["ad"], "element": "video opening", "reference": s["window"],
                 "proposed_change": f"Test the {s['window']} segment as the opening; keep copy, CTA and audience fixed.",
                 "reason": f"It drew {s['cta_clicks']} CTA clicks from {s['playbacks_at_start']} playbacks.", "source_id": s["source_id"]}]
    ad = next((c for c in f["creatives"] if c["source_id"] in funded), f["creatives"][0] if f["creatives"] else None)
    if not ad or not ad.get("ad_copy"):
        return []
    line = re.split(r"(?<=[.?!])\s", ad["ad_copy"].strip())[0]
    return [{"ad_variant_id": None if f["asks_for"]["new_creative_brief"] else ad["source_id"], "element": "primary copy",
             "reference": line, "proposed_change": "Keep this line in any refresh and change one element at a time.",
             "reason": "It is the approved copy of the ad the plan relies on.", "source_id": ad["source_id"]}]


def quoted(f):
    """Texts the writer may copy word for word, digits included: the case's ad copy and CTAs and the question (D81)."""
    out = [f["request"]["question"]] + [c.get(k) or "" for c in f["creatives"] for k in ("ad_copy", "cta")]
    return [t for t in out if t]


def prompt_facts(f):
    """Only what the writer needs (D59): words and ids from the facts, and every number as a slot key = value line."""
    slim = {"question": f["request"]["question"], "objective": f["request"]["objective"],
            "success_event": f["request"]["success_event"], "secondary_limit_metric": f["request"]["secondary_limit"].split()[0],
            "allocations": [{k: a[k] for k in ("ad", "scope", "region", "amount_set_by")} for a in f["allocations"]],
            "metrics": [{"ad": m["ad"], "scope": m["scope"], "region": m["region"], "primary_status": m["primary"]["status"],
                         "secondary_status": m["secondary"]["status"], "meets_limit": m["secondary"]["meets_limit"],
                         "funded": m["funded"], "excluded_because": m["excluded_because"]} for m in f["metrics"]],
            "ineligible_deliveries": f["ineligible_deliveries"],
            "ab_tests": [{k: c.get(k) for k in ("comparison_id", "arms", "varied", "held_fixed")} for c in f["ab_tests"]],
            "creatives": f["creatives"], "claims": f["claims"],
            "compliance": {k: v for k, v in (f["compliance"] or {}).items() if k in ("rule", "compliant_ads", "decisions", "media")},
            "evidence_ids": [e["source_id"] for e in f["evidence"]], "case_ads": f["case_ads"],
            "has_video_segments": bool(f["segments"])}  # D66, Q3: no invented segment references
    lines = "\n".join(f"{{{k}}} = {v}" for k, v in f["slots"].items())
    return json.dumps(slim, ensure_ascii=False, default=str) + "\nSLOTS (write the key in braces; code fills in the value):\n" + lines


def write(case_id, row, trace=None, feedback=None):
    """Returns (row with text fields, writer trace). feedback: the critic's text objections (D54)."""
    start, f, calls, history = time.time(), fact_sheet.build(case_id, row, trace), [], []
    if os.environ.get("STICHTAG_WRITER") == "template":  # D64: gate configuration with the deterministic writer
        return template(row, f), {"writer_fallback": False, "writer_mode": "template", "attempts": 0, "violations": [],
                                  "template_violations": verify(template(row, f), f), "llm_calls": [], "seconds": 0.0}
    comps = [{"index": i, **{k: c.get(k) for k in ("status", "comparison_id", "arms")}} for i, c in enumerate(row["comparisons_json"])]
    messages = [{"role": "system", "content": llm.prompt("writer")},
                {"role": "user", "content": f"ASKS_FOR: {json.dumps(f['asks_for'])}\nCOMPARISONS: {json.dumps(comps)}\nFACTS: {prompt_facts(f)}"
                 + (f"\nREVIEWER OBJECTIONS to the previous text (fix them using the FACTS only): {json.dumps(feedback)}" if feedback else "")}]
    final = None
    for attempt in range(2):
        try:
            out, raw = llm.chat_json(messages, trace=calls, purpose="writer")
        except Exception as exc:  # a model failure goes straight to the template
            history.append([f"writer error: {exc!r}"[:300]])
            break
        try:  # a reply that breaks merging or checking counts as a violation, never a crash
            rendered, typed = slots.render_reply(out or {}, f["slots"], quoted(f))  # D58: numbers only through slots
            candidate = merge(row, rendered, f)
            problems = typed + verify(candidate, f) if out else ["the reply was not a JSON object"]
        except Exception as exc:
            candidate, problems = None, [f"writer reply could not be checked: {exc!r}"[:300]]
        counters.record("writer", "accepted" if not problems else "rejected_malformed" if not out or candidate is None
                        else "rejected_grounding")
        history.append(problems)
        if not problems:
            final = candidate
            break
        messages += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": "Your JSON failed these checks:\n- " + "\n- ".join(problems[:20]) +
                      "\nReturn the corrected full JSON."}]
    fallback = final is None
    final = final or template(row, f)
    if fallback:
        counters.record("writer", "fallback")
    return final, {"writer_fallback": fallback, "attempts": len(history), "violations": history,
                   "template_violations": verify(final, f) if fallback else [], "llm_calls": calls,
                   "seconds": round(time.time() - start, 1)}
