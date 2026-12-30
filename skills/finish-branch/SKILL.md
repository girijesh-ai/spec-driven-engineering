---
name: finish-branch
description: Use when implementation is complete and review-code has returned READY — decides how the work gets integrated (merge, PR, rebase) and confirms nothing is left uncommitted or unverified before doing so.
---

# finish-branch
Status: stable

## Overview

The last link in the spine. Once `implement` is done and `review-code` has
returned READY, this skill decides how the work actually lands — and checks
the things that are easy to forget in the moment: uncommitted changes,
unresolved spec criteria, a branch that's drifted from its base.

## When to use

- All plan steps are implemented and `review-code` returned READY
- Before merging, pushing, or opening a PR

Do not use if `review-code` hasn't run, or returned NEEDS FIXES — call the
Skill tool with `implement` first.

## Process

1. **Confirm review status.** If `review-code` hasn't been run against the
   final state of the branch (not just an earlier step), run it now, in
   spine mode.
   NEVER merge, push or open a PR on a missing or stale READY: the
   unreviewed commits reach the main branch with nobody having checked them.
2. **Confirm every spec Success Criterion is either met or explicitly
   marked not applicable.** An open criterion is a reason to go back to
   `implement`, not a footnote in the PR description.
3. **Check for uncommitted or untracked changes** (`git status`). Anything
   unexpected there might be in-progress work — investigate before
   deciding what to do with it, never discard by default.
4. **Check the branch is current** against its base (main/master) or an
   explicit upstream — flag if it's drifted enough that a rebase or merge
   is needed before integration.
5. **Pick the integration path** and confirm with whoever owns the
   decision if it's ambiguous:
   - **Direct merge** — small, low-risk, no review process required beyond
     `review-code`.
   - **Pull request** — anything visible to others, anything following a
     team's standard review process.
   - **Rebase then merge/PR** — branch has drifted and history should stay
     linear.
6. **Write the commit/PR description from the spec and the diff**, not
   from memory — the spec's Context and Goals are the "why," the plan's
   steps and the diff are the "what." Word it per
   `plain-technical-writing` (call the Skill tool with it): reviewers read
   it fast. Use this shape:

   ```markdown
   ## Summary
   The smallest picture of the change: a call tree, file tree, Mermaid
   diagram, pseudocode, or a shaped diff. Prose only if none of those fit.

   ## Evidence
   Per Success Criterion: SC-n — the command run and its result
   (before → after where it changed).

   ## Merge danger
   One-way or two-way door? Blast radius if it's wrong. Rollback plan:
   the exact revert, flag, or migration-down step.

   ## Not touched (intentionally)
   Nearby things left alone on purpose, and the NOTICED BUT NOT TOUCHING
   list from `implement`. Known risks the reviewer should accept, named.
   ```

   A one-way door (data migration, public API removal, anything `git
   revert` can't undo) needs the rollback plan and an explicit yes from
   the owner before integrating.
7. **Write a plain-language summary of what shipped.** Call the Skill tool
   with `simple` to produce a companion explainer for the non-technical audience
   (PM, leadership, an engineer picking this up cold). Its primary source
   is the **code that actually landed** — the merged diff and the current
   state of the changed files. That's the one source that can't be stale or
   aspirational: a spec states intent, but the diff is what shipped, and the
   two drift. Read the diff, describe what it *does*. Use the spec/plan only
   for the **why** — motivation and success criteria the code can't state
   itself — and never let that intent override what the code actually says.
   - Summarize what the change **is and does**, grounded in the diff — not
     the path taken to it. False starts, reverts, and debugging detours are
     session noise, not part of what shipped — leave them out. (A confident
     "here's what we did" narrated from memory is exactly the fabrication
     `simple` forbids.)
   - Keep the altitude right: explain what the shipped behavior is and why
     it matters, not a function-by-function walk of the code. The audience
     reads outcomes, not diffs.
   - If the change is too small to warrant an explainer, say so and skip —
     don't manufacture one.
   - The explainer is a companion, never a replacement: it links back to
     the PR/commit (and the spec, if there is one) as the source of truth.

## Common mistakes

| Mistake | Fix |
|---|---|
| Trusting an earlier READY after more commits landed | Re-run review-code against the branch's current state before finishing |
| Treating an open Success Criterion as a PR-description footnote | Go back to implement — it's not done until every criterion is met or explicitly N/A |
| Discarding unexpected uncommitted changes to get a clean status | Investigate first — it may be someone's in-progress work |
| Force-pushing or rewriting shared history without asking | NEVER do it without the user's yes: it deletes commits other people have pulled |
| Writing the PR description from memory instead of the spec | Pull Context and Goals straight from the spec — it's already the accurate version |
| "Tests pass" as the whole Evidence section | One line per Success Criterion: the command and its result |
| Merging a one-way door with no rollback plan | Name the revert path first; if there isn't one, get an explicit yes from the owner |
| Writing the plain-language summary as a session recap ("first we tried X, then fixed Y") | Summarize what shipped, sourced from the merged diff — the path taken is session noise, and narrating it from memory is the fabrication `simple` forbids |
| Summarizing from the spec's intent instead of the code that landed | The diff is what shipped; the spec is only what was hoped for. Read the code for *what*, use the spec only for *why* |

## Next

Nothing — this closes the spine. If new work surfaces during finishing
(scope was bigger than the spec covered), that's a new pass through
`spec-from-idea`, not an addition bolted onto this one.
