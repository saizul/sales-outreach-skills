# Contributing to sales-outreach-skills

Thank you for helping! New checks, new skills, fixes, anonymised fixtures and clearer docs
are all welcome. Comment on an issue before you start so nobody else picks the same one.

## Good first issues

1. outreach_lint.py: a Bangla spam-phrase list (for example "সীমিত সময়", "১০০% নিশ্চিত")
2. outreach_lint.py: `--max-words` and `--subject-max` overrides
3. icp_from_deals.py: two-dimension segments (industry x size band)
4. icp_from_deals.py: read Excel-exported CSVs with semicolon separators
5. call_notes_to_crm.py: Bangla month names (জানুয়ারি, ফেব্রুয়ারি, ...)
6. call_notes_to_crm.py: Zoho CRM column names (`--crm zoho`)
7. New skill: win-loss review (see roadmap)

## Development setup

```bash
git clone https://github.com/saizul/sales-outreach-skills.git
cd sales-outreach-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- Skills draft messages; they never send them or automate email or LinkedIn.
- No real prospects, customers, deal values or personal data in fixtures; use example.com companies.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.
