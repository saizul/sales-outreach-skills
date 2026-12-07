---
name: sales-objection-handling
description: Respond to sales objections honestly with an acknowledge, clarify, respond, confirm pattern, for price (too expensive, cheaper quote elsewhere), no budget, bad timing, already have a vendor or doing it in-house, send me some information, need to talk to my boss or partner, not interested, and trust concerns (never heard of you, small company), in English or Bangla, for email, LinkedIn, WhatsApp or live calls. Produces the reply, the clarifying question to ask, and what to log in the CRM. Use when the user pastes a prospect's objection or brush-off reply and asks how to answer, wants an objection-handling cheat sheet or battle card for a team, or is preparing for a negotiation or pricing conversation.
license: MIT
compatibility: No script. Works from the pasted conversation and the user's offer and pricing.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Sales objection handling

An objection is information: it tells you what is missing (value, trust, urgency, authority
or fit). The goal is to find out which one, answer truthfully, and either move forward or
close the conversation politely. Pressure tactics and invented facts are out of bounds.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "They said it's too expensive, how do I reply?"
- "Prospect replied 'send me some info', what now?"
- "Make an objection cheat sheet for our sales team"

## When not to use

- First-touch messages: `sales-outreach-sequence`
- Building the full proposal or pricing options: `sales-proposal-outline`
- Complaints from existing customers (support, refunds); that is customer support, not sales

## Workflow

1. **Get the context.** The exact words of the objection, the channel, the stage (cold reply,
   after demo, after proposal), what was offered and at what price, and what the user can
   truly change (scope, payment terms, start date; not facts).
2. **Classify the objection** using [references/objections.md](references/objections.md):
   value, budget, timing, status quo or competitor, authority, information request, trust, or
   a real no. A brush-off on a cold email is usually "not now", not a debate.
3. **Write the reply** with the four steps:
   - Acknowledge: show you heard it, without arguing.
   - Clarify: one question to find the real issue ("too expensive compared with what?").
   - Respond: a true, specific answer (smaller first phase, payment schedule, proof, or honest
     "we are not the cheapest because ...").
   - Confirm: a small next step, or permission to close the loop.
4. **Respect a real no.** "Not interested" or "please stop" ends the sequence; reply once
   politely at most and log the opt-out. Never argue or keep following up.
5. **Note discounts carefully.** Never offer a discount without a trade (longer term, upfront
   payment, case study permission) and only within limits the user confirms.
6. **Log it.** Give the CRM note: objection type, the real concern discovered, next step, date.

## Output

```text
Objection type: value (comparing with a freelancer quote)
Reply:
  Thanks for being direct, that helps. To compare fairly, does the other quote include
  the training and the first 3 months of support? If budget is the main blocker, we can start
  with the inventory module only (BDT 1.2 lakh) and add billing after you see results.
  Would that work as a first step?
Ask next: What would the project need to deliver to be worth BDT 3 lakh to you?
CRM note: objection=price/value; competitor=freelancer quote; next step=send phase-1 scope by 2026-12-10
```
