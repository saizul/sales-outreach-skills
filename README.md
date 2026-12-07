# sales-outreach-skills

[![CI](https://github.com/saizul/sales-outreach-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/sales-outreach-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/sales-outreach-skills?sort=semver)](https://github.com/saizul/sales-outreach-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/sales-outreach-skills?style=social)](https://github.com/saizul/sales-outreach-skills/stargazers)

**Agent Skills that help Claude Code and Codex run honest B2B sales outreach: find your ideal customer from your own deal data, research prospects, write and lint cold email and LinkedIn sequences, handle objections, turn discovery-call notes into CRM fields, and outline proposals.**

Founders, agencies, freelancers and small sales teams spend hours on outreach that ends in
spam folders: generic templates, invented urgency, "I hope this email finds you well", five
links and no clear question. These six skills give the agent a repeatable process that starts
from evidence (which deals you actually win) and ends with a dated next step in the CRM.

- **Evidence first.** The ICP comes from your CRM export: win rate, deal size and sales cycle
  per industry, company size, city and lead source, with minimum sample sizes.
- **Honest by design.** The outreach linter flags spammy and unsupported claims, fake "Re:"
  subjects, unresolved `{placeholders}`, missing opt-out lines and LinkedIn character limits.
  Skills never invent results, clients or testimonials.
- **Nothing is sent for you.** The agent drafts; you review and send. No scraping, no
  automation of LinkedIn or email.
- **Built for Bangladesh and beyond.** Budgets in BDT, Tk, Taka and ৳ with lakh and crore and
  Bangla digits, plus USD; Bangla templates; VAT and fiscal-year notes.
- **Tested.** Standard-library Python scripts with unit tests on Python 3.10-3.13 in CI, plus
  a validator for the skill format and the plugin manifests.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [sales-icp-builder](skills/sales-icp-builder/SKILL.md) | Win rate, average won value and sales cycle per segment from a CRM deals CSV; recommends ICP segments with minimum sample sizes; ICP and persona template with disqualifiers | "Which kinds of clients should we focus on next quarter?" |
| [sales-prospect-brief](skills/sales-prospect-brief/SKILL.md) | One-page, sourced brief from public business sources: snapshot, trigger events, likely pains, people by role, personalisation hooks, open questions | "Research Example Foods before I email their marketing head" |
| [sales-outreach-sequence](skills/sales-outreach-sequence/SKILL.md) | Cold email plus follow-ups and LinkedIn notes in English or Bangla; linter for claims, length, subject, placeholders, links, CTA, opt-out, caps and filler | "Write a 4-step cold email sequence for garment exporters and check it for spam words" |
| [sales-objection-handling](skills/sales-objection-handling/SKILL.md) | Acknowledge, clarify, respond, confirm replies for price, budget, timing, existing vendor, send info, authority, trust and real no; battle cards | "They said we are too expensive compared with a freelancer. How do I reply?" |
| [sales-discovery-call](skills/sales-discovery-call/SKILL.md) | Call agenda and SPIN, BANT or MEDDIC questions; turns notes into CRM fields (budget, decision makers, pains, competitors, dates, next step, stage) as JSON or HubSpot or Pipedrive CSV | "Here are my call notes, fill the CRM fields and draft the follow-up" |
| [sales-proposal-outline](skills/sales-proposal-outline/SKILL.md) | Proposal outline and draft: summary, problem in their words, scope with exclusions, timeline, priced options with VAT and milestones, next steps | "Write a proposal for Example Traders from this call summary" |

## Examples

```bash
# Ideal customer profile from a CRM export
python3 skills/sales-icp-builder/scripts/icp_from_deals.py deals.csv --min-deals 5

# Lint an email sequence, then LinkedIn notes with the 200-character free-account limit
python3 skills/sales-outreach-sequence/scripts/outreach_lint.py sequence.md
python3 skills/sales-outreach-sequence/scripts/outreach_lint.py linkedin.md --channel linkedin --free-account

# Discovery-call notes to CRM fields and a HubSpot-ready CSV
python3 skills/sales-discovery-call/scripts/call_notes_to_crm.py notes.md --csv deal.csv --crm hubspot
```

Sample linter output (from `tests/fixtures/sequence-bad.md`):

```text
== Email 1 (first, 56 words, 292 chars)
   [ERROR] spammy-claim: '100%' reads as spam or an unsupported claim; use a specific, true fact
   [ERROR] placeholder: unresolved placeholder {first_name}
   [WARNING] filler: 'i hope this email finds you well' wastes the opening line; lead with why you are writing to them
   [WARNING] links: 3 links (keep to 1); links in first touches hurt deliverability
   [ERROR] fake-reply: subject fakes a reply or forward ('Re:'/'Fwd:') on a first email
   [WARNING] no-opt-out: no opt-out line (for example 'If this is not relevant, reply no and I will not follow up')
```

Sample CRM extraction (from `tests/fixtures/call-notes.md`):

```text
Budget:           500,000 BDT (Tk 5 lakh)
Decision makers:  Final sign off is by the CFO, who approves anything above 3 lakh.
Competitors:      Zoho Inventory, Odoo
Timeline:         2027-03-15
Next step:        demo with CFO on 12 Jan  2027-01-12
Suggested stage:  qualified - ready for proposal
```

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/sales-outreach-skills
/plugin install sales-outreach-skills@sales-outreach-skills
```

Plugin skills are namespaced, e.g. `/sales-outreach-skills:sales-outreach-sequence`. Claude also picks them up when
your request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/sales-outreach-skills.git
mkdir -p ~/.claude/skills && cp -r sales-outreach-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/sales-outreach-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/sales-outreach-skills.git
mkdir -p ~/.agents/skills && cp -r sales-outreach-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`.

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request
matches, it reads that `SKILL.md` and follows its workflow; `references/` is read only when
a step points to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Will the agent send emails or LinkedIn messages for me?**
No. Every skill drafts only. You review, personalise and send from your own mailbox or
account. The skills refuse bulk scraping and LinkedIn automation.

**Is cold email legal?**
It depends on where the recipient is. The outreach skill summarises CAN-SPAM (US) and
PECR/GDPR (UK and EU) basics and always adds an opt-out line, but this is not legal advice.

**Does my CRM data leave my computer?**
The scripts are offline and read-only. Remove contact names and emails from exports before
sharing them with any chat you do not control; the ICP analysis needs company attributes only.

**Which CRMs work?**
Any CSV export. Column names are matched flexibly (HubSpot, Pipedrive, Zoho, Salesforce and
plain spreadsheets have been considered); the notes extractor writes generic, HubSpot or
Pipedrive column names.

## Roadmap

Ideas for new skills and checks (good first contributions):

- `sales-win-loss-review` - interview guide and themes from won and lost deals
- `sales-pipeline-review` - stale deals, missing next steps and forecast hygiene from a CRM export
- `sales-whatsapp-followup` - permission-based WhatsApp follow-up templates for Bangladesh
- `outreach_lint.py`: Bangla spam-phrase list and readability score
- `icp_from_deals.py`: combine two dimensions (industry x size) with confidence intervals

## Contributing

New checks, anonymised fixtures and fixes are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately
as described in [SECURITY.md](SECURITY.md). HubSpot, Pipedrive, LinkedIn and other names are
trademarks of their owners; this project is independent.

## Author

Built by Saizul Amin - [saizul.com](https://saizul.com/).

## License

[MIT](LICENSE) (c) Saizul Amin
