"""Sealed evidence ledger: everything one request may use, and nothing dated after its as_of.

build_ledger(case_id) gathers the request, brief, scopes, deliveries, report snapshots,
spend limits, A/B rows, video segments and ads. Every record keeps a source_id so any
claim can be cited. check_sealed() proves that no record is dated after the cutoff.
"""
import csv
import os
import re
import sqlite3
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

DATASET = Path(os.environ.get("STICHTAG_DATASET") or Path(__file__).resolve().parents[3] / "dataset")
TABLES = ("ads", "case_scopes", "delivery_report", "outcome_reports", "secondary_reports",
          "ad_limits", "ab_tests", "video_segment_metrics")


@lru_cache(maxsize=None)
def tables():
    """Every table loaded once, read-only, as lists of dicts."""
    data = {}
    for name in TABLES:
        con = sqlite3.connect(f"file:{DATASET / (name + '.sqlite')}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        data[name] = [dict(row) for row in con.execute(f"SELECT * FROM {name}")]
        con.close()
    return data


@lru_cache(maxsize=None)
def requests():
    """case_id -> request row; scored and sample IDs never overlap."""
    rows = {}
    for name in ("sample_marketing_requests.csv", "marketing_requests.csv"):
        with open(DATASET / name, encoding="utf-8", newline="") as f:
            rows.update({r["case_id"]: r for r in csv.DictReader(f)})
    return rows


@lru_cache(maxsize=None)
def briefs():
    """campaign_id -> brief text; the ID is printed inside each brief file."""
    out = {}
    for path in sorted((DATASET / "campaign_briefs").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        campaign = re.search(r"`(campaign_\d+)`", text).group(1)
        out[campaign] = {"source_id": campaign, "file": path.name, "text": text}
    return out


@dataclass(frozen=True)
class Ledger:
    case_id: str
    as_of: str
    request: dict
    brief: dict
    scopes: list            # this case's scopes, eligible or not
    deliveries: list        # deliveries in those scopes, delivered by as_of
    peer_scopes: list       # scopes where peer ads for this campaign ran
    peer_deliveries: list
    outcomes: dict          # delivery_id -> event -> snapshots published by as_of, oldest first
    secondary: dict         # delivery_id -> metric -> snapshots published by as_of, oldest first
    limits: dict            # (scope_id, ad_id) -> limit versions reported AND effective by as_of
    ab_rows: dict           # delivery_id -> its A/B arm row (comparison reported by as_of)
    segments: dict          # delivery_id -> video segments reported by as_of
    ads: dict               # ad_id -> catalog row plus a parsed media list


def _with_source(row, key):
    return dict(row, source_id=row[key])


def _snapshots(rows, delivery_ids, key, value_col, as_of):
    """Per-delivery report histories; a NULL value is a pending result (it carries settles_on)."""
    out = {}
    for r in sorted(rows, key=lambda r: r["reported_on"]):
        if r["delivery_id"] in delivery_ids and r["reported_on"] <= as_of:
            snap = dict(r, source_id=r["report_id"], status="pending" if r[value_col] is None else "confirmed")
            out.setdefault(r["delivery_id"], {}).setdefault(r[key], []).append(snap)
    return out


def build_ledger(case_id, as_of=None):
    """as_of defaults to the request's cutoff; tests may move it to replay a decision at another date."""
    t = tables()
    req = dict(requests()[case_id])
    as_of = req["as_of"] = as_of or req["as_of"]
    scopes = [_with_source(s, "scope_id") for s in t["case_scopes"] if s["case_id"] == case_id]
    scope_ids = {s["scope_id"] for s in scopes}
    deliveries = [_with_source(d, "delivery_id") for d in t["delivery_report"]
                  if d["scope_id"] in scope_ids and d["delivery_date"] <= as_of]
    peer_ads = {a["ad_id"] for a in t["ads"] if a["ad_source"] == "peer" and a["campaign_id"] == req["campaign_id"]}
    peer_deliveries = [_with_source(d, "delivery_id") for d in t["delivery_report"]
                       if d["ad_id"] in peer_ads and d["delivery_date"] <= as_of]
    peer_scope_ids = {d["scope_id"] for d in peer_deliveries}
    ids = {d["delivery_id"] for d in deliveries + peer_deliveries}
    pairs = {(d["scope_id"], d["ad_id"]) for d in deliveries}

    limits = {}
    for row in sorted(t["ad_limits"], key=lambda r: (r["effective_on"], r["reported_on"])):
        if (row["scope_id"], row["ad_id"]) in pairs and row["reported_on"] <= as_of and row["effective_on"] <= as_of:
            limits.setdefault((row["scope_id"], row["ad_id"]), []).append(_with_source(row, "limit_id"))
    segments = {}
    for s in sorted(t["video_segment_metrics"], key=lambda s: s["segment_start_ms"]):
        if s["delivery_id"] in ids and s["reported_on"] <= as_of:
            segments.setdefault(s["delivery_id"], []).append(_with_source(s, "segment_report_id"))
    ad_ids = {d["ad_id"] for d in deliveries} | peer_ads
    ads = {a["ad_id"]: dict(a, source_id=a["ad_id"], media=[p for p in a["media_path"].split("\n") if p.strip()])
           for a in t["ads"] if a["ad_id"] in ad_ids}

    return Ledger(
        case_id=case_id, as_of=as_of, request=dict(req), brief=briefs()[req["campaign_id"]],
        scopes=scopes, deliveries=deliveries,
        peer_scopes=[_with_source(s, "scope_id") for s in t["case_scopes"] if s["scope_id"] in peer_scope_ids],
        peer_deliveries=peer_deliveries,
        outcomes=_snapshots(t["outcome_reports"], ids, "event", "count", as_of),
        secondary=_snapshots(t["secondary_reports"], ids, "metric", "numerator", as_of),
        limits=limits,
        ab_rows={r["delivery_id"]: _with_source(r, "comparison_id") for r in t["ab_tests"]
                 if r["delivery_id"] in ids and r["reported_on"] <= as_of},
        segments=segments, ads=ads)


def check_sealed(ledger):
    """Every record dated after as_of; an empty list means the ledger is sealed."""
    cut, late = ledger.as_of, []
    late += [d["source_id"] for d in ledger.deliveries + ledger.peer_deliveries if d["delivery_date"] > cut]
    for history in list(ledger.outcomes.values()) + list(ledger.secondary.values()):
        late += [s["source_id"] for snaps in history.values() for s in snaps if s["reported_on"] > cut]
    late += [l["source_id"] for versions in ledger.limits.values() for l in versions
             if max(l["reported_on"], l["effective_on"]) > cut]
    late += [r["source_id"] for r in ledger.ab_rows.values() if r["reported_on"] > cut]
    late += [s["source_id"] for segs in ledger.segments.values() for s in segs if s["reported_on"] > cut]
    return late
