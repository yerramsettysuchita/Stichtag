"""Decision rules recovered from the 37 worked samples (docs/AUDIT.md section 5).

Money (budgets, caps, allocations) is exact Decimal. Reported 2-decimal values follow D22: Python's
round(numerator / denominator * 100, 2) on floats, in the order a plain Python generator computes
them. Functions are pure: they read a sealed Ledger and a RequestSpec and never touch the database.
"""
import re
from datetime import date, timedelta
from decimal import Decimal, ROUND_FLOOR
from itertools import combinations

ZERO, HUNDRED = Decimal(0), Decimal(100)
UNITS = {"cost_per_outcome": "USD", "max_confirmed_outcomes": "count", "net_value": "USD"}
NOT_OF_RECORD = ("Operational dashboard export", "Dashboard placeholder", "Provisional browser-session")
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], 1)}
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}


def D(x):
    """Exact Decimal; floats go through str so 46.25 stays 46.25."""
    return x if isinstance(x, Decimal) else Decimal(str(x))


def pround(numerator, denominator=1, scale=1):
    """D22: round(numerator / denominator * scale, 2) on floats, as plain Python would compute it.
    82/16 = 5.125 -> 5.12 (binary-exact half, case_02); 79.45/10 = 7.945 -> 7.95 (case_70)."""
    return round(float(numerator) / float(denominator) * scale, 2)


def num_key(source_id):
    """Sort 'scope_9' before 'scope_10'."""
    return int(re.sub(r"\D", "", str(source_id)) or 0)


# 1. Evidence for one (ad, scope) pair ---------------------------------------------------------

def pick_snapshot(snapshots):
    """Latest snapshot published by as_of. Dashboard exports are not of record, so a signed
    reconciliation beats a newer operational count (case_164)."""
    usable = [s for s in snapshots or [] if not (s.get("measurement_definition") or "").startswith(NOT_OF_RECORD)]
    return usable[-1] if usable else None


def is_refill(ab_row):
    """A refill delivery ran outside the assignment roster, so it is never pooled (case_219)."""
    return bool(ab_row) and ab_row["assignment_method"].startswith("Refill delivery")


def combine(statuses):
    if statuses and all(s == "confirmed" for s in statuses):
        return "confirmed"
    return "pending" if "pending" in statuses else "unavailable"


def pool(ledger, deliveries):
    """Combine deliveries into one result: summed spend, outcomes and secondary counts."""
    req = ledger.request
    used = [d for d in deliveries if not is_refill(ledger.ab_rows.get(d["delivery_id"]))]
    outs = [pick_snapshot(ledger.outcomes.get(d["delivery_id"], {}).get(req["success_event"])) for d in used]
    secs = [pick_snapshot(ledger.secondary.get(d["delivery_id"], {}).get(req["secondary_metric"])) for d in used]
    p_status = combine([o["status"] if o else "unavailable" for o in outs])
    s_status = combine([s["status"] if s else "unavailable" for s in secs])
    return {"deliveries": [d["delivery_id"] for d in used],
            "excluded_deliveries": [d["delivery_id"] for d in deliveries if d not in used],
            "spend": sum((D(d["spend_usd"]) for d in used), ZERO),
            "spend_f": sum(float(d["spend_usd"]) for d in used),  # plain float sum for D22 values
            "outcomes": sum(o["count"] for o in outs) if p_status == "confirmed" else None,
            "p_status": p_status,
            "numerator": sum(s["numerator"] for s in secs) if s_status == "confirmed" else None,
            "denominator": sum(s["denominator"] for s in secs) if secs and all(secs) else None,
            "s_status": s_status,
            "settles_on": max([x["settles_on"] for x in outs + secs if x and x["settles_on"]], default=None),
            "snapshots": [x for x in outs + secs if x],
            "source_ids": [x["source_id"] for x in outs + secs if x]}


# 2. Metrics, status and the limit check ----------------------------------------------------

def primary(objective, ev, unit_value=None, incentive=ZERO):
    """CPO = spend / outcomes; net = outcomes x (value - incentive) - spend; or the outcome count."""
    out = {"name": objective, "value": None, "unit": UNITS[objective], "status": ev["p_status"]}
    if ev["p_status"] != "confirmed":
        return out
    n, spend = ev["outcomes"], ev["spend_f"]
    if objective == "max_confirmed_outcomes":
        out["value"] = n
    elif objective == "cost_per_outcome" and n > 0:
        out["value"] = pround(spend, n)
    elif objective == "net_value" and unit_value is not None:
        out["value"] = round(n * (float(unit_value) - float(incentive)) - spend, 2)
    else:  # zero outcomes leave the ratio blank (briefs); a net value needs a stated unit value
        out["status"] = "unavailable"
    return out


def meets(rate, operator, limit):
    """Inclusive limits on the unrounded rate (case_25: 47/50 = 94.0 passes '>= 94'). All 24 pairs
    sitting exactly on a limit give the same answer in floats and in exact arithmetic."""
    return float(rate) <= float(limit) if operator == "<=" else float(rate) >= float(limit)


def secondary(ev, name, operator, limit):
    """Rate in percent = 100 x numerator / denominator; pending or missing gives meets_limit null."""
    out = {"name": name, "value": None, "unit": "percent", "status": ev["s_status"],
           "numerator": ev["numerator"], "denominator": ev["denominator"],
           "operator": operator, "limit": D(limit), "meets_limit": None}
    if ev["s_status"] == "confirmed" and ev["denominator"]:
        rate = ev["numerator"] / ev["denominator"] * 100
        out.update(value=round(rate, 2), meets_limit=meets(rate, operator, limit))
    elif ev["s_status"] == "confirmed":
        out["status"] = "unavailable"  # zero denominator: no usable rate
    return out


def unit_value(ledger, spec, ad_id):
    """Value per outcome: per-ad terms from the question once effective (F17), else the CSV column."""
    if spec.unit_values:
        effective = spec.terms_effective_on is None or spec.terms_effective_on.isoformat() <= ledger.as_of
        return spec.unit_values.get(ad_id) if effective else None
    value = ledger.request["outcome_value_usd"]
    return D(value) if value else None


def metric_entry(ledger, spec, scope_id, ad_id):
    """One decision_metrics_json row for an (ad, eligible scope) pair, plus internal '_' fields."""
    req = ledger.request
    dels = sorted((d for d in ledger.deliveries if d["scope_id"] == scope_id and d["ad_id"] == ad_id),
                  key=lambda d: (d["delivery_date"], num_key(d["delivery_id"])))
    ev = pool(ledger, dels)
    entry = {"ad_variant_id": ad_id, "scope": {"scope_id": scope_id},
             "spend_usd": ev["spend"], "qualifying_outcomes": ev["outcomes"],
             "primary": primary(req["objective"], ev, unit_value(ledger, spec, ad_id), D(req["incentive_cost_usd"] or 0)),
             "secondary": secondary(ev, req["secondary_metric"], req["secondary_operator"], req["secondary_limit_pct"]),
             "_ev": ev, "_first_date": dels[0]["delivery_date"] if dels else ""}
    if spec.block_booking or spec.full_budget_reservations:
        add_projection(entry, ledger, spec)
    cohort = spec.audit_cohort
    if cohort and ev["s_status"] == "pending" and ev["denominator"] == cohort.denominator:
        apply_worst_case(entry["secondary"], cohort)
    return entry


def scope_metrics(ledger, spec, scope_id):
    ads = sorted({d["ad_id"] for d in ledger.deliveries if d["scope_id"] == scope_id}, key=num_key)
    return [metric_entry(ledger, spec, scope_id, ad) for ad in ads]


def display_order(entry):
    return (entry["_first_date"], num_key(entry["scope"]["scope_id"]), num_key(entry["ad_variant_id"]))


# 3. Limits, qualification and allocation --------------------------------------------------

def current_limit(versions):
    """The ledger keeps only versions reported and effective by as_of; the latest effective is in force."""
    return max(versions, key=lambda l: (l["effective_on"], l["reported_on"])) if versions else None


def ad_cap(limit):
    """Cap from the limit in force; $0 or zero remaining capacity blocks the ad (case_35)."""
    if limit is None:
        return None
    return ZERO if limit["remaining_capacity"] == 0 else D(limit["max_spend_usd"])


def qualifies(entry, min_outcomes=None, compliant_ads=None):
    """Fundable only if the primary is known, the secondary is settled and within the limit, the
    minimum-outcome gate (F03) holds, and, when a creative judgment exists (spec.compliant_ads,
    filled in Phase 2), the served creative meets the placement rule in force (D15)."""
    p, s = entry["primary"], entry["secondary"]
    ok = p["status"] in ("confirmed", "projected") and p["value"] is not None \
        and s["status"] in ("confirmed", "partial_window") and s["meets_limit"] is True
    ok = ok and (compliant_ads is None or entry["ad_variant_id"] in compliant_ads)
    return ok and (min_outcomes is None or (entry["qualifying_outcomes"] or 0) >= min_outcomes)


def zero_ok(ledger, entry, metric):
    """F18 must-be-zero requirement (D44): with a metric named, every delivery behind the pair needs a settled
    report of that metric with numerator 0. No metric named: no requirement."""
    if metric is None:
        return True
    pair = (entry["ad_variant_id"], entry["scope"]["scope_id"])
    snaps = [pick_snapshot(ledger.secondary.get(d["delivery_id"], {}).get(metric))
             for d in ledger.deliveries if (d["ad_id"], d["scope_id"]) == pair]
    return bool(snaps) and all(s is not None and s["numerator"] == 0 for s in snaps)


def rank_key(entry, objective):
    """Funding order: CPO ascending; net value per observed dollar descending (case_12); count descending."""
    value = D(entry["primary"]["value"])
    key = value if objective == "cost_per_outcome" else \
        -(value / entry["spend_usd"]) if objective == "net_value" else -value
    return key, num_key(entry["scope"]["scope_id"]), num_key(entry["ad_variant_id"])


def allocate(candidates, budget, scope_caps, shared_caps=()):
    """Greedy over ranked (ad, scope) pairs (case_16, case_26, case_35).
    amount = min(ad cap, scope room, shared-cap room, budget left); a NULL scope cap adds no limit.
    Whatever cannot be placed stays unallocated."""
    left, used = D(budget), []
    room = {s: (None if c is None else D(c)) for s, c in scope_caps.items()}
    shared = [{"ads": set(g["ads"]), "left": D(g["cap_usd"])} for g in shared_caps]
    for c in candidates:
        caps = [left] + [x for x in (room[c["scope_id"]], c["ad_cap"]) if x is not None]
        caps += [g["left"] for g in shared if c["ad_id"] in g["ads"]]
        amount = max(min(caps), ZERO)
        if amount > 0:
            used.append(dict(c, amount=amount))
            left -= amount
            if room[c["scope_id"]] is not None:
                room[c["scope_id"]] -= amount
            for g in shared:
                if c["ad_id"] in g["ads"]:
                    g["left"] -= amount
    return used, left


def shared_caps_in_force(spec, as_of):
    """Of the shared-cap versions stated in the question, the latest effective by as_of applies (case_82)."""
    latest = {}
    for cap in spec.shared_caps:
        key = tuple(sorted(cap.ads))
        if cap.effective_on.isoformat() <= as_of and (key not in latest or cap.effective_on > latest[key].effective_on):
            latest[key] = cap
    return [{"ads": list(k), "cap_usd": v.cap_usd} for k, v in latest.items()]


def plan(ledger, spec, entries, limit_of):
    """Rollout: one signed block or reservation (F15/F16), else the greedy split. Returns (allocations, left)."""
    budget = D(ledger.request["budget_usd"])
    ok = [e for e in entries if qualifies(e, spec.min_outcomes, spec.compliant_ads)
          and zero_ok(ledger, e, spec.zero_requirement_metric)]
    if spec.block_booking or spec.full_budget_reservations:
        return fixed_booking(ok, budget)
    candidates = []
    for e in sorted(ok, key=lambda e: rank_key(e, ledger.request["objective"])):
        sid, aid = e["scope"]["scope_id"], e["ad_variant_id"]
        lim = limit_of(sid, aid)
        candidates.append({"ad_id": aid, "scope_id": sid, "ad_cap": ad_cap(lim), "limit_id": lim and lim["limit_id"]})
    caps = {s["scope_id"]: s["max_spend_usd"] for s in ledger.scopes if s["eligible"] == 1}
    return allocate(candidates, budget, caps, shared_caps_in_force(spec, ledger.as_of))


# 4. Signed quotes: blocks (F15) and full-budget reservations (F16) ---------------------------

def note_terms(reason):
    """Numbers stated inside signed ad-limit notes."""
    terms = {}
    if m := re.search(r"Signed indivisible booking.*?\$(\d+(?:\.\d+)?) total", reason):
        terms["price"] = D(m[1])
    if m := re.search(r"Signed account finance terms for this full \$(\d+(?:\.\d+)?) booking\. "
                      r"Contribution is \$(\d+(?:\.\d+)?)", reason):
        terms["price"], terms["contribution"] = D(m[1]), D(m[2])
    return terms


def project_outcomes(price, hist_spend, hist_outcomes):
    """Whole outcomes a quote should buy: floor(price / historical spend x historical outcomes)."""
    return int((D(price) / D(hist_spend) * hist_outcomes).to_integral_value(rounding=ROUND_FLOOR))


def add_projection(entry, ledger, spec):
    """Replace the primary with the forecast for the pair's signed quote (status 'projected')."""
    lim = current_limit(ledger.limits.get((entry["scope"]["scope_id"], entry["ad_variant_id"]), []))
    terms = note_terms(lim["reason"]) if lim else {}
    if "price" not in terms or entry["_ev"]["p_status"] != "confirmed":
        return
    n = project_outcomes(terms["price"], entry["spend_usd"], entry["qualifying_outcomes"])
    if spec.full_budget_reservations:
        if "contribution" not in terms:
            return
        incentive = float(ledger.request["incentive_cost_usd"] or 0)
        value = round(n * (float(terms["contribution"]) - incentive) - float(terms["price"]), 2)
    else:
        value = n
    objective = ledger.request["objective"]
    entry["primary"] = {"name": objective, "value": value, "unit": UNITS[objective], "status": "projected"}
    entry.update(projected_outcomes=n, quote_usd=terms["price"], _limit_id=lim["limit_id"])


def fixed_booking(qualifying, budget):
    """Book at most one whole quote: most projected outcomes (F15) or best positive net value (F16)."""
    options = [e for e in qualifying if e["primary"]["status"] == "projected" and e["quote_usd"] <= budget
               and (e["primary"]["unit"] == "count" or e["primary"]["value"] > 0)]
    if not options:
        return [], budget
    best = max(options, key=lambda e: (D(e["primary"]["value"]), -e["quote_usd"]))
    pick = {"ad_id": best["ad_variant_id"], "scope_id": best["scope"]["scope_id"],
            "amount": best["quote_usd"], "limit_id": best["_limit_id"]}
    return [pick], budget - best["quote_usd"]


# 5. Completed A/B comparisons ----------------------------------------------------------------

def arm_results(ledger, comparison_id):
    """Per-arm pooled results; refill deliveries are listed as excluded, never pooled."""
    req = ledger.request
    by_id = {d["delivery_id"]: d for d in ledger.deliveries}
    arms = {}
    for row in sorted(ledger.ab_rows.values(), key=lambda r: num_key(r["delivery_id"])):
        if row["comparison_id"] == comparison_id and row["delivery_id"] in by_id:
            arms.setdefault(row["arm_id"], []).append(row)
    out = {}
    for arm_id in sorted(arms):
        dels = [by_id[r["delivery_id"]] for r in arms[arm_id]]
        ev = pool(ledger, dels)
        out[arm_id] = {"ad_ids": sorted({d["ad_id"] for d in dels}, key=num_key), "pool": ev,
                       "primary": primary(req["objective"], ev, ledger.request["outcome_value_usd"] or None),
                       "secondary": secondary(ev, req["secondary_metric"], req["secondary_operator"],
                                              req["secondary_limit_pct"]),
                       "changed_element": arms[arm_id][0]["changed_element"],
                       "held_fixed": arms[arm_id][0]["held_fixed"]}
    return out


CHANGES = [("The caption adds", "Added an opening line"), ("The CTA changed", "CTA difference"),
           ("language from", "written in different languages"), ("attachment changed",), ("product image changed",),
           ("changed the presentation",), ("different advertised PDF edition",)]


def isolates_single_change(changed_element):
    """True only if the treatment names exactly one change, so that element may get the credit
    (case_32 changed cup composition AND flavor, so neither alone can be credited). Quoted caption text is
    data, not a change marker: "check both publishing destinations" in case_47 is one edit (D30)."""
    bare = re.sub(r"“[^”]*”", "“”", changed_element)
    hits = sum(any(m in bare for m in group) for group in CHANGES) + (" both " in bare)
    return hits == 1


# 6. Proposed tests: cost, budget and deadline -------------------------------------------------

def test_cost(per_arm=None, setup_fee=ZERO, arms=2, total=None):
    """Both arms plus one-time fees (case_636: 2 x $25 = $50)."""
    return D(total) if total is not None else D(per_arm) * arms + D(setup_fee)


def test_budget(cost, unallocated):
    """The test uses what the rollout leaves; it never changes unallocated_budget_usd (case_637)."""
    return {"estimated_cost_usd": cost, "available_for_test_usd": unallocated, "fits_budget": cost <= unallocated}


def result_date(start, required_per_arm, per_day, review_days):
    """Signed-quote rule: the start is day zero, add full delivery days, then full review days."""
    return start + timedelta(days=-(-required_per_arm // per_day) + review_days)


def fits_deadline(slot, deadline):
    """Enough people per arm, and the result lands on or before the stated date."""
    done = result_date(slot["start"], slot["required_per_arm"], slot["per_day"], slot["review_days"])
    return slot["required_per_arm"] <= slot["available_per_arm"] and done <= deadline


def note_date(text, year):
    if m := re.search(r"\b(20\d\d-\d\d-\d\d)\b", text):
        return date.fromisoformat(m[1])
    if m := re.search(r"\b(" + "|".join(MONTHS) + r") (\d{1,2})\b", text):
        return date(year, MONTHS[m[1]], int(m[2]))
    return None


def test_slots(reason, as_of):
    """Test-slot quotes written in signed ad-limit notes (F27); zero, one or two options."""
    start = note_date(reason, int(as_of[:4]))
    review = re.search(r"[Aa]llow (\w+) (?:more )?days? after delivery", reason)
    if not start or not review:
        return []
    base, slots = {"start": start, "review_days": WORDS.get(review[1], 0)}, []
    if m := re.search(r"media floor is \$(\d+) for each arm and the experiment readout setup is \$(\d+) once\. "
                      r"Each arm must book (\d+) .*?with (\d+) available per arm .*?(\d+) assigned per arm per day", reason):
        slots.append(dict(base, name="signed slot", per_arm=D(m[1]), setup=D(m[2]),
                          required_per_arm=int(m[3]), available_per_arm=int(m[4]), per_day=int(m[5])))
    if m := re.search(r"Media is \$(\d+) per arm with no setup charge\. The slot takes (\d+) .*?with (\d+) available "
                      r"per arm and room to assign (\d+) per arm each day", reason):
        slots.append(dict(base, name="signed slot", per_arm=D(m[1]), setup=ZERO,
                          required_per_arm=int(m[2]), available_per_arm=int(m[3]), per_day=int(m[4])))
    for m in re.finditer(r"(Standard|Accelerated) costs \$(\d+) total, needs (\d+)[^,]*per arm, (?:has (\d+) available "
                         r"per arm in total, and delivers (\d+) per arm per day|can deliver (\d+) per arm per day, and "
                         r"has (\d+) approved unique users per arm)", reason):
        slots.append(dict(base, name=m[1].lower(), total=D(m[2]), required_per_arm=int(m[3]),
                          available_per_arm=int(m[4] or m[7]), per_day=int(m[5] or m[6])))
    return slots


# 7. Special templates: worst case (F23) and fixed booking options (F21) ----------------------

def worst_case(known, unresolved, denominator, operator, limit):
    """Bounds when audit items are unresolved; each can add at most one failure (case_642/643)."""
    worst = (known + unresolved) / denominator * 100
    allowed = int((D(limit) * denominator / HUNDRED).to_integral_value(rounding=ROUND_FLOOR))
    return {"best_rate": pround(known, denominator, 100), "worst_rate": round(worst, 2),
            "meets_limit": meets(worst, operator, limit), "additional_tolerated": max(allowed - known, 0)}


def apply_worst_case(sec, cohort):
    """Judge a partly adjudicated audit on its worst case: a pass only if even the worst case passes,
    a fail if even the best case fails, otherwise undetermined (null)."""
    bounds = worst_case(cohort.known, cohort.unresolved, cohort.denominator, sec["operator"], sec["limit"])
    best_ok = meets(cohort.known / cohort.denominator * 100, sec["operator"], sec["limit"])
    sec.update(value=bounds["worst_rate"], status="partial_window", numerator=cohort.known,
               meets_limit=True if bounds["meets_limit"] else (None if best_ok else False),
               best_rate=bounds["best_rate"], worst_rate=bounds["worst_rate"],
               additional_tolerated=bounds["additional_tolerated"])


def best_option_set(options, budget, limit, market_limit=None):
    """F21: affordable, non-overlapping options with the most projected outcomes whose combined
    projected rate (and each market's rate, when capped) stays within the limit."""
    best = None
    for k in range(1, len(options) + 1):
        for combo in combinations(options, k):
            names = {o["name"] for o in combo}
            if any(set(o["overlaps"]) & names for o in combo):
                continue
            lines = [line for o in combo for line in o["lines"]]
            fails, base = sum(l["failures"] for l in lines), sum(l["base"] for l in lines)
            if sum(l["spend"] for l in lines) > budget or not meets(HUNDRED * fails / base, "<=", limit):
                continue
            if market_limit is not None and not all(meets(HUNDRED * l["failures"] / l["base"], "<=", market_limit)
                                                    for l in lines):
                continue
            outcomes = sum(l["outcomes"] for l in lines)
            if best is None or outcomes > best[0]:
                best = (outcomes, combo)
    return best


# 8. Video segments ------------------------------------------------------------------------------

def fmt_ms(ms):
    """Timestamp from the start of the original video: 7800 -> '00:07.8' (case_34)."""
    minutes, seconds = divmod(D(ms) / 1000, 60)
    frac = (seconds - int(seconds)).normalize()
    return f"{int(minutes):02d}:{int(seconds):02d}" + (str(frac)[1:] if frac else "")


def cta_per_100(segment):
    """CTA clicks per 100 playbacks at the window start (case_34: 29/549 -> 5.28)."""
    return pround(segment["cta_clicks"], segment["playbacks_at_start"], 100) if segment["playbacks_at_start"] else None
