# grill-me

**Status:** stable

## What it does

A pressure-test of a plan, spec, or design decision. It finds the
questions that break the happy path and sorts each one: facts it looks up,
safe choices it decides itself and lists for you, and critical decisions it
asks you, one at a time. It pushes every "we'll handle that later" to a
real resolution and keeps going until a round surfaces nothing new. The
finding and sorting run on an Opus model.

## When to reach for it

- A spec or plan is about to be approved but something feels hand-wavy.
- A quick design decision needs a real check before other work depends on
  it.
- `spec-from-idea` has written an architectural spec. It calls `grill-me`
  on the file itself, before any planning. Bounded designs skip it.

## Common questions

**How is this different from spec-from-idea's own clarifying questions?**
`spec-from-idea` asks what's needed to write the spec in the first place.
`grill-me` pressure-tests a spec/plan that already exists, looking
specifically for what would embarrass it later.

**When does grilling stop?**
When the agent can predict your answers to its next three questions — not
when the first few answers feel satisfying.

**What does it decide without asking me?**
Choices the spec, the repo or your earlier answers already point to, that
are cheap to undo, and that touch none of the critical kinds: an interface,
schema or data model (new ones too), data loss or a step that can't be
undone, security or licensing, cost or new infrastructure, the Goals, or
anything that contradicts what you said. Those it always asks, along with
how they're done, such as the safeguards on a delete. Every
decided item is listed under `DECIDED FOR YOU:` with its reason, so you
can overturn any of them in one reply. Say "ask me everything" for the
full interview.

**Why does it decide by the kind of decision, not by how sure it is?**
A model's sense of its own confidence is a poor guide: it can be sure and
wrong about exactly the interface or deletion that hurts later. The kind
of decision is something it can check.

**Each question comes with the agent's own guess. Isn't that answering
for me?**
No. The guess is a position for you to push against; you still give the
answer.

**Why Opus, and does the whole interview run on it?**
Finding and sorting the questions is the judgement the skill rests on, so
each round runs in an Opus subagent. The conversation with you stays on
your session's model. A skill's `model:` setting can't do this: it applies
only to the one turn you type `/grill-me`, not when `spec-from-idea` calls
it.

**Under an autonomous/background mode that's biased against stopping for
questions, does grill-me still ask?**
Yes, for the critical questions. If truly nobody is available to answer (a
genuinely unattended run), it says so, flags its decided items, and logs
each critical question as unresolved rather than answering it.

## It's working if

- Every "we'll handle that later" in the reviewed document either got
  resolved or became an explicit, reasoned Non-Goal/Open Question.
- The summary lists what changed, what got confirmed as already right,
  and everything it decided for you.
- Every critical question (interface, deletion, security, cost, scope)
  got a real answer or was logged as unresolved, never decided by the
  agent.
- You weren't asked about anything cheap to undo that the spec already
  answered.
