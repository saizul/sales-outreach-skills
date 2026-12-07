---
name: sales-proposal-outline
description: Turn discovery notes into a clear sales proposal outline and first draft with executive summary, the client's problem in their own words, proposed solution, scope with inclusions and exclusions, deliverables and timeline, two or three pricing options (good, better, best) in BDT or USD with VAT and payment milestones stated, assumptions, terms, proof, and next steps with a signature or acceptance date. Flags gaps (no decision maker, no budget figure, unclear scope) before writing and never invents case studies, clients or guarantees. Use when the user asks to write or outline a proposal, quotation, statement of work, pitch document or offer for a prospect after a call, or to review an existing proposal for clarity and missing sections.
license: MIT
compatibility: No script. Works from discovery notes, CRM fields or a pasted call summary.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales proposal outline

A proposal should confirm a decision the client has nearly made, not introduce new ideas.
It mirrors their problem, shows one clear path with a few priced options, and makes the next
step easy. Keep it short: 2-5 pages for most small and mid-size deals.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Write a proposal for Example Traders based on these notes"
- "Outline a quotation / SOW for a website and CRM project"
- "Review my proposal, is anything missing?"

## When not to use

- No discovery yet: run `sales-discovery-call` first; a proposal without known budget,
  decision maker and need is a brochure
- Binding contract terms: have the user's lawyer or template cover the contract itself
- Answering one pricing objection by message: `sales-objection-handling`

## Workflow

1. **Check readiness.** From the notes or CRM fields, confirm: the problem and its cost, the
   decision maker, a budget range, the timeline and the decision criteria. List any gap and
   ask the user whether to proceed or get the answer first.
2. **Outline** using [references/proposal-template.md](references/proposal-template.md). Use
   the client's words for the problem section; quote the call where possible.
3. **Scope tightly.** List inclusions, explicit exclusions, client responsibilities and
   assumptions. Unclear scope is the main source of disputes later.
4. **Price in options.** Two or three options anchored on outcomes, each with what is
   included, price, VAT treatment, payment milestones and validity date. Mark the recommended
   option. Use only prices the user gives you.
5. **Add proof the user can verify**: relevant past work with permission, references, a pilot
   offer. Never invent clients, numbers or testimonials, and never promise guaranteed results.
6. **Close with next steps**: what to sign or approve, by when, and what happens in week one.
7. **Review** for length, jargon and consistency of numbers between sections, then hand over
   as Markdown (or the format the user needs).

## Output

```markdown
# Proposal: Order tracking for Example Traders Ltd (draft, 2026-12-07)
1. Summary: replace manual Excel order tracking to stop 2-3 lost orders a week; live by 15 March 2027
2. Your situation (from our call on 2026-12-05) ...
3. Proposed solution ...
4. Scope: included / not included / your team provides
5. Timeline: 10 weeks, 4 milestones
6. Options: A Inventory only BDT 2.8 lakh | B Inventory + billing BDT 4.6 lakh (recommended) | C B + 12 months support BDT 5.9 lakh; prices exclude 15% VAT; 40/40/20 milestones; valid to 2027-01-15
7. Why us: 2 similar projects (references on request)
8. Next steps: approve option by 2027-01-15, kickoff 2027-01-20
Gaps flagged: decision criteria not confirmed with the CFO
```
