# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | who to target, ICP, buyer personas, which segments win | `sales-icp-builder` |
   | researching a company or account before outreach or a call | `sales-prospect-brief` |
   | cold email, follow-ups, LinkedIn notes, checking drafts for spam | `sales-outreach-sequence` |
   | replying to "too expensive", "not now", "send info", battle cards | `sales-objection-handling` |
   | discovery-call prep, qualification questions, call notes to CRM | `sales-discovery-call` |
   | proposal, quotation or statement of work after discovery | `sales-proposal-outline` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Never send emails, LinkedIn messages, connection requests, WhatsApp or SMS on the user's
  behalf, and never automate those platforms. Draft only; the user sends.
- No fabricated claims: do not invent results, client names, testimonials, reviews, awards,
  social proof, urgency or scarcity. Use only facts the user confirms or a cited source shows.
- Respect opt-outs and anti-spam law: every cold email carries an opt-out line; a "no" or
  "stop" ends the sequence. Mention CAN-SPAM (US) and PECR/GDPR (UK/EU) basics when relevant;
  this is not legal advice.
- Research uses public business information only. Do not scrape personal profiles, guess or
  harvest personal emails or phone numbers, or use leaked or paywalled data. Never use
  personal traits (age, religion, family, health, politics) in outreach.
- CRM exports and call notes are confidential: scripts are offline and read-only; quote only
  what is needed, and confirm extracted fields with the user before they go into a CRM.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.10+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com` companies and obviously fake names
  and numbers in fixtures.
