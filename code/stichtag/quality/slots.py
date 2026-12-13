"""Placeholder writing (DECISIONS D58): the model never types a number. It writes {key} slots that point to fact-sheet
values; code renders them in the sample_output.csv style ($6 and $4.21, 12% and 8.33%, 5.28 per 100, 00:03–00:04).
A digit typed outside a slot or an id, or a slot key that does not exist, is a violation and triggers the retry.
"""
import re

from ..core import engine

SLOT = re.compile(r"\{([a-z_0-9]+(?::[A-Za-z0-9_/\-]+)?)\}")
FILE = re.compile(r"[\w./-]+\.(?:jpe?g|png|webp|gif|mp4|mov)\b", re.I)
ALNUM = re.compile(r"\b(?=\w*[A-Za-z])(?=\w*\d)\w+\b")  # a token mixing letters and digits: Fold8, 2nd, S24
UNIT = re.compile(r"\bper 1,?000\b|\bper 100\b", re.I)
ID = re.compile(r"\b(?:case|scope|ad|delivery|outcome-report|secondary-report|ad-limit|ab-test|video-segment|campaign|arm)_\d+\b", re.I)


def money(x):
    if x is None:
        return "n/a"
    x = float(x)
    text = f"{abs(x):.0f}" if x == int(x) else f"{abs(x):.2f}"
    return f"-${text}" if x < 0 else f"${text}"


def pct(x):
    return "n/a" if x is None else (f"{float(x):.2f}".rstrip("0").rstrip(".") + "%")


def count(x):
    return "n/a" if x is None else str(int(x))


def primary(value, name):
    return count(value) if name == "max_confirmed_outcomes" else money(value)


def table(f, ledger):
    """{slot key: rendered value} for every number the writer may need."""
    t = {"budget": money(f["request"]["budget_usd"]), "unallocated": money(f["unallocated_usd"]),
         "limit:secondary": pct(re.search(r"(\d+(?:\.\d+)?)%", f["request"]["secondary_limit"]).group(1))}
    for a in f["allocations"]:
        t[f"alloc:{a['ad']}/{a['scope']}"] = money(a["usd"])
    for m in f["metrics"]:
        pair = f"{m['ad']}/{m['scope']}"
        t.update({f"spend:{pair}": money(m["spend_usd"]), f"outcomes:{pair}": count(m["outcomes"]),
                  f"primary:{pair}": primary(m["primary"]["value"], m["primary"]["name"]),
                  f"secondary:{pair}": pct(m["secondary"]["value"])})
    for ab in f["ab_tests"]:
        for arm, d in ab["arms_detail"].items():
            key = f"{ab['comparison_id']}/{arm}"
            values = {"spend": money(d["pool"]["spend"]), "outcomes": count(d["pool"]["outcomes"]),
                      "primary": primary(d["primary"]["value"], d["primary"]["name"]), "secondary": pct(d["secondary"]["value"])}
            for name, value in values.items():  # D66, P5: "spend:ab-test_N/arm_M" works like the pair keys; arm_ kept
                t[f"{name}:{key}"] = t[f"arm_{name}:{key}"] = value
    for s in f["segments"]:
        t.update({f"window:{s['source_id']}": s["window"], f"clicks:{s['source_id']}": count(s["cta_clicks"]),
                  f"starts:{s['source_id']}": count(s["playbacks_at_start"]), f"cta_per_100:{s['source_id']}": f"{s['cta_per_100']:.2f}"})
    for test in f["proposed_tests"][:1]:
        for key, field, fmt in (("test_cost", "estimated_cost_usd", money), ("test_available", "available_for_test_usd", money),
                                ("test_sample_per_arm", "sample_size_per_arm", count)):
            if test.get(field) is not None:
                t[key] = fmt(test[field])
        if test.get("result_date"):
            t["test_result_date"] = test["result_date"]
    event = ledger.request["success_event"]
    for d in ledger.deliveries:
        t[f"spend:{d['delivery_id']}"] = money(d["spend_usd"])
        snap = engine.pick_snapshot(ledger.outcomes.get(d["delivery_id"], {}).get(event))
        if snap is not None and snap.get("count") is not None:
            t[f"outcomes:{d['delivery_id']}"] = count(snap["count"])
    return t


def check(text, slots, quoted=()):
    """Violations in one raw model text: unknown slot keys and digits typed outside slots and ids. Text copied verbatim
    from the case's own ad copy, CTA or question (`quoted`) and product-style tokens (Fold8, 2nd) are data, not
    numbers the model computed (D81)."""
    out = [f"unknown slot {{{k}}}" for k in SLOT.findall(text) if k not in slots]
    for q in sorted(quoted, key=len, reverse=True):
        text = text.replace(q, " ") if q else text
    bare = FILE.sub(" ", UNIT.sub(" ", ID.sub(" ", SLOT.sub(" ", text))))  # D66/D72: units and media file names are not data
    bare = ALNUM.sub(" ", bare)
    out += [f"typed number {n!r}: write a slot from SLOTS instead" for n in re.findall(r"\d[\d.,:–-]*", bare)
            if n.rstrip(".,:–-") != "0"]  # D72: "$0" or "0 outcomes" needs no slot
    return out


def render(text, slots):
    return SLOT.sub(lambda m: slots.get(m.group(1), m.group(0)), text)


def render_reply(out, slots, quoted=()):
    """(reply with every string rendered, violations found in the raw strings)."""
    problems = []

    def walk(value, where):
        if isinstance(value, str):
            problems.extend(f"{where}: {p}" for p in check(value, slots, quoted))
            return render(value, slots)
        if isinstance(value, list):
            return [walk(v, where) for v in value]
        if isinstance(value, dict):
            return {k: v if k in ("index", "source_id", "ad_variant_id") else walk(v, f"{where}.{k}") for k, v in value.items()}
        return value
    return walk(out, "reply"), problems
