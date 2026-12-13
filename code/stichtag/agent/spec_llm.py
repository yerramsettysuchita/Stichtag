"""LLM spec extraction with grounding (DECISIONS D32).

The model fills a strict JSON spec. Every number and date it returns must be written in the question,
otherwise that field is rejected. Each field is then compared with the regex extractor: agreement is
accepted; on disagreement the model is asked once more, shown the disagreement; if it still differs the
regex value is kept and the disagreement is logged. The only field the rules cannot fill,
zero_requirement_metric, must be one of the request's own secondary metric names.
"""
import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from ..core import counters
from . import llm
from .spec import REQUIRE_ZERO

FIELDS = ["min_outcomes", "test_per_arm_usd", "test_setup_fee_usd", "crop_top_pct", "market_rate_cap_pct",
          "terms_effective_on", "result_deadline", "unit_values", "shared_caps", "audit_cohort", "named_ads",
          "named_deliveries", "block_booking", "full_budget_reservations", "wants_test"]
WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
MONTHS = "January February March April May June July August September October November December".split()


def num(x):
    try:
        return None if x is None or isinstance(x, bool) else Decimal(str(x))
    except InvalidOperation:
        return "invalid"


def metrics_of(ledger):
    """The request's own secondary metric names: the only allowed values for zero_requirement_metric."""
    return sorted({m for per_delivery in ledger.secondary.values() for m in per_delivery})


def norm(field, value):
    """A comparable form of one field, from either extractor."""
    if field in ("unit_values",):
        items = value.items() if isinstance(value, dict) else ((v.get("ad_id"), v.get("usd")) for v in value or [])
        return sorted((a, num(u)) for a, u in items)
    if field == "shared_caps":
        return sorted((tuple(sorted(c["ads"] if isinstance(c, dict) else c.ads)),
                       num(c["cap_usd"] if isinstance(c, dict) else c.cap_usd),
                       str(c["effective_on"] if isinstance(c, dict) else c.effective_on)) for c in value or [])
    if field == "audit_cohort":
        if not value:
            return None
        get = value.get if isinstance(value, dict) else lambda k: getattr(value, k)
        return tuple(num(get(k)) for k in ("known", "unresolved", "denominator"))
    if field in ("named_ads", "named_deliveries"):
        return sorted(set(value or []))
    if field in ("block_booking", "full_budget_reservations", "wants_test"):
        return bool(value)
    if field in ("terms_effective_on", "result_deadline"):
        return None if not value else str(value)
    if field == "test_setup_fee_usd" and num(value) == 0:
        return None  # the regex default of $0 means "not stated"
    return num(value)


def stated_numbers(question):
    found = {Decimal(n).normalize() for n in re.findall(r"\d+(?:\.\d+)?", question.replace(",", ""))}
    return found | {Decimal(v) for w, v in WORDS.items() if re.search(rf"\b{w}\b", question, re.I)}


def grounded(field, value, question):
    """True if every number and date in the value is written in the question."""
    if value in (None, [], {}, False, True):
        return True
    if field in ("terms_effective_on", "result_deadline"):
        try:
            d = date.fromisoformat(str(value))
        except ValueError:
            return False
        return d.isoformat() in question or re.search(rf"\b{MONTHS[d.month - 1]} {d.day}\b", question) is not None
    if field in ("named_ads", "named_deliveries"):
        return all(re.search(rf"\b{re.escape(str(v))}\b", question) for v in value)
    numbers = stated_numbers(question)
    flat = json.dumps(value)
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", flat)
    if any(d not in question for d in dates):
        return False
    rest = re.sub(r"\d{4}-\d{2}-\d{2}|ad_\d+|delivery_\d+", "", flat)
    return all(Decimal(n).normalize() in numbers for n in re.findall(r"\d+(?:\.\d+)?", rest))


def ask(messages, trace):
    value, _ = llm.chat_json(messages, trace=trace, purpose="spec_extract")
    counters.record("spec_answer", "accepted" if value else "rejected_malformed")
    return value or {}


def zero_metric(value, question, metrics):
    """The must-be-zero metric (D44): accepted only if the question has the require-zero phrase (any case), the
    value is one of the request's metrics, and a word of the metric name is in that phrase (grounded)."""
    phrase = REQUIRE_ZERO.search(question)
    if value is None:
        return None
    words = [w[:6] for w in str(value).split("_") if len(w) >= 4 and w not in ("rate", "share", "count")]
    ok = bool(phrase) and value in metrics and any(w in phrase.group(0).lower() for w in words)
    counters.record("spec_zero", "accepted" if ok else "rejected_grounding")
    return value if ok else None


def extract(request, regex_spec, metrics, trace=None):
    """Returns {"zero_requirement_metric", "first_agree", "final_agree", "disagreements": [...], "rejected": [...],
    "flags": [...]}. The plan keeps the regex spec (D32); only zero_requirement_metric can come from the model."""
    q = request["question"]
    messages = [{"role": "system", "content": llm.prompt("spec_extract")},
                {"role": "user", "content": f"CUTOFF: {request['as_of']}\nMETRICS: {json.dumps(metrics)}\nQUESTION: {q}"}]
    answer, rejected, why = ask(messages, trace), [], {}

    def check(ans):
        out = {}
        for f in FIELDS:
            try:  # a malformed model value is rejected and logged, never a crash
                ok, value, why[f] = grounded(f, ans.get(f), q), norm(f, ans.get(f)), "not stated in the question"
            except (KeyError, TypeError, AttributeError, ValueError, InvalidOperation):
                ok, value, why[f] = False, None, "malformed"
            if ok:
                out[f], why[f] = value, None
            else:
                rejected.append({"field": f, "value": ans.get(f), "why": why[f]})
                out[f] = "rejected"
        return out
    regex = {f: norm(f, getattr(regex_spec, f)) for f in FIELDS}
    first = check(answer)
    first_agree = {f: first[f] == regex[f] for f in FIELDS}
    final, differ = dict(first), [f for f in FIELDS if not first_agree[f]]
    if differ:
        note = "\n".join(f"- {f}: you said {json.dumps(answer.get(f), default=str)}, a rule-based reader found "
                         f"{json.dumps(regex[f], default=str)}" for f in differ)
        messages += [{"role": "assistant", "content": json.dumps(answer, ensure_ascii=False)},
                     {"role": "user", "content": "These fields disagree with a rule-based reader:\n" + note +
                      "\nRe-read the QUESTION. Return the full JSON again; keep your value only if the question states it."}]
        second = check(ask(messages, trace))
        final.update({f: second[f] for f in differ})
    final_agree = {f: final[f] == regex[f] for f in FIELDS}
    for f in FIELDS:
        counters.record("spec_field", "accepted" if final_agree[f] else "fallback" if final[f] != "rejected"
                        else "rejected_malformed" if why.get(f) == "malformed" else "rejected_grounding")
    zero = zero_metric(answer.get("zero_requirement_metric"), q, metrics)
    return {"zero_requirement_metric": zero, "first_agree": first_agree, "final_agree": final_agree,
            "disagreements": [{"field": f, "llm": final[f], "regex": regex[f]} for f in FIELDS if not final_agree[f]],
            "rejected": rejected, "flags": [str(x) for x in answer.get("flags")] if isinstance(answer.get("flags"), list) else []}
