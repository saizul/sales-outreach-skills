---
name: sales-prospect-brief
description: Write a one-page prospect or account research brief before outreach or a sales call, using only public business sources (company website, news, press releases, job posts, annual reports, the company LinkedIn page, public social posts by the company, review sites, trade directories). Produces company snapshot, likely priorities and trigger events, possible pains tied to the user's offer, people and roles to approach, personalisation hooks with their source, risks and open questions, all with links and dates, and clearly separates facts from guesses. Use when the user asks to research a prospect, company or account, prepare for a first call or meeting, find a personalisation angle, or asks what a company might need before reaching out.
license: MIT
compatibility: No script. Needs web access through the agent's own tools for fresh sources; works from pasted text otherwise.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales prospect brief

A short, sourced brief that lets the user write one relevant sentence to a prospect and walk
into a call prepared. Accuracy beats volume: every fact has a source and a date, and every
guess is labelled as a guess.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Research Example Foods Ltd before I email them"
- "I have a call with their marketing head tomorrow, brief me"
- "Find a personalisation hook for these 5 companies"

## When not to use

- Deciding which kinds of companies to target: `sales-icp-builder`
- Writing the outreach itself: `sales-outreach-sequence`
- Background checks on private individuals; this skill researches businesses and people's
  public professional roles only

## Workflow

1. **Confirm the target and the offer.** Company name, website, country, and what the user
   sells. Without the offer you cannot connect their priorities to a reason to talk.
2. **Collect public sources only.** Company website (about, products, careers, news), recent
   news and press releases, job posts, annual reports or listed-company disclosures, the
   company LinkedIn page, public posts by the company, review sites and trade directories.
   Do not scrape personal profiles, guess personal emails, or use leaked or paywalled data.
   Note the date of each source; anything older than 12 months is background only.
3. **Extract signals.** Growth (hiring, new branches, funding), change (new leader, new
   product, rebrand, regulation), and friction (complaints, outdated site, slow hiring for a
   role the user's offer replaces). Use the checklist in
   [references/brief-template.md](references/brief-template.md).
4. **Map people by role, not by private detail.** Name the likely economic buyer, champion
   and user by title. Use a person's name only if it is on the company site or a public
   professional page, and never infer age, religion, family or other personal traits.
5. **Write hooks.** Two or three specific, verifiable observations that connect to the offer,
   each with its source. A good hook is about their business, not flattery.
6. **List open questions** to ask on the first call, and risks (budget season, a competitor
   already in place, a recent layoff).
7. **Deliver the brief** in the format below; keep it to one page.

## Output

```markdown
# Example Foods Ltd - prospect brief (2026-12-07)
Snapshot: Dhaka-based packaged snacks maker, about 300 staff, sells through 4,000 retailers (website, About page)
Signals: hiring 2 "Digital Marketing Executive" roles (careers page, 2026-11-20); launched an online shop (news, 2026-10-05)
Likely priorities (guess): online sales growth, retailer reorder tracking
Hook 1: Their new online shop has no product reviews yet; we set up review collection for 3 FMCG brands. (shop.example.com, checked 2026-12-07)
People by role: Head of Marketing (champion), MD (signs), Sales Ops (user)
Open questions: Who owns the online shop target? What tool do retailers order through today?
Risks: Fiscal year starts July; budgets may be fixed already.
Sources: [1] example.com/about ... [4] news link
```
