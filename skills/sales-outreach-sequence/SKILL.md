---
name: sales-outreach-sequence
description: Write honest cold email sequences (first email plus 2-4 follow-ups) and LinkedIn connection notes and follow-up messages in English or Bangla, personalised from a prospect brief, then check every draft with a script that flags spammy or unsupported claims (guaranteed, 100%, risk-free, act now, best in the market), fake Re or Fwd subjects, long subjects, emails outside about 50-125 words, LinkedIn connection notes over 300 characters (200 on some free accounts), unresolved placeholders like {first_name}, too many links, a missing or multiple call to action, a missing opt-out line, exclamation marks, ALL CAPS and filler openers like I hope this email finds you well. Use when the user asks for a cold email, outreach or follow-up sequence, a LinkedIn connection request or InMail, a reply-rate review of existing templates, or wants to check drafts for spam words before sending. The agent drafts only and never sends.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only; nothing is sent.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales outreach sequence

Short, specific, honest messages get replies; templates full of claims get filtered as spam
and damage the sender's domain. This skill drafts a sequence and lints it. The user reviews
and sends every message themselves.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Write a cold email to garment exporters about our ERP"
- "Give me a 4-step follow-up sequence", "write a LinkedIn connection note"
- "Why are my cold emails not getting replies?", "check this template for spam words"

## When not to use

- Who to target: `sales-icp-builder`; facts about one company: `sales-prospect-brief`
- Replies to objections in an existing thread: `sales-objection-handling`
- Newsletters or marketing campaigns to opted-in lists (different rules and tools)
- Bulk sending, scraping emails or automating LinkedIn actions: refuse and explain the
  platform and legal risk

## Workflow

1. **Collect inputs.** Offer (one sentence), ICP or persona, one proof point that is true and
   checkable (a named client with permission, a measured result, a case study link), the
   prospect brief or hook, sender name and role, language (English, Bangla or both), and the
   region of the recipients (it decides the legal rules below).
2. **Pick a sequence shape** from [references/sequence-templates.md](references/sequence-templates.md):
   email only (4 touches over about 14 days) or email plus LinkedIn. Each touch adds something
   new (an insight, a resource, a question); never "just bumping this".
3. **Draft each message** with this structure: personal first line from the hook; the problem
   in their words; one proof point; one low-friction question as the call to action. Subject
   lines: 2-6 words, lower case is fine, no clickbait, never fake "Re:".
4. **Use only true claims.** Do not invent results, client names, testimonials, "as seen in",
   urgency or scarcity. If the user has no proof yet, write around curiosity and relevance.
5. **Add an opt-out line** to every cold email ("If this is not relevant, reply no and I will
   not follow up.") and remind the user of sender identity rules: real name, company and a
   postal address where required (CAN-SPAM in the US); a lawful basis and an easy opt-out for
   business contacts in the UK and EU (PECR, GDPR legitimate interests). Respect every
   unsubscribe immediately.
6. **Lint the drafts.** Save them to a file with one `##` heading per message and run:
   ```bash
   python3 scripts/outreach_lint.py sequence.md
   python3 scripts/outreach_lint.py linkedin.md --channel linkedin
   python3 scripts/outreach_lint.py linkedin.md --channel linkedin --free-account --json
   ```
   Headings containing "connect" or "invite" are treated as LinkedIn connection notes; email
   headings with "follow" or a number 2-5 are follow-ups. Fix every error and most warnings,
   then lint again. Exit 0 means clean.
7. **Hand over** the final sequence with send-day offsets, the personalisation fields the user
   must fill, and sending advice: warm up new domains, send in small daily batches from a real
   mailbox, stop the sequence on any reply.

## Output

```text
Sequence: Ops leads at RMG exporters (email, 4 touches, 14 days)
Day 1  Subject: audit prep at {company}
       Hi {first_name}, saw {company} is hiring a compliance officer ... Worth a 15-minute call next week?
       If this is not relevant, reply no and I will not follow up.
Day 4  Follow-up: one checklist we use for buyer audits (no link, offer to send)
Day 9  Follow-up: short case: Example Knit cut audit prep from 3 weeks to 6 days
Day 14 Last note: closing the loop, happy to reconnect next quarter
Lint: 4 messages, 0 errors, 0 warnings
Fill before sending: {first_name}, {company}
```
