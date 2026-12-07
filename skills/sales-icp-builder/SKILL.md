---
name: sales-icp-builder
description: Build an ideal customer profile (ICP) and buyer personas from evidence, not guesses. A script reads a CRM deals export (CSV from HubSpot, Pipedrive, Zoho, Salesforce or a spreadsheet, with flexible headers for industry, company size, country, city, deal value, stage or status, cycle days or created and closed dates, lead source) and reports win rate, average won deal value and sales cycle per segment, then recommends the segments that win most often and pay most, with a minimum sample size so one lucky deal does not define the ICP. Values in BDT, Taka, lakh, crore or USD are understood. Use when the user asks who to sell to, wants an ICP, target market, ideal client, buyer persona or target account list criteria, asks which industries or company sizes close best, or wants to focus outreach before writing a sequence.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only; the CRM export never leaves the machine.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales ICP builder

An ideal customer profile says which companies to spend outreach time on and which to
ignore. The best ICP comes from your own won and lost deals; opinions fill the gaps only
where data is thin. Be explicit about which parts are evidence and which are assumptions.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Who should we target?", "write our ICP", "build buyer personas"
- "Which industries or company sizes close best for us?"
- Before a new outbound campaign, a target account list or a sequence
- A founder or agency with a handful of clients asking which kind to find more of

## When not to use

- Researching one specific company: `sales-prospect-brief`
- Writing the messages: `sales-outreach-sequence`
- Market sizing for investors (TAM/SAM/SOM) needs a different method and sources

## Workflow

1. **Get the data.** Ask for a CRM deals export (CSV) with closed deals, won and lost. Remove
   contact names and emails first; the analysis needs only company attributes. With no CRM,
   a spreadsheet of past clients and lost pitches works. With fewer than about 15 closed
   deals, say the ICP is a hypothesis and lean on the interview questions in
   [references/icp-template.md](references/icp-template.md).
2. **Run the analysis.**
   ```bash
   python3 scripts/icp_from_deals.py deals.csv
   python3 scripts/icp_from_deals.py deals.csv --min-deals 3 --top 5
   python3 scripts/icp_from_deals.py deals.csv --json
   ```
   Columns are matched by common names (Industry, Company size or Employees, Country, City,
   Amount or Deal value, Stage or Status, Cycle days or Created/Close date, Source). Only
   deals whose stage reads won or lost are used. Exit 1 means no segment had enough deals.
3. **Read the table critically.** A segment with high win rate but small deal value may still
   be worth less than a medium segment with large deals; the score is win rate times average
   won value. Note segments listed as promising but too small to trust and treat them as
   experiments.
4. **Add the qualitative layer.** Ask the user (or read won-deal notes) for the trigger events,
   pains, buying roles and objections behind the best segments. Fill the ICP template.
5. **Write disqualifiers.** List the signals of a bad fit (too small, wrong region, no budget
   owner, needs features you do not have). Disqualifiers save more time than the ICP itself.
6. **Hand off.** Offer next steps: build a target list with these filters, research accounts
   with `sales-prospect-brief`, and write messages with `sales-outreach-sequence`.

## Output

```text
ICP (evidence: 64 closed deals, Jan-Nov 2026)
Firmographics: garment exporters and logistics firms, 51-200 employees, Dhaka and Chattogram
Win rate 46% vs 28% overall; avg won deal BDT 4.2 lakh; cycle 34 days
Trigger events: new buyer compliance audit, opening a second factory, ERP migration
Buying roles: owner or MD signs; operations head champions; accounts head checks cost
Disqualifiers: under 10 staff, no dedicated operations person, wants a one-off project only
Assumptions to test: pharmaceutical distributors (2 wins of 3, too few deals to trust)
```
