#!/usr/bin/env python3
"""Lint cold email, follow-up and LinkedIn message drafts before anyone sends them.

Input is a .txt or .md file. Several messages can live in one file: each starts at a
Markdown heading ('## Email 1', '### Follow-up 2') or is separated by a line of '---'.
An optional 'Subject: ...' line sets the email subject.

Checks per message: spammy or unsupported claims, subject length, body word count, LinkedIn
character limits, unresolved placeholders, link count, a single clear call to action, an
opt-out line in emails, exclamation marks, ALL CAPS words and stock filler openers.

Exit codes: 0 = no warnings or errors, 1 = findings, 2 = error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

CLAIMS = [
    r"guaranteed?",
    r"100\s?%",
    r"risk[- ]free",
    r"act now",
    r"limited time",
    r"once in a lifetime",
    r"no obligation",
    r"double your",
    r"triple your",
    r"10x your",
    r"instant(?:ly)? (?:results|growth|leads)",
    r"best in (?:the )?(?:world|market|industry|bangladesh)",
    r"number one|#1",
    r"click here",
    r"free money",
    r"cash bonus",
    r"winner",
    r"urgent",
    r"miracle",
    r"no catch",
    r"you have been selected",
    r"lowest price",
]
FILLER = [
    r"i hope (?:this|my) (?:e-?mail|message|note) finds you well",
    r"i hope you(?:'re| are) (?:doing )?well",
    r"my name is \w+ and i",
    r"i wanted to reach out",
    r"just checking in",
    r"just following up",
    r"just bumping this",
    r"touching base",
    r"i know you(?:'re| are) busy",
    r"sorry to bother",
]
CTA = [
    r"\?\s*$",
    r"\bworth a (?:quick )?(?:chat|call|look)\b",
    r"\b(?:open|free) (?:to|for) a\b",
    r"\bbook (?:a|your)\b",
    r"\bschedule\b",
    r"\breply\b",
    r"\bcalendar\b",
    r"\bcall\b",
    r"\bchat\b",
    r"\bmeeting\b",
]
OPT_OUT = re.compile(
    r"unsubscribe|opt[- ]?out|not (?:the right|relevant|interested)|let me know (?:if|and) i(?:'ll| will) stop|"
    r"won'?t (?:email|contact|follow up)|stop (?:emailing|contacting)|reply ['\"]?(?:no|stop)|আর মেইল",
    re.I,
)
PLACEHOLDER = re.compile(
    r"\{\{[^}]*\}\}|\{[A-Za-z_][A-Za-z0-9_ ]*\}|\[[A-Z][A-Za-z _/]*\](?!\()|<[A-Z][A-Za-z _]*>|\bXX+\b|\bTODO\b"
)
LINK = re.compile(r"https?://\S+|www\.\S+", re.I)
ALLOWED_CAPS = {"CEO", "CTO", "CFO", "COO", "CMO", "HR", "SaaS", "SEO", "CRM", "ERP", "API", "B2B", "B2C", "ROI", "KPI"}
ALLOWED_CAPS |= {
    "BDT",
    "USD",
    "AI",
    "IT",
    "UK",
    "US",
    "USA",
    "EU",
    "BD",
    "FAQ",
    "PDF",
    "SME",
    "SMS",
    "OK",
    "LLC",
    "LTD",
}
ALLOWED_CAPS |= {"GDPR", "PECR", "VAT", "POS", "UX", "UI", "QA", "PR", "HQ", "Q1", "Q2", "Q3", "Q4", "NGO", "RMG"}

LIMITS = {
    "email": {"words": (50, 125), "subject_chars": 60},
    "linkedin": {"connection_chars": 300, "free_connection_chars": 200, "message_words": (20, 120)},
}


def split_messages(text: str) -> list[dict]:
    msgs: list[dict] = []
    title, buf = "message 1", []
    for line in text.splitlines():
        heading = re.match(r"^#{1,4}\s+(.+?)\s*$", line)
        if heading or re.match(r"^-{3,}\s*$", line):
            if "\n".join(buf).strip():
                msgs.append({"title": title, "raw": "\n".join(buf)})
            title = heading.group(1) if heading else f"message {len(msgs) + 2}"
            buf = []
        else:
            buf.append(line)
    if "\n".join(buf).strip():
        msgs.append({"title": title, "raw": "\n".join(buf)})
    for m in msgs:
        subject = ""
        body_lines = []
        for line in m["raw"].splitlines():
            sm = re.match(r"^\s*subject\s*:\s*(.*)$", line, re.I)
            if sm and not subject:
                subject = sm.group(1).strip()
            else:
                body_lines.append(line)
        m["subject"] = subject
        m["body"] = "\n".join(body_lines).strip()
    return msgs


def words(text: str) -> int:
    return len(re.findall(r"[\w'’-]+", text))


def kind_of(msg: dict, channel: str) -> str:
    t = msg["title"].lower()
    if channel == "linkedin":
        return "connection" if re.search(r"connection (?:note|request)|\binvit|^connect\b|\bnote\b", t) else "message"
    return "follow-up" if re.search(r"follow|bump|break-?up|nudge|\b(?:2|3|4|5)\b", t) else "first"


def lint_message(msg: dict, channel: str, free_account: bool = False) -> list[dict]:
    f: list[dict] = []
    body, subject = msg["body"], msg["subject"]
    full = f"{subject}\n{body}"
    low = full.lower()

    def add(sev, code, detail):
        f.append({"severity": sev, "code": code, "detail": detail})

    for pat in CLAIMS:
        m = re.search(rf"(?<!\w)(?:{pat})(?!\w)", low)
        if m:
            add(
                "error",
                "spammy-claim",
                f"'{m.group(0)}' reads as spam or an unsupported claim; use a specific, true fact",
            )
    for pat in FILLER:
        m = re.search(pat, low)
        if m:
            add("warning", "filler", f"'{m.group(0)}' wastes the opening line; lead with why you are writing to them")
    for ph in sorted(set(PLACEHOLDER.findall(full))):
        add("error", "placeholder", f"unresolved placeholder {ph}")
    links = LINK.findall(body)
    max_links = 0 if channel == "linkedin" and kind_of(msg, channel) == "connection" else 1
    if len(links) > max_links:
        add("warning", "links", f"{len(links)} links (keep to {max_links}); links in first touches hurt deliverability")
    bangs = body.count("!") + subject.count("!")
    if bangs > 1:
        add("warning", "exclamation", f"{bangs} exclamation marks; keep it calm (at most one)")
    caps = [w for w in re.findall(r"\b[A-Z]{3,}\b", full) if w not in ALLOWED_CAPS]
    if caps:
        add("warning", "all-caps", "ALL CAPS words: " + ", ".join(sorted(set(caps))))

    cta_hits = [p for p in CTA if re.search(p, body.strip(), re.I | re.M)]
    questions = body.count("?")
    k = kind_of(msg, channel)
    if not cta_hits and k != "connection":
        add("warning", "no-cta", "no clear call to action; end with one low-friction question")
    elif questions > 2:
        add("warning", "many-asks", f"{questions} questions; keep one clear ask")

    n = words(body)
    if channel == "email":
        lo, hi = LIMITS["email"]["words"]
        if k == "follow-up":
            lo, hi = 20, 100
        if n > hi:
            add("warning", "too-long", f"{n} words (aim for {lo}-{hi})")
        elif n < lo:
            add("info", "too-short", f"{n} words (aim for {lo}-{hi}); make sure the reason for writing is clear")
        if k == "first" and not subject:
            add("error", "no-subject", "no 'Subject:' line")
        if subject:
            if len(subject) > LIMITS["email"]["subject_chars"]:
                add(
                    "warning",
                    "subject-long",
                    f"subject is {len(subject)} characters (keep under 60, ideally 2-6 words)",
                )
            if re.match(r"^\s*(re|fwd?)\s*:", subject, re.I) and k == "first":
                add("error", "fake-reply", "subject fakes a reply or forward ('Re:'/'Fwd:') on a first email")
        if not OPT_OUT.search(body):
            add(
                "warning",
                "no-opt-out",
                "no opt-out line (for example 'If this is not relevant, reply no and I will not follow up')",
            )
    else:
        chars = len(body)
        if k == "connection":
            limit = (
                LIMITS["linkedin"]["free_connection_chars"] if free_account else LIMITS["linkedin"]["connection_chars"]
            )
            if chars > limit:
                add("error", "too-long", f"connection note is {chars} characters (limit {limit})")
            elif not free_account and chars > LIMITS["linkedin"]["free_connection_chars"]:
                add("info", "free-limit", f"{chars} characters; some free accounts allow only 200")
        else:
            lo, hi = LIMITS["linkedin"]["message_words"]
            if n > hi:
                add("warning", "too-long", f"{n} words (aim for {lo}-{hi})")
        if re.search(r"\b(?:quick call|book a demo|buy|pricing)\b", low) and k == "connection":
            add("warning", "pitch-in-invite", "pitching in a connection note lowers acceptance; connect first")
    return f


def lint(text: str, channel: str = "email", free_account: bool = False) -> list[dict]:
    out = []
    for m in split_messages(text):
        out.append(
            {
                "title": m["title"],
                "kind": kind_of(m, channel),
                "subject": m["subject"],
                "words": words(m["body"]),
                "chars": len(m["body"]),
                "findings": lint_message(m, channel, free_account),
            }
        )
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Lint cold email and LinkedIn outreach drafts.")
    p.add_argument("path", help="draft file (.txt or .md), or - for stdin")
    p.add_argument("--channel", choices=["email", "linkedin"], default="email")
    p.add_argument("--free-account", action="store_true", help="LinkedIn: use the 200-character connection note limit")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8") as fh:
                text = fh.read()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not text.strip():
        print("error: input is empty", file=sys.stderr)
        return 2
    results = lint(text, args.channel, args.free_account)
    if args.json:
        print(json.dumps({"channel": args.channel, "messages": results}, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"== {r['title']} ({r['kind']}, {r['words']} words, {r['chars']} chars)")
            if not r["findings"]:
                print("   ok")
            for f in r["findings"]:
                print(f"   [{f['severity'].upper()}] {f['code']}: {f['detail']}")
    bad = any(f["severity"] in ("error", "warning") for r in results for f in r["findings"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
