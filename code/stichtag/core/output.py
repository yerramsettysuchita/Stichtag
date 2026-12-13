"""output.csv writer: contract header order, UTF-8, LF line endings, compact single-line JSON cells."""
import csv
import json
from decimal import Decimal

HEADER = ["case_id", "allocations_json", "unallocated_budget_usd", "decision_metrics_json",
          "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]
JSON_COLUMNS = [c for c in HEADER if c.endswith("_json")]


def money(x):
    """Whole dollar amounts as ints (55), anything else as a float (52.5)."""
    if x is None:
        return None
    x = Decimal(str(x))
    return int(x) if x == x.to_integral_value() else float(x)


def number(x):
    """Metric values (CPO, rates, net value) as floats, like the worked samples (6.0, 3.33)."""
    return None if x is None else float(x)


def public_metric(entry):
    """A decision_metrics_json row: internal fields dropped, numbers converted to JSON types."""
    as_json = lambda d: {k: number(v) if isinstance(v, Decimal) else v for k, v in d.items()}
    out = {"ad_variant_id": entry["ad_variant_id"], "scope": entry["scope"],
           "spend_usd": number(entry["spend_usd"]), "qualifying_outcomes": entry["qualifying_outcomes"],
           "primary": as_json(entry["primary"]), "secondary": as_json(entry["secondary"])}
    if "projected_outcomes" in entry:
        out.update(projected_outcomes=entry["projected_outcomes"], quote_usd=money(entry["quote_usd"]))
    if entry["_ev"]["excluded_deliveries"]:
        out["excluded_deliveries"] = entry["_ev"]["excluded_deliveries"]
    return out


def json_cell(value):
    if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
        raise ValueError("every _json cell must be an array of objects")
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def write_rows(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow([json_cell(row[c]) if c in JSON_COLUMNS else
                             " ".join(str(row[c]).split()) if c == "rationale" else row[c] for c in HEADER])


def check_file(path, expected_case_ids):
    """Contract checks from SUBMISSION.md; returns a list of problems (empty means valid)."""
    raw = open(path, "rb").read()
    problems = ["CR characters found"] if b"\r" in raw else []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if rows[0] != HEADER:
        problems.append("header mismatch")
    ids = [r[0] for r in rows[1:]]
    if sorted(ids) != sorted(expected_case_ids) or len(ids) != len(set(ids)):
        problems.append(f"case_id coverage mismatch: {len(ids)} rows for {len(expected_case_ids)} cases")
    for r in rows[1:]:
        for i, col in enumerate(HEADER):
            if col in JSON_COLUMNS:
                try:
                    json_cell(json.loads(r[i]))
                except ValueError as e:
                    problems.append(f"{r[0]} {col}: {e}")
    return problems
