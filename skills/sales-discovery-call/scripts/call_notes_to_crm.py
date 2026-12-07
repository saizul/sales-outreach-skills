#!/usr/bin/env python3
"""Turn discovery-call notes into CRM fields (JSON or a one-row CSV).

Reads plain-text or Markdown notes. Labelled lines ('Budget: 5 lakh', 'Next step: demo on
12 Jan', 'DM: Rahim (CFO)') are taken as stated; free text is scanned for money amounts
(BDT, Tk, Taka, ৳, lakh, crore, Bangla digits, USD/$), dates and relative timelines,
decision makers, pains, competitors and the next step. A deal stage is suggested from
what was captured (BANT coverage). Every field keeps the note line it came from so a human
can check it before anything is written to the CRM. Offline and read-only.

Exit codes: 0 = all key fields found, 1 = some key fields missing, 2 = error.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
MONTHS = {
    m: i
    for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], start=1)
}
LABELS = {
    "company": ["company", "account", "organisation", "organization", "client"],
    "contact": ["contact", "attendee", "attendees", "spoke with", "met with"],
    "budget": ["budget", "budget range", "spend", "price expectation"],
    "authority": ["decision maker", "decision makers", "dm", "authority", "approver", "signs off", "economic buyer"],
    "need": ["pain", "pains", "need", "needs", "problem", "problems", "challenge", "challenges", "goal", "goals"],
    "timeline": ["timeline", "timing", "deadline", "go live", "go-live", "launch", "start date"],
    "competitors": ["competitor", "competitors", "alternatives", "current vendor", "current solution", "using now"],
    "next_step": ["next step", "next steps", "follow up", "follow-up", "action", "action items"],
    "decision_process": ["decision process", "process", "procurement", "paper process"],
}
MONEY = re.compile(
    r"(?P<pre>(?:bdt|tk\.?|taka|৳|usd|us\$|\$)\s*)?"
    r"(?P<num>\d[\d,]*(?:\.\d+)?)\s*"
    r"(?P<mult>crore|cr|lakh|lac|lakhs|k|m|million)?\b\s*"
    r"(?P<post>bdt|tk|taka|usd|dollars?)?",
    re.I,
)
ROLE = re.compile(
    r"\b(ceo|cfo|cto|coo|cmo|founder|co-founder|owner|managing director|md|director|head of [a-z]+|"
    r"vp [a-z]+|gm|general manager|procurement|board|partner|chairman)\b",
    re.I,
)
PAIN = re.compile(
    r"\b(problem|pain|struggl\w*|slow|manual|error\w*|losing|lost|frustrat\w*|complain\w*|"
    r"too (?:much|many|long|expensive)|can'?t|cannot|delay\w*|churn|missed)\b",
    re.I,
)
COMPETITOR = re.compile(
    r"\b(?:using|use|evaluating|compared? with|vs\.?|also talking to|quote from|currently on)\s+"
    r"([A-Z][\w.&-]+(?:\s[A-Z][\w.&-]+)?)"
)
NEXT = re.compile(r"\b(next step|follow[- ]up|send (?:the )?(?:proposal|quote|deck)|demo|meeting|call back)\b", re.I)


def parse_amounts(text: str) -> list[dict]:
    out = []
    s = text.translate(BN_DIGITS)
    for m in MONEY.finditer(s):
        pre, post, mult = (
            (m.group("pre") or "").strip().lower(),
            (m.group("post") or "").lower(),
            (m.group("mult") or "").lower(),
        )
        if not (pre or post or mult):
            continue
        if mult in ("k", "m") and not (pre or post):
            continue
        value = float(m.group("num").replace(",", ""))
        value *= {
            "crore": 1e7,
            "cr": 1e7,
            "lakh": 1e5,
            "lac": 1e5,
            "lakhs": 1e5,
            "k": 1e3,
            "m": 1e6,
            "million": 1e6,
        }.get(mult, 1)
        cur = "USD" if ("$" in pre or "usd" in pre or post.startswith(("usd", "dollar"))) else "BDT"
        out.append({"amount": round(value, 2), "currency": cur, "text": m.group(0).strip()})
    return out


def parse_dates(text: str, today: dt.date) -> list[str]:
    s = text.translate(BN_DIGITS).lower()
    found: list[str] = []
    for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", s):
        found.append(f"{m.group(1)}-{m.group(2)}-{m.group(3)}")
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+([a-z]{3})[a-z]*\.?,?\s*(\d{4})?", s):
        if m.group(2) in MONTHS:
            year = int(m.group(3)) if m.group(3) else today.year
            try:
                d = dt.date(year, MONTHS[m.group(2)], int(m.group(1)))
            except ValueError:
                continue
            if not m.group(3) and d < today:
                d = d.replace(year=year + 1)
            found.append(d.isoformat())
    for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s):
        try:
            found.append(dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat())
        except ValueError:
            continue
    for m in re.finditer(r"\b(?:in|within)\s+(\d+)\s+(day|week|month)s?\b", s):
        n = int(m.group(1)) * {"day": 1, "week": 7, "month": 30}[m.group(2)]
        found.append((today + dt.timedelta(days=n)).isoformat())
    if re.search(r"\bnext week\b", s):
        found.append((today + dt.timedelta(days=7 - today.weekday())).isoformat())
    if re.search(r"\bnext month\b", s):
        nm = dt.date(today.year + (today.month == 12), today.month % 12 + 1, 1)
        found.append(nm.isoformat())
    if re.search(r"\b(?:this|end of (?:the )?)?quarter\b", s) and re.search(r"\bquarter\b", s):
        q_end_month = ((today.month - 1) // 3 + 1) * 3
        nxt = dt.date(today.year + (q_end_month == 12), q_end_month % 12 + 1, 1)
        found.append((nxt - dt.timedelta(days=1)).isoformat())
    return list(dict.fromkeys(found))


def label_of(line: str) -> tuple[str | None, str]:
    m = re.match(r"^\s*[-*]?\s*([A-Za-z][A-Za-z /-]{1,30}?)\s*[:=-]\s+(.+)$", line)
    if not m:
        return None, line
    key = m.group(1).strip().lower()
    for field, names in LABELS.items():
        if key in names:
            return field, m.group(2).strip()
    return None, line


def extract(text: str, today: dt.date | None = None) -> dict:
    today = today or dt.date.today()
    fields: dict[str, list[dict]] = {k: [] for k in LABELS}
    amounts: list[dict] = []
    for n, raw in enumerate(text.splitlines(), start=1):
        line = re.sub(r"^[-*\u2022]\s+", "", raw.strip())
        if not line or line.startswith("#"):
            continue
        field, value = label_of(line)
        ev = {"value": value, "line": n}
        if field:
            fields[field].append(ev)
            if field == "budget":
                amounts += [dict(a, line=n) for a in parse_amounts(value)]
            continue
        line_amounts = parse_amounts(line)
        if line_amounts and re.search(r"budget|spend|afford|price|cost|pay|invest", line, re.I):
            fields["budget"].append(ev)
            amounts += [dict(a, line=n) for a in line_amounts]
        if ROLE.search(line) and re.search(r"decid|approv|sign|final say|budget owner|report", line, re.I):
            fields["authority"].append(ev)
        if PAIN.search(line):
            fields["need"].append(ev)
        for c in COMPETITOR.findall(line):
            fields["competitors"].append({"value": c.rstrip(".,;"), "line": n})
        if NEXT.search(line):
            fields["next_step"].append(ev)
        if re.search(r"\b(go[- ]live|launch|deadline|by (?:end of|the)|before|timeline|start)\b", line, re.I):
            if parse_dates(line, today):
                fields["timeline"].append(ev)
    timeline_dates = [d for e in fields["timeline"] for d in parse_dates(e["value"], today)]
    next_dates = [d for e in fields["next_step"] for d in parse_dates(e["value"], today)]
    bant = {
        "budget": bool(fields["budget"]),
        "authority": bool(fields["authority"]),
        "need": bool(fields["need"]),
        "timeline": bool(fields["timeline"]),
    }
    score = sum(bant.values())
    if score == 4 and fields["next_step"]:
        stage = "qualified - ready for proposal"
    elif score >= 2:
        stage = "discovery - partially qualified"
    elif fields["need"]:
        stage = "discovery - need identified"
    else:
        stage = "unqualified - follow up for discovery"
    missing = [k for k, v in bant.items() if not v] + ([] if fields["next_step"] else ["next_step"])
    budget = max(amounts, key=lambda a: a["amount"]) if amounts else None
    return {
        "company": fields["company"][0]["value"] if fields["company"] else "",
        "contact": fields["contact"][0]["value"] if fields["contact"] else "",
        "budget": budget,
        "budget_mentions": amounts,
        "decision_makers": [e["value"] for e in fields["authority"]],
        "decision_process": [e["value"] for e in fields["decision_process"]],
        "pains": [e["value"] for e in fields["need"]],
        "competitors": list(dict.fromkeys(e["value"] for e in fields["competitors"])),
        "timeline": [e["value"] for e in fields["timeline"]],
        "target_date": min(timeline_dates) if timeline_dates else "",
        "next_step": fields["next_step"][-1]["value"] if fields["next_step"] else "",
        "next_step_date": min(next_dates) if next_dates else "",
        "bant": bant,
        "suggested_stage": stage,
        "missing": missing,
        "evidence": {k: v for k, v in fields.items() if v},
    }


COLUMNS = {
    "generic": [
        "company",
        "contact",
        "amount",
        "currency",
        "decision_makers",
        "pains",
        "competitors",
        "target_date",
        "next_step",
        "next_step_date",
        "stage",
        "missing",
    ],
    "hubspot": [
        "Company name",
        "Contact",
        "Amount",
        "Currency",
        "Decision makers",
        "Pain points",
        "Competitors",
        "Close date",
        "Next step",
        "Next activity date",
        "Deal stage",
        "Missing info",
    ],
    "pipedrive": [
        "Organization",
        "Person",
        "Value",
        "Currency",
        "Decision makers",
        "Notes",
        "Competitors",
        "Expected close date",
        "Next activity",
        "Next activity due date",
        "Stage",
        "Missing info",
    ],
}


def to_csv(r: dict, flavour: str = "generic") -> str:
    values = [
        r["company"],
        r["contact"],
        "" if not r["budget"] else f"{r['budget']['amount']:.2f}",
        "" if not r["budget"] else r["budget"]["currency"],
        "; ".join(r["decision_makers"]),
        "; ".join(r["pains"]),
        "; ".join(r["competitors"]),
        r["target_date"],
        r["next_step"],
        r["next_step_date"],
        r["suggested_stage"],
        ", ".join(r["missing"]),
    ]
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(COLUMNS[flavour])
    wr.writerow(values)
    return buf.getvalue()


def render(r: dict) -> str:
    b = r["budget"]
    budget_text = "-" if not b else f"{b['amount']:,.0f} {b['currency']} ({b['text']})"
    lines = [
        f"Company:          {r['company'] or '-'}",
        f"Contact:          {r['contact'] or '-'}",
        f"Budget:           {budget_text}",
        f"Decision makers:  {'; '.join(r['decision_makers']) or '-'}",
        f"Pains:            {'; '.join(r['pains']) or '-'}",
        f"Competitors:      {', '.join(r['competitors']) or '-'}",
        f"Timeline:         {r['target_date'] or '-'}  {'; '.join(r['timeline'])}",
        f"Next step:        {r['next_step'] or '-'}  {r['next_step_date']}",
        f"Suggested stage:  {r['suggested_stage']}",
    ]
    if r["missing"]:
        lines.append("Missing (ask next time): " + ", ".join(r["missing"]))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Extract CRM fields (BANT, next step, stage) from discovery-call notes.")
    p.add_argument("path", help="notes file (.txt or .md), or - for stdin")
    p.add_argument("--json", action="store_true", help="print JSON with evidence line numbers")
    p.add_argument("--csv", metavar="FILE", help="write a one-row CSV for CRM import")
    p.add_argument("--crm", choices=sorted(COLUMNS), default="generic", help="CSV column names (default generic)")
    p.add_argument("--today", help="reference date YYYY-MM-DD for relative dates (default: today)")
    args = p.parse_args(argv)
    try:
        today = dt.date.fromisoformat(args.today) if args.today else None
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8") as fh:
                text = fh.read()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    r = extract(text, today)
    if args.csv:
        try:
            with open(args.csv, "w", encoding="utf-8", newline="") as fh:
                fh.write(to_csv(r, args.crm))
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    print(json.dumps(r, indent=2, ensure_ascii=False) if args.json else render(r))
    return 1 if r["missing"] else 0


if __name__ == "__main__":
    sys.exit(main())
