#!/usr/bin/env python3
"""Find the customer segments you win most from a CRM deals export (CSV).

Reads a deals CSV with flexible headers (industry, company size or employees, country or
city, deal value, stage or status, cycle days or created/closed dates, source), keeps the
closed deals (won or lost), and reports win rate, average won deal value and average sales
cycle per segment for each dimension. Segments with at least --min-deals closed deals are
ranked by a score (win rate x average won value) and the best ones are recommended as the
ideal customer profile. Offline and read-only.

Exit codes: 0 = report produced, 1 = not enough closed deals for a recommendation, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys

ALIASES = {
    "industry": ["industry", "sector", "vertical", "business type", "category"],
    "size": ["company_size", "company size", "employees", "employee count", "headcount", "size", "no of employees"],
    "country": ["country", "region", "market"],
    "city": ["city", "location", "district"],
    "value": ["deal_value", "deal value", "amount", "value", "deal amount", "revenue", "price"],
    "stage": ["stage", "status", "deal stage", "outcome", "result", "pipeline stage"],
    "cycle": ["cycle_days", "cycle days", "sales cycle", "days to close", "cycle"],
    "created": ["created", "created_at", "create date", "created date", "date created", "open date"],
    "closed": ["closed", "closed_at", "close date", "closed date", "date closed"],
    "source": ["source", "lead source", "channel", "original source"],
}
WON = re.compile(r"\b(won|closed[ -]?won|win|signed|customer)\b", re.I)
LOST = re.compile(r"\b(lost|closed[ -]?lost|loss|disqualified|rejected|dead)\b", re.I)
DIMENSIONS = ["industry", "size_band", "country", "city", "source"]
BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def norm(h: str) -> str:
    return re.sub(r"[\s_]+", " ", (h or "").strip().lower())


def map_columns(headers: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    normed = {norm(h): h for h in headers}
    for key, names in ALIASES.items():
        for n in names:
            if norm(n) in normed:
                found[key] = normed[norm(n)]
                break
    return found


def parse_number(text: str) -> float | None:
    """Parse '1,50,000', 'BDT 2.5 lakh', '$1,200', '1.2 crore', '15k' into a number."""
    if text is None:
        return None
    s = str(text).translate(BN_DIGITS).lower().strip()
    if not s:
        return None
    mult = 1.0
    if re.search(r"\b(crore|cr)\b", s):
        mult = 10_000_000
    elif re.search(r"\b(lakh|lac|lakhs)\b", s):
        mult = 100_000
    elif re.search(r"\d\s*k\b", s):
        mult = 1_000
    elif re.search(r"\d\s*m\b", s):
        mult = 1_000_000
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", s)
    if not m:
        return None
    return float(m.group(0).replace(",", "")) * mult


def parse_date(text: str) -> dt.date | None:
    s = (text or "").strip()[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def size_band(text: str) -> str:
    if not text or not str(text).strip():
        return ""
    s = str(text).strip()
    if re.match(r"^\d+\s*-\s*\d+$", s) or s.endswith("+"):
        return s.replace(" ", "")
    n = parse_number(s)
    if n is None:
        return s
    for hi, band in ((10, "1-10"), (50, "11-50"), (200, "51-200"), (1000, "201-1000")):
        if n <= hi:
            return band
    return "1000+"


def outcome(stage: str) -> str | None:
    if LOST.search(stage or ""):
        return "lost"
    if WON.search(stage or ""):
        return "won"
    return None


def load_deals(rows: list[dict], cols: dict[str, str]) -> list[dict]:
    deals = []
    for row in rows:
        res = outcome(row.get(cols.get("stage", ""), ""))
        if res is None:
            continue
        cycle = parse_number(row.get(cols["cycle"], "")) if "cycle" in cols else None
        if cycle is None and "created" in cols and "closed" in cols:
            a, b = parse_date(row.get(cols["created"], "")), parse_date(row.get(cols["closed"], ""))
            if a and b and b >= a:
                cycle = float((b - a).days)
        deals.append(
            {
                "outcome": res,
                "value": parse_number(row.get(cols["value"], "")) if "value" in cols else None,
                "cycle": cycle,
                "industry": (row.get(cols.get("industry", ""), "") or "").strip(),
                "size_band": size_band(row.get(cols.get("size", ""), "")),
                "country": (row.get(cols.get("country", ""), "") or "").strip(),
                "city": (row.get(cols.get("city", ""), "") or "").strip(),
                "source": (row.get(cols.get("source", ""), "") or "").strip(),
            }
        )
    return deals


def _avg(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 1) if xs else None


def segment_stats(deals: list[dict], dim: str) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for d in deals:
        if d[dim]:
            groups.setdefault(d[dim].title() if dim != "size_band" else d[dim], []).append(d)
    out = []
    for seg, ds in groups.items():
        won = [d for d in ds if d["outcome"] == "won"]
        out.append(
            {
                "dimension": dim,
                "segment": seg,
                "closed": len(ds),
                "won": len(won),
                "win_rate": round(len(won) / len(ds), 3),
                "avg_won_value": _avg([d["value"] for d in won if d["value"] is not None]),
                "avg_cycle_days": _avg([d["cycle"] for d in won if d["cycle"] is not None]),
            }
        )
    return sorted(out, key=lambda s: (-s["win_rate"], -s["closed"]))


def analyse(rows: list[dict], min_deals: int = 5, top: int = 3) -> dict:
    cols = map_columns(list(rows[0].keys()) if rows else [])
    if "stage" not in cols:
        raise ValueError("no stage/status column found (needs won/lost values)")
    deals = load_deals(rows, cols)
    won = [d for d in deals if d["outcome"] == "won"]
    overall = {
        "closed": len(deals),
        "won": len(won),
        "win_rate": round(len(won) / len(deals), 3) if deals else 0.0,
        "avg_won_value": _avg([d["value"] for d in won if d["value"] is not None]),
        "avg_cycle_days": _avg([d["cycle"] for d in won if d["cycle"] is not None]),
    }
    segments = {dim: segment_stats(deals, dim) for dim in DIMENSIONS}
    candidates = []
    for segs in segments.values():
        for s in segs:
            if s["closed"] < min_deals or s["won"] == 0:
                continue
            value = s["avg_won_value"] or overall["avg_won_value"] or 1.0
            s = dict(s, score=round(s["win_rate"] * value, 1))
            s["lift"] = round(s["win_rate"] / overall["win_rate"], 2) if overall["win_rate"] else None
            if s["lift"] is None or s["lift"] >= 1.0:
                candidates.append(s)
    candidates.sort(key=lambda s: -s["score"])
    best: dict[str, dict] = {}
    for c in candidates:
        best.setdefault(c["dimension"], c)
    recommended = sorted(best.values(), key=lambda s: -s["score"])[:top]
    small = sorted(
        {
            f"{s['dimension']}={s['segment']}"
            for segs in segments.values()
            for s in segs
            if s["closed"] < min_deals and s["win_rate"] > overall["win_rate"]
        }
    )
    return {
        "columns": cols,
        "overall": overall,
        "segments": segments,
        "recommended": recommended,
        "promising_but_small": small,
        "min_deals": min_deals,
    }


def fmt_money(v: float | None) -> str:
    return "-" if v is None else f"{v:,.0f}"


def render(report: dict) -> str:
    o = report["overall"]
    lines = [
        f"Closed deals: {o['closed']} (won {o['won']}, win rate {o['win_rate']:.0%}, "
        f"avg won value {fmt_money(o['avg_won_value'])}, avg cycle {o['avg_cycle_days'] or '-'} days)",
        "",
    ]
    for dim, segs in report["segments"].items():
        if not segs:
            continue
        lines.append(f"## {dim}")
        lines.append("| Segment | Closed | Won | Win rate | Avg won value | Avg cycle (days) |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for s in segs:
            lines.append(
                f"| {s['segment']} | {s['closed']} | {s['won']} | {s['win_rate']:.0%} | "
                f"{fmt_money(s['avg_won_value'])} | {s['avg_cycle_days'] or '-'} |"
            )
        lines.append("")
    if report["recommended"]:
        lines.append(f"Recommended ICP segments (at least {report['min_deals']} closed deals):")
        for s in report["recommended"]:
            lines.append(
                f"- {s['dimension']} = {s['segment']}: win rate {s['win_rate']:.0%} "
                f"(x{s['lift']} vs overall), avg won value {fmt_money(s['avg_won_value'])}"
            )
    else:
        lines.append(f"No segment has {report['min_deals']}+ closed deals with an above-average win rate yet.")
    if report["promising_but_small"]:
        lines.append("Promising but too few deals to trust: " + ", ".join(report["promising_but_small"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Win rate, deal value and cycle by segment from a CRM deals CSV.")
    p.add_argument("csv", help="deals CSV export, or - for stdin")
    p.add_argument("--min-deals", type=int, default=5, help="minimum closed deals for a segment to count (default 5)")
    p.add_argument("--top", type=int, default=3, help="how many ICP segments to recommend (default 3)")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        if args.csv == "-":
            rows = list(csv.DictReader(sys.stdin))
        else:
            with open(args.csv, encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
        report = analyse(rows, args.min_deals, args.top)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else render(report))
    return 0 if report["recommended"] else 1


if __name__ == "__main__":
    sys.exit(main())
