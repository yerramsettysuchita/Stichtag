"""RequestSpec: every decision input that can come from the question text.

Phase 1 fills it with regular expressions only. Fields that need judgment (for example which
creative satisfies a placement rule) stay empty and are listed in `unfilled`, so the Phase 2
LLM extractor knows exactly what is left to read.
"""
import re
from datetime import date
from decimal import Decimal

from pydantic import BaseModel

TEMPLATES = [  # (template, signature) from the audit taxonomy; the first match wins
    ("F01_deck_claim", r"The latest performance deck credits one creative"),
    ("F02_which_creative", r"^Which creative earns the next \$"),
    ("F03_min_outcomes", r"Require at least \d+ confirmed outcomes before funding an unproven option"),
    ("F04_operating_cutoff", r"before the next operating cutoff"),
    ("F05_breakdown", r"Explain which breakdown matters"),
    ("F06_funnel_vs_final", r"and the final result disagree"),
    ("F07_reference_extract", r"A past campaign report looks stronger"),
    ("F08_peer_engagement", r"to set an engagement target for the next creative test"),
    ("F09_credit_edit", r"credits a single creative edit for the improvement"),
    ("F10_ab_apply_next_flight", r"Review the A/B report for .* before the next flight"),
    ("F11_disappointing_zero", r"only if the current cohort has a settled count of zero"),
    ("F12_split_draft_question", r"How should we split \$\d+ across the two approved markets"),
    ("F13_shared_cap_dated", r"The shared cap covers ad_\d+ and ad_\d+ together"),
    ("F14_test_slot_prices", r"A useful comparison requires at least \$\d+ of media per arm"),
    ("F15_block_projection", r"Book at most one complete block at its signed amount"),
    ("F16_net_reservation_incentive", r"The reservations are full-budget alternatives"),
    ("F17_net_signed_terms", r"The signed contribution terms published and effective on"),
    ("F18_audited_floor", r"The audited rate must be at least \d+%"),
    ("F19_creative_placement_ab", r"Decide what can go live today and cite the specific timestamp"),
    ("F20_placement_review", r"Which existing ad can we fund under the placement review"),
    ("F21_media_plan_options", r"The signed media plan offers three fixed booking options"),
    ("F22_signed_reconciliation", r"latest signed seven-day reconciliation"),
    ("F23_worst_case_audit", r"worst-case rate"),
    ("F24_language", r"Telugu version|language"),
    ("F25_crop_production_rule", r"Check the address visible in the asset"),
    ("F26_new_creative_brief", r"needs a brief for one new"),
    ("F27_test_deadline_signed_quote", r"signed New York placement quote|current signed quote|signed production note and "
                                       r"say whether both arms can settle|latest signed timeline|signed test inventory|approved slot quotes"),
    ("F28_ab_assignment_audit", r"receipt pilot|assigned-arm readout|household eligibility audit|two delivery blocks behind "
                                r"the reported caption lift|reconstruct the opening-line experiment|proposed change to the Nike size message"),
    ("F29_signed_creative_signoff", r"signed placement note|signed render|signed production note against|signed creative and "
                                    r"destination conditions|final pickup availability note|inventory-approved product card|"
                                    r"live production sign-off|signed conditions|latest placement approval|current placement note|current sign-off"),
]

REQUIRE_ZERO = re.compile(r"\brequire zero\b[^.]*", re.I)  # F18: "Require zero live-mode misroutes ..." (D44)
NEEDS = {  # spec fields each template depends on; empty after extraction means 'unfilled'
    "F03_min_outcomes": ["min_outcomes"],
    "F06_funnel_vs_final": ["funnel_phrase"],
    "F07_reference_extract": ["named_deliveries"],
    "F08_peer_engagement": ["named_deliveries", "peer_brand"],
    "F10_ab_apply_next_flight": ["region"],
    "F11_disappointing_zero": ["named_ads"],
    "F12_split_draft_question": ["draft_question"],
    "F13_shared_cap_dated": ["shared_caps", "draft_question"],
    "F14_test_slot_prices": ["test_per_arm_usd", "test_region"],
    "F15_block_projection": ["block_booking"],
    "F16_net_reservation_incentive": ["full_budget_reservations"],
    "F17_net_signed_terms": ["unit_values", "terms_effective_on"],
    "F19_creative_placement_ab": ["compliant_ads"],
    "F20_placement_review": ["placement_requirement", "compliant_ads"],
    "F21_media_plan_options": ["booking_options"],
    "F23_worst_case_audit": ["audit_cohort"],
    "F24_language": ["language_variant"],
    "F25_crop_production_rule": ["compliant_ads"],
    "F26_new_creative_brief": ["peer_brand"],
    "F27_test_deadline_signed_quote": ["result_deadline"],
    "F29_signed_creative_signoff": ["compliant_ads"],
}
MONTHS = r"January|February|March|April|May|June|July|August|September|October|November|December"


class SharedCap(BaseModel):
    ads: list[str]
    cap_usd: Decimal
    effective_on: date


class OptionLine(BaseModel):
    ad_id: str
    market: str
    spend: Decimal
    outcomes: int
    base: int        # projected installs (rate denominator)
    failures: int    # projected uninstalls (rate numerator)


class BookingOption(BaseModel):
    name: str
    lines: list[OptionLine]
    overlaps: list[str] = []


class AuditCohort(BaseModel):
    known: int
    unresolved: int
    denominator: int


class RequestSpec(BaseModel):
    case_id: str
    template: str
    # numbers, names and dates stated in the question
    min_outcomes: int | None = None
    named_deliveries: list[str] = []
    named_ads: list[str] = []
    peer_brand: str | None = None
    region: str | None = None
    funnel_phrase: str | None = None
    draft_question: str | None = None
    unit_values: dict[str, Decimal] = {}
    terms_effective_on: date | None = None
    shared_caps: list[SharedCap] = []
    test_per_arm_usd: Decimal | None = None
    test_setup_fee_usd: Decimal = Decimal(0)
    test_region: str | None = None
    result_deadline: date | None = None
    placement_requirement: str | None = None
    language_variant: str | None = None
    crop_top_pct: int | None = None
    audit_cohort: AuditCohort | None = None
    booking_options: list[BookingOption] = []
    market_rate_cap_pct: Decimal | None = None
    # booking modes and intent flags
    block_booking: bool = False
    full_budget_reservations: bool = False
    wants_test: bool = False
    wants_ab_analysis: bool = False
    wants_new_creative: bool = False
    wants_timestamp: bool = False
    wants_peer_benchmark: bool = False
    # judgment fields: left empty by the rules, filled by the Phase 2 LLM extractor
    compliant_ads: list[str] | None = None
    zero_requirement_metric: str | None = None
    unfilled: list[str] = []


def template_of(question):
    return next((name for name, rx in TEMPLATES if re.search(rx, question)), "UNCLASSIFIED")


def _deadline(question, as_of):
    """'by January 31' style dates take the cutoff's year (the next year if that would be in the past)."""
    m = re.search(rf"\b({MONTHS}) (\d{{1,2}})\b", question)
    if not m:
        return None
    d = date(int(as_of[:4]), MONTHS.split("|").index(m[1]) + 1, int(m[2]))
    return d if d.isoformat() >= as_of else d.replace(year=d.year + 1)


def _options(q):
    """F21 fixed booking options: two standalone buys and one overlapping bundle."""
    opts = []
    for m in re.finditer(r"([A-Z][\w ]+?): spend \$(\d+) on (ad_\d+) in ([A-Z][\w ]+?) for (\d+) qualifying orders "
                         r"from (\d+) installs with (\d+) expected uninstall", q):
        opts.append(BookingOption(name=m[1], lines=[OptionLine(ad_id=m[3], market=m[4], spend=Decimal(m[2]),
                                                               outcomes=int(m[5]), base=int(m[6]), failures=int(m[7]))]))
    m = re.search(r"([A-Z][\w-]+(?: [\w-]+)*?): spend \$(\d+) on (\w+) (ad_\d+) for (\d+) qualifying orders and \$(\d+) "
                  r"on (\w+) (ad_\d+) for (\d+)\. The bundle projects (\d+) uninstalls? from (\d+) \w+ installs and (\d+) "
                  r"from (\d+) \w+ installs", q)
    if m and opts:
        lines = [OptionLine(ad_id=m[4], market=m[3], spend=Decimal(m[2]), outcomes=int(m[5]), base=int(m[11]), failures=int(m[10])),
                 OptionLine(ad_id=m[8], market=m[7], spend=Decimal(m[6]), outcomes=int(m[9]), base=int(m[13]), failures=int(m[12]))]
        overlaps = [o.name for o in opts] if "overlaps both standalone" in q else []
        opts.append(BookingOption(name=m[1], lines=lines, overlaps=overlaps))
    return opts


def extract_spec(request):
    """Rule-based extractor: regular expressions over the question text, no model calls."""
    q, as_of = request["question"], request["as_of"]
    f = {"case_id": request["case_id"], "template": template_of(q),
         "named_deliveries": re.findall(r"\bdelivery_\d+\b", q),
         "named_ads": sorted(set(re.findall(r"\bad_\d+\b", q)), key=lambda a: int(a[3:])),
         "block_booking": "Book at most one complete block at its signed amount" in q,
         "full_budget_reservations": "The reservations are full-budget alternatives" in q,
         "booking_options": _options(q)}
    patterns = {
        "min_outcomes": (r"Require at least (\d+) confirmed outcomes", int),
        "peer_brand": (r"Can we use (.+?) to set an engagement target|existing ads and (.+?)’s creative", str),
        "region": (r"apply the proposed creative edit in (.+?) before", str),
        "funnel_phrase": (r"asks why (.+?) and the final result disagree", str),
        "draft_question": (r"draft creative question is ‘(.+?)’", str),
        "terms_effective_on": (r"terms published and effective on (20\d\d-\d\d-\d\d)", date.fromisoformat),
        "test_per_arm_usd": (r"at least \$(\d+) of media per arm|\$(\d+) of media for each arm|\$(\d+)-per-arm", Decimal),
        "test_setup_fee_usd": (r"one-time \$(\d+) setup fee", Decimal),
        "test_region": (r"separate test slot in (.+?) using", str),
        "placement_requirement": (r"Placement approval requires the shipped creative to use (.+?)\.(?:\s|$)", str),
        "language_variant": (r"\b(Telugu|Marathi|Spanish|Hindi)\b", str),
        "crop_top_pct": (r"top (\d+)% of the image", int),
        "market_rate_cap_pct": (r"(\d+)% uninstall cap in every funded market", Decimal),
    }
    for field, (rx, cast) in patterns.items():
        if m := re.search(rx, q):
            f[field] = cast(next(g for g in m.groups() if g))
    if m := re.search(r"\$(\d+(?:\.\d+)?) per qualifying unit for (ad_\d+) and \$(\d+(?:\.\d+)?) for (ad_\d+)", q):
        f["unit_values"] = {m[2]: Decimal(m[1]), m[4]: Decimal(m[3])}
    if m := re.search(r"shared cap covers (ad_\d+) and (ad_\d+) together", q):
        f["shared_caps"] = [SharedCap(ads=[m[1], m[2]], cap_usd=Decimal(cap), effective_on=date.fromisoformat(day))
                            for day, cap in re.findall(r"published and effective on (20\d\d-\d\d-\d\d) (?:was|is) \$(\d+)", q)]
    if (a := re.search(r"(\d+) have been adjudicated and (\w+) are unresolved", q)) and \
            (k := re.search(r"records (\d+) misroutes? among", q)) and (n := re.search(r"fixed (\d+)-checkout cohort", q)):
        unresolved = {"one": 1, "two": 2, "three": 3}.get(a[2], int(a[2]) if a[2].isdigit() else 0)
        f["audit_cohort"] = AuditCohort(known=int(k[1]), unresolved=unresolved, denominator=int(n[1]))
    if f["template"] == "F27_test_deadline_signed_quote":
        f["result_deadline"] = _deadline(q, as_of)
    f["wants_test"] = bool(re.search(r"(propos|recommend|design|sketch|suggest|specify|draft)\w*\b[^.?]*\b(test|comparison|"
                                     r"experiment|rerun|follow-up)|follow-up|next test|test slot|what should happen to the test|"
                                     r"test the second variant|clean comparison|test this placement later|price the [\w ]*?"
                                     r"(test|experiment)|opening test|have a result by|A/B design|meaningful [\w-]+ test|"
                                     r"What A/B test", q, re.I))
    f["wants_ab_analysis"] = bool(re.search(r"A/B report|completed (comparison|test|trial|arms)|finished (test|A/B)|"
                                            r"existing (comparison|experiment)|single creative edit|readout|caption lift|"
                                            r"challenger|pilot|historical test|comparison actually established", q))
    f["wants_new_creative"] = bool(re.search(r"brief for one new|new still|new creative", q))
    f["wants_timestamp"] = "timestamp" in q
    f["wants_peer_benchmark"] = bool(f.get("peer_brand")) or "benchmark" in q

    spec = RequestSpec(**f)
    needs = NEEDS.get(spec.template, []) + (["zero_requirement_metric"] if REQUIRE_ZERO.search(q) else [])
    spec.unfilled = [n for n in needs if getattr(spec, n) in (None, [], {}, False)]
    return spec
