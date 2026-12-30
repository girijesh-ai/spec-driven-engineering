# review-code

**Status:** stable

## What it does

A two-axis review: does the change satisfy the spec's Success Criteria &
Evals (primary), and does it hold up against engineering standards and
architecture (secondary)? It reads full changed files, not just the diff,
and explicitly audits caller impact, resource cleanup on every early-return
path, and external-dependency failure modes — not just style.

## When to reach for it

- Before every commit within `implement`, not only at the very end.
- Before `git push` or opening a PR.
- Any time a change is about to be claimed "done."

## Common questions

**What if there's no spec to check against?**
The spec axis is reported as explicitly skipped, never silently treated as
passed. The standards axis still runs in full regardless.

**Isn't reading whole files instead of just the diff slower?**
Yes, and that's the point — most real bugs in a reviewed diff live in how
the change interacts with code around it, not in the changed lines
themselves.

**What's the actual bar for READY?**
No confirmed Critical or Required issues, and the spec axis either met or
explicitly marked not applicable. Optional, Nit, and FYI findings, and
"plausible" issues, don't block READY, but they're surfaced, not dropped.

**What is the floor guard?**
A script bundled with this skill (`scripts/floor_guard.py`, stdlib Python)
that scans the branch's changes for ways of passing checks without
improving the code: new suppressions, skipped tests, stubs (an empty
`catch`, a `TODO` comment), deleted tests, removed assertions, lowered
coverage thresholds, relaxed lint config, and loosened `CONSTRAINTS.md`
rules (removed, renumbered, a new exception, the file deleted or renamed
away). If it can't run, the review says so — it never reports a failure to run as
clean.

**Does it run a security audit?**
Only in reviewer mode: when a person asks it to review a PR, branch or
diff (rather than `implement` or `finish-branch` calling it), it also runs
`code-audit` on the same commits and appends that report. The audit never
changes READY; the reviewer decides. For a PR, it drafts one comment-only
review and posts it only after you say yes.

**Why break the code on purpose during review?**
That's the mutation spot-check: if a criterion's test stays green when
the code it checks is broken, the test doesn't guard the criterion.

## It's working if

- A verdict of READY genuinely means safe to ship — no confirmed bug shows
  up in the next round of manual testing that this review should have
  caught.
- Every public interface change gets its callers checked, every time.
- Weakened tests are caught by the floor guard or the mutation spot-check,
  not discovered after a regression ships.
- Resource-leak and failure-path findings show up before production does.
