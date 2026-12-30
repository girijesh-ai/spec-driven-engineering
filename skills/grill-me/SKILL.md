---
name: grill-me
description: Use when a plan, spec, or design decision feels shaky and needs to be pressure-tested before it's built on, or spec-from-idea has written an architectural spec — settles the safe choices itself and interviews the user, one question at a time, on the critical ones.
---

# grill-me
Status: stable

## Overview

A standalone pressure-test, or the last step of `spec-from-idea` on every
architectural spec. The goal is to surface the question that would embarrass
the plan later, now, while it's still cheap to answer.

## When to use

- A spec or plan is about to be approved and something about it feels
  hand-wavy, but it's not clear what
- A design decision was made quickly and needs a real check before other
  work builds on top of it
- `spec-from-idea` has just written an architectural spec file — always,
  before `plan-from-spec`

## Sort every question first

Each question you find goes in exactly one bin:

| Bin | When | Do |
|---|---|---|
| **Fact** | The code, docs or a quick experiment can answer it | Find out yourself (or dispatch a subagent) and state what you found |
| **Decide** | The spec, the repo, the standards or the user's earlier answers point to one answer, it's cheap to undo later, and nothing in the Ask row applies | Write it into the spec. List it under `DECIDED FOR YOU:`, one line each with one "because" |
| **Ask** | Any of these: a public interface, schema or data model, new ones included (other code will depend on them); data loss or a step that can't be undone; security, auth, privacy or licensing; cost or new infrastructure; it changes the Goals or Non-Goals; it contradicts something the user said; two reasonable answers lead to different designs | Ask the user, one at a time (Process below) |

The Ask row decides, not how sure you feel: a confident wrong call on an
interface or a deletion is exactly what this skill exists to catch. How
an Ask item is done (the safeguards on a delete, the scope of a grant)
is part of it: ask that too. When in doubt between Decide and Ask, ask.
If the user says "ask me everything", every decision goes to Ask.

Show the `DECIDED FOR YOU:` list before the first question, so the user
can overturn any item in one reply. Never answer an Ask question on the
user's behalf: stop after each one and wait. If nobody can answer (an
unattended run), say "grill-me needs a live answer here; running
unattended", keep the decided items flagged as such, and list every Ask
question under Open Questions instead of resolving it.

## Think on an Opus model

Finding and sorting the questions is the judgement this skill rests on, so
it runs on an Opus-class model. At the start of each round, call the Agent
tool with `model: "opus"`. Give it the spec or plan path, the user's
answers so far, and the path of this `SKILL.md`, to read and apply as
written: a summary loses the Ask row. Ask it to return the three bins,
each Ask question with its `GUESS:`. You then show the
decided list and ask the first Ask question only, ending the message at
its `GUESS:`; the user's answers start the next round. If this session
already runs on an Opus model, do it inline. If the Agent tool or the
model isn't available, say so and do it inline.

## Process

1. **Start from the plan/spec as written**, not from scratch. Read it
   fully first, then run the Opus round (above) to sort. An empty or
   small repo is no reason to skip it: the sorting is the hard part.
2. **Ask the question that breaks the happy path**, not the question that
   confirms it. "What happens when X is empty/absent/concurrent/huge?"
   beats "does this handle X?" Every question carries your own
   recommended answer: `Q: <question>` / `GUESS: <your answer and why>`.
   Word the `Q:` so "yes" accepts your `GUESS:`.
   One question means one decision, not several bundled under one `Q:`.
   End the message at the `GUESS:` — no "and if so, also tell me…"
   follow-ups; those are the next questions, asked after this answer.
   The requester reacts to a concrete position faster than to an open
   question, and a wrong guess surfaces the gap just as well.
   Word both plainly: call the Skill tool with `plain-technical-writing`
   before the first question. `Q:` is one sentence in the requester's own
   words; `GUESS:` is the answer plus one "because", at most 2 sentences.
   Any term a new graduate engineer wouldn't know, including the
   project's own names, gets a short gloss in brackets the first time.
   Finding an edge case is not the same as having to handle it. Weigh how
   likely it is at the spec's stated scale and what breaks if it's not
   handled. "Out of scope" and "fail with a clear error" are real answers,
   and often the right `GUESS:`.
3. **Follow every "we'll handle that later" to its actual answer.**
   "Later" is not an answer — either resolve it now or move it explicitly
   to Open Questions/Non-Goals with a stated reason.
4. **Keep going past the first satisfying answer.** One good answer often
   hides the next unexamined branch. Stop when you can predict the
   requester's answer to your next three questions — not when the first
   few felt resolved. Each round's answers can move an item between bins:
   re-sort before the next round.
5. **Summarize what changed, then get an explicit yes.** List every
   question that led to a real change in the spec/plan, every one that
   confirmed the original was right, and the `DECIDED FOR YOU:` list.
   "Sounds good", "sure", "whatever you think" are not a yes — ask which
   change they disagree with.

## Common mistakes

| Mistake | Fix |
|---|---|
| Turning every edge case found into a requirement | Weigh likelihood at the stated scale and the cost of not handling it; out of scope or a clear error is often enough |
| Asking questions the plan already answers | Read fully first — grilling should surface new gaps, not restate the document |
| Accepting "we'll handle that later" without pinning it down | Push for a specific resolution or an explicit, reasoned deferral |
| Stopping after the first round of questions | Keep going until a round produces nothing new, not until it produces something comfortable |
| Grilling implementation details in a spec that hasn't settled its goals yet | Grill the goals/approach first — implementation questions are premature if the goal itself is still shaky |
| Asking an open question with no position of your own | Attach a `GUESS:` — it's not answering for them, it's giving them something to push against |
| A question the requester has to decode (stacked clauses, jargon they never used) | One plain sentence in their words; gloss any new term, keep it exact |
| Asking the requester something the repo could answer | Facts are yours to look up; only Ask decisions go to them |
| Asking about a choice that's cheap to undo and touches nothing in the Ask row | Decide it, and list it under `DECIDED FOR YOU:` |
| Deciding an interface, a deletion or a security choice because you felt sure | The Ask row decides, not confidence. Ask |
| Deciding silently | Every decided item is listed, so the user can overturn it |
| Answering your own Ask question instead of asking the requester | Stop after each one and wait for the real answer — self-answering isn't grilling, it's narrating |
| Treating a "don't stop for questions" bias as overriding an Ask question | It doesn't — a skill signaling it needs to ask is exactly the case such a bias is meant to defer to |

## Next

Resolved answers go back into the spec/plan being pressure-tested.
