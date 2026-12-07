---
name: sales-discovery-call
description: Prepare and follow up a sales discovery call. Before the call it builds an agenda, hypotheses from the prospect brief and a question list using SPIN (situation, problem, implication, need-payoff), BANT (budget, authority, need, timeline) or MEDDIC (metrics, economic buyer, decision criteria, decision process, identify pain, champion). After the call a script turns raw notes (labelled lines like Budget or Next step, or free text) into CRM fields with the source line for each - budget in BDT, Tk, Taka, ৳, lakh, crore, Bangla digits or USD, decision makers, pains, competitors, target date, next step and its date, a suggested deal stage and the questions still missing - as JSON or a one-row CSV with generic, HubSpot or Pipedrive column names. Use when the user has a discovery, sales or first meeting coming up, asks what to ask a prospect, or pastes call notes or a transcript summary and wants CRM fields, a deal update or a follow-up email.
license: MIT
compatibility: Python 3.10+ standard library only. Offline; writes only the CSV file named with --csv.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales discovery call

Discovery decides whether there is a deal at all. Prepare hypotheses, ask more than you
talk, and capture what was said in the CRM the same day. The script does the capture; the
agent checks it against the notes and the user confirms before anything goes into a CRM.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "I have a discovery call with Example Ltd tomorrow, help me prepare"
- "What questions should I ask to qualify this lead?"
- "Here are my call notes, fill the CRM fields and draft the follow-up email"

## When not to use

- Researching the company itself: `sales-prospect-brief` (run it first)
- Answering a specific pushback raised on the call: `sales-objection-handling`
- Writing the proposal afterwards: `sales-proposal-outline`

## Workflow

### Before the call

1. **Read the brief** (or create one with `sales-prospect-brief`) and write 2-3 hypotheses:
   which pain they likely have and why now.
2. **Pick a framework.** BANT for small, fast deals; SPIN for consultative selling; MEDDIC for
   larger deals with several stakeholders. Question banks are in
   [references/discovery-questions.md](references/discovery-questions.md).
3. **Build a 30-minute agenda**: 2 min purpose and agenda check, 18 min their situation and
   problems, 5 min short relevant example (not a full demo), 5 min next step with a date.
   Prepare 8-10 questions; mark the 3 that must be answered.

### After the call

4. **Get the notes** as text. Labelled lines work best (`Budget:`, `Decision maker:`,
   `Pain:`, `Timeline:`, `Competitors:`, `Next step:`); free text is scanned too.
5. **Extract fields.**
   ```bash
   python3 scripts/call_notes_to_crm.py notes.md --today 2026-12-07
   python3 scripts/call_notes_to_crm.py notes.md --json
   python3 scripts/call_notes_to_crm.py notes.md --csv deal.csv --crm hubspot
   ```
   Relative dates ("next week", "in 2 weeks", "12 Jan") are resolved against `--today`.
   Exit 1 means some BANT fields or the next step are missing; list them as questions for
   the next touch.
6. **Verify every field** against the notes (the JSON shows the source line). Fix wrong
   amounts or dates by hand; never invent a value that was not said.
7. **Draft the follow-up email**: thanks, a 3-bullet recap in their words, the agreed next
   step with date and owner. The user sends it.

## Output

```text
Company: Example Traders Ltd   Contact: Rahim (Operations Manager)
Budget: 500,000 BDT (Tk 5 lakh, first year)
Decision makers: CFO approves anything above 3 lakh
Pains: manual Excel order tracking, 2-3 lost orders a week
Competitors: Zoho Inventory, Odoo
Target date: 2027-03-15   Next step: demo with CFO on 2027-01-12
Suggested stage: qualified - ready for proposal
CSV written: deal.csv (HubSpot columns). Please review before importing.
```
