---
name: implement
description: Use when writing or changing code — a plan step, feature, or bugfix; starting an approved plan ("go") in code-auto or code-journey; resuming one ("carry on", "next"); or a small one-off change with no spec or plan, such as adding a function — turns it into committed, verified code.
---

# implement
Status: stable

## Overview

Executes a plan (from `plan-from-spec`) step by step: test-first at every
seam, the step's verification checked before moving on, `review-code` run
before each commit. This skill doesn't own TDD or review logic itself — it
calls `test-driven-development` and `review-code` as sub-steps, so each stays
independently usable and independently improvable.

## When to use

- A plan exists and it's time to write code
- A single well-understood bugfix or small change, where the "plan" is one
  step held in your head rather than a written document

Not for: a bug whose cause isn't known yet (`debug-systematically` first), or restructuring working code with no behaviour change (`simplify-code`).

## No-spec / no-plan fallback

If no plan or spec is found, do not silently proceed as if one exists.
State plainly: **"No spec/plan found — proceeding ad-hoc."** Then implement
the change directly, still test-first, still reviewed before commit. The
fallback affects traceability, not code quality — ad-hoc mode still gets the
same TDD and review discipline, it just has no Success Criteria to check
against beyond what's obviously implied by the request.

## Process

0. **Start from a clean baseline.** Run `git status --porcelain`. If it
   shows changes other than the spec and plan, stop and ask whether to
   commit, stash or keep them: a step's commit must not absorb someone
   else's work. If you're on the default branch (`main`, `master`, or
   what `origin/HEAD` points to), create `feat/<short-name>` from it and
   say so in one line: commits on the default branch leave `finish-branch`
   nothing to merge. On any other branch, stay. Then discover the
   project's test, build, and typecheck commands (read the repo — never
   assume `npm test`), run the suite once,
   and note the result. If it's already red, say so and ask before
   building on it — otherwise a failure later can't be blamed on the step
   that caused it.
1. **Take one step at a time.** Never start a step whose dependencies (per
   the plan) aren't done, and never run two steps' subagents at once: one
   step is coded, checked, reviewed and committed before the next starts.
   Call the Skill tool with `engineering-standards`
   once per session and write against it as you go —
   naming, error handling, security, layer boundaries, and necessity
   (does this code need to exist, is this the simplest correct solution)
   — rather than treating any of that as something only `review-code`
   checks after the fact. Catching your own over-engineering while writing
   is cheaper than catching it in review.
2. **Test-first.** Call the Skill tool with `test-driven-development` for
   the step: write the failing test that encodes the step's verification,
   watch it fail for the right reason, write the minimal code to pass,
   refactor. Run typecheck and the single test file often; the full suite
   at each plan checkpoint and before the final review. If you've written
   about 100 lines without running a test, stop and run one.
   For a plan step, a subagent does this part: see **Modes** below.
3. **Stay inside the step.** Anything you notice outside the step's scope —
   a bug, a smell, a missing test — goes in a list, not in this diff:

   ```
   NOTICED BUT NOT TOUCHING:
   - <file:line> — <what and why it matters>
   → Want me to add these as plan steps or follow-ups?
   ```
4. **Check the step's verification** (from the plan, traced to the spec's
   Success Criteria & Evals) by running its command yourself before
   considering the step done. "The code compiles" is not verification;
   "the linked criterion's command ran and passed" is.
5. **Stop the line on an unexpected failure.** A verification that fails
   for a reason you don't understand, or a build that breaks, is not
   something to push past to the next step. Preserve the output, call the
   Skill tool with `debug-systematically`, and resume only once it's green.
6. **Call the Skill tool with `review-code` (spine mode) before each commit** — not
   just at the end of the whole plan. Catching a standards or
   spec-compliance problem one step late is cheaper than catching it after
   five steps built on top of it.
7. **Mark the step done** in the plan file (`Status: done`). The plan
   file, not your memory, is the record a resumed session starts from.
8. **Commit** only after review passes (or documented findings are
   addressed). Stage only this step's files plus the plan's status line
   (and its unit file in code-journey), so the tree is clean before the
   next step; `git blame` on the status line gives the step's commit.
   Keep each commit revertable on its own: the code compiles at every
   commit, and never delete an old implementation and add its
   replacement in the same commit.

## Modes

For a plan step only. An ad-hoc change with no plan is coded in the
main session, as above. If the user asks for a mode and there is no plan
file, say the modes run plan steps and need one, offer `plan-from-spec`,
and wait. If the user declines, give the no-plan line above and proceed
ad-hoc.

**Ask the mode.** After the user's yes on the plan, ask once, before
Process step 0: "code-auto (default: I code each step; you look at the
checkpoints) or code-journey (before each step I write a plain unit file
for you to read; after it, a plain note on what changed)?" code-journey
is draft: say so when you ask. If the user already named a mode, use it;
a mode named with the plan's yes is not a go on unit 1. Switching modes
partway needs the user's ask. In code-auto, stop at each plan checkpoint
for the user's look.

**Delegate the coding.** For each step, call the Agent tool with `model`
set to the step's `Model:` line (`sonnet` or `opus`). Choosing a mode is
the user's request for these Agent calls. A step with no
`Model:` line (a plan from before 2.1.0) gets `sonnet`; tell the user
once. The brief holds the step text, the spec lines it cites, the files
to touch, the pattern to follow and known gotchas, and ends: "Call the
Skill tool with `test-driven-development` and `engineering-standards`
and follow them: failing test first, then the code. Don't commit, run
`review-code` or the floor guard, or start subagents. Report the files
changed, the test output, and anything you noticed but didn't touch."
The rest stays in the main session: re-run the step's verification
yourself (the subagent's "tests pass" is a claim), `review-code` (which
runs the floor guard), the status line and the commit. agent-skills
leaves model choice to the harness; this plugin picks per step so routine
steps run on a cheaper model. On OpenCode, which can't pick a model per
call, say so once and code each step in the main session.

**code-journey: before each step.** Call the Skill tool with
`plain-technical-writing` before the first unit. Write
`docs/plans/<plan file name without .md>/units/NN-<slug>.md`:

- `## The picture`: 3-5 plain lines, as `simple` would write them, on what
  this step does and why it matters.
- `## What changes`, `## Why`, `## Files`, and `## How we'll know` (the
  step's verification command and its expected result).

Then end the turn: "Unit NN is ready: `<path>`. Read it, then say go, ask
a question, or change it." Edit no source file before the user says go.
The pause message goes in chat, never in the unit file.

**code-journey: after each step.** Once the check and `review-code`
pass, add `## What changed` to the unit file: what the code does now, in
plain words; the 2-5 diff lines that matter, quoted; and the verification
result. Then end the turn: "Unit NN is done: read What changed in
`<path>`. Say next to commit it and write unit NN+1." Commit nothing
before next. On next, mark the step `Status: done`, commit the code, the
unit file and the status line in one commit, then write unit NN+1 only
and end the turn with the before-step message.

**code-journey: one unit per turn.** Only go moves a unit to code, and
only next commits it. Answer a question or a change request, then repeat
the same pause. Every step to the plan's last gets its own unit file, go
and next: writing two unit files in one turn, or coding a step before its
go, is switching modes, which needs the user's ask.

**When a step's check fails.** A failed check is your re-run of the
verification failing, or `review-code` returning NEEDS FIXES. Send the
failure output back to a new subagent. A step gets 2 attempts on its
`Model:`; a `sonnet` step then gets 2 more on `opus`. After the last
failed attempt, stop: show the failures and ask the user. Stop sooner only
with proof that the check can't pass: command output showing it
contradicts the spec, its fixture or itself, quoted in the stop message.
A hunch that the check is wrong is a reason to retry. That's at most
4 Agent calls for a `sonnet` step and 2 for an `opus` one, counted per
step. The step stays open while it retries, so this is still stopping the
line (Process step 5): nothing moves on. When you stop, offer `debug-systematically`.

## Reuse before writing

Before writing new code for a step, check what the plan already flagged as
reusable, and grep the codebase for existing implementations of the same
concern. Building a second version of something that exists is a bug, not a
feature.

## Common rationalizations

| Rationalization | Reality |
|---|---|
| "I'll write all the steps, then test at the end" | Test-first per step is what makes each step's verification mean anything |
| "There's no plan, so TDD and review are optional" | Ad-hoc affects traceability only; test-first and review-before-commit still apply |
| "One review at the end is enough" | One step's problem is cheap; five steps stacked on it are not |
| "While I'm here I'll fix this too" | It goes in NOTICED BUT NOT TOUCHING. An unplanned change has no criterion to check it against |
| "The failure is probably flaky, I'll move on" | Stop the line. A failure you don't understand is a bug until proven otherwise |
| "The subagent / tool said tests pass" | Run the verification command yourself. A claim is not evidence |
| "This already exists but mine is cleaner" | Reuse first; a second version of the same concern is a bug |
| "Unit 1 went well, so I'll write the remaining units and code them in one go" | Each step gets its own unit file, its own go and its own next. Only the user switches modes |
| "The check itself looks wrong, so retrying is pointless" | Retry unless command output proves the check can't pass; then stop and quote that output. A hunch is not proof |
| "The suite exited 0, so it's green" | Read the test runner's own exit code (no pipe into `tail`, or `set -o pipefail`) and compare the failures with step 0's baseline |

## Red flags

- More than ~100 lines written since the last test run
- A diff touching files the plan step doesn't name
- A commit that deletes old code and adds its replacement together
- Starting a step while the suite is red
- No "no spec/plan found — proceeding ad-hoc" line when there's no plan
- One commit holding two plan steps, or two steps' subagents running at once
- A step reported READY with no `review-code` call for it
- Two unit files written in one turn, or "say go" text left inside a unit file

## Verification

Per step, before marking it done:

- [ ] The step's verification command ran in this session and passed (paste the result)
- [ ] `review-code` returned READY for this step's diff
- [ ] Only this step's files, the plan's status line and (code-journey) its unit file are staged
- [ ] Out-of-scope finds are listed under NOTICED BUT NOT TOUCHING, not fixed
- [ ] The plan file shows `Status: done`, in the same commit, and `git status` is clean after it

## Next

After all steps pass review, call the Skill tool with this plugin's
`finish-branch`, not another plugin's branch-finishing skill.
