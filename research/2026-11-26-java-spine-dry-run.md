# Java spine dry run — Bookmarks API

**Date:** 2026-11-26 · **Skills:** `main` at 795526d, read from the
worktree · **Toolchain:** Azul Zulu 21.0.13.1, Maven 3.10.2, macOS arm64 ·
**App:** a scratch repo outside this one (4 endpoints, JSON file store,
JUnit 5, Jackson; ~980 lines added).

## Limitations

- **Checkpoints were simulated.** A stand-in brief answered the interview,
  approved the restate, approach, spec, plan and mode, and answered
  grill-me. Every one of those is marked SIMULATED below.
  `spec-from-idea/SKILL.md:93` and `grill-me/SKILL.md:31` both say not to
  self-answer when nobody is there. So this run tests the skills'
  mechanics, not their interview quality.
- **The Skill tool served an old copy.** It loaded the installed plugin
  cache (2.1.0), which differs from `main` in 20 skill files. I followed
  `main` by reading `skills/*/SKILL.md` from the worktree instead.
- **code-auto ran inline.** I couldn't spawn subagents, so each step was
  coded in the same context; the per-step model choice was not exercised.

## Per step

**spec-from-idea.**
- Classified as architectural (a new project).
- Skipped the inputs ask: the brief said none exist, which line 61 allows.
- Questions asked, all SIMULATED yes: JDK `HttpServer` over a framework?
  Jackson for JSON over hand-written parsing? Low-stakes items went under
  ASSUMPTIONS (UUID ids, `pageSize` 20/100, lower-case tags).
- grill-me asked: "Two identical POSTs at once, one 201 and one 409?" The
  SIMULATED answer was a `synchronized` check-then-add, which added SC-8.
- Java fit: step 6's ladder ("no new code, then a platform feature or an
  installed dependency") worked well. The JDK covers HTTP, but the JDK has
  no JSON parser, so the minimal option needs one dependency. The ladder
  handled that without strain.
- Misfit: I wrote SC checks as `mvn -B -q test …` → `Tests run: N`. With
  `-q`, Maven prints nothing on success, so the check could never show the
  expected output. Fixed before planning. Nothing in the skill warns about
  this; it is Java/Maven-specific.

**plan-from-spec.** 5 steps, risk-first (crash-safe store first). Sizes
M/M/S/S/M; opus on steps 1 and 5. Fits Java with no changes.

**implement** (code-auto chosen, SIMULATED).
- `implement/SKILL.md:40` ("read the repo — never assume `npm test`") had
  nothing to read in a new repo. The spec named `mvn -B verify`, which was
  enough.
- Test-first worked as the skill says: every step went red, then green.
  Real output: `Tests run: 17, Failures: 0, Errors: 0, Skipped: 0` /
  `BUILD SUCCESS`.
- Failures and catches along the way, all Java-specific:
  1. **Unpinned plugin.** The enforcer rejected an unpinned default
     `maven-site-plugin` ("depend on Maven 3.10.2 defaults").
  2. **String-sorted timestamps.** Sorting `Instant.toString()` strings
     put `10:00:00Z` after `10:00:00.500Z`. A test went red; fixed by
     sorting on `Instant.parse`.
  3. **Exit code 143.** SC-6 said exit `0` on SIGTERM; the JVM exits
     `143`. The spec was wrong, not the code. Following "change the spec
     first", I fixed the spec (SIMULATED yes), then the plan.
  4. **Lost shutdown logs.** Log lines from the shutdown hook were lost:
     run 1 lost both lines, run 2 lost the last one. `java.util.logging`'s
     own hook closes its handlers in an unspecified order relative to
     ours. The fix writes those lines to stderr.
  5. **Racy log test.** The access-log test passed by luck: the log line
     is written after the response is sent. Fixed with a polling deadline.
  6. **Log injection, caught while writing.** `getPath()` decodes `%0A`
     into a newline; switched to `getRawPath()`.
  7. **Missing fsync, caught while writing.** The atomic rename lacked
     `force(true)` before it.
- Spec changed mid-build twice (new `METHOD_NOT_ALLOWED` code; SC-6), both
  spec-first, as `spec-from-idea` says.
- Tooling, not Java: `sd -F` with a multi-line pattern matched nothing and
  exited 0, three times. `git diff --stat` and `rg` caught each one.

**review-code.**
- Scope: HEAD 3cbfb35, base e009269, tree clean, 12 files, +983/-2. That
  is over the ~300-line guide. It was reviewed as a whole branch, which
  the step size allowed.
- Axis 1: I ran every SC command. SC-1 11/11, SC-2 4/4, SC-3 3/3, SC-4
  5/5, SC-5 1/1, SC-8 1/1, SC-7 `BUILD SUCCESS`, SC-6 `143` +
  `bookmarks: stopped` in 3 of 3 runs. All met.
- Floor guard: `floor-guard: clean …` exit 0.
  - Planted Java violations were caught: `@Disabled`,
    `@SuppressWarnings`, and an empty `catch` all came back exit 1.
  - **Gap:** against HEAD, removing `-Werror` from `pom.xml` and adding
    `<testFailureIgnore>true</testFailureIgnore>` both came back **clean**.
    `floor_guard.py` has no pattern for `pom.xml` or `build.gradle`.
- Mutation check: with the lock removed from `addUnless`, the race test
  failed in 3 of 5 runs.
- Confirmed issues: none Critical or Required.
- Plausible issues and Optional items:
  - `String.length()` counts UTF-16 units, so 101 emoji fail the 200-char
    title rule. The spec says "characters"; this is the user's call.
  - No test covers "in-flight requests finish" under SC-6.
  - A non-numeric `PORT` crashes with a stack trace.
  - A non-array `tags` is silently ignored.
  - `synchronized` held across file I/O pins virtual threads on JDK 21.
    That's fine at ~50 users.
- Scope creep: a 64 KB request-body cap that no criterion asked for. It's
  small, but it's still unrequested.
- Verdict: **READY**.

**finish-branch.**
- No spine step told me to branch, so all 10 commits landed on `main`.
  `finish-branch` assumes a branch. I moved the work to
  `feat/bookmarks-api` and merged it `--no-ff`.
- Re-verified after the merge: `Tests run: 17, Failures: 0` /
  `BUILD SUCCESS`.

## What worked without change

- Spec → plan → SC traceability.
- Risk-first ordering: the crash-safety step went first and found the
  fsync gap early.
- Spec-first changes.
- The floor guard's Java patterns in source files.
- The engineering-standards rules on errors, layering and necessity
  translated directly.

## Failures that justify a rule

| What went wrong | Backs |
|---|---|
| Unpinned default plugin failed the enforcer | java.md: pin every plugin, enforce with `requirePluginVersions` |
| `-q` hid `Tests run:` in SC commands | java.md: no `-q` on verification commands |
| `Instant` string sort misordered | java.md Data: compare `Instant`, not its string |
| SIGTERM exit is 143, not 0 | java.md Process signals |
| JUL dropped shutdown-hook lines | java.md Logging: no JUL in shutdown hooks |
| Access-log test raced the response | java.md Testing: wait with a deadline |
| `getPath()` decoded CR/LF into the log | java.md Logging: log the raw path |
| Rename without `force(true)` | java.md Filesystem |
| floor_guard clean after `-Werror` removed / `testFailureIgnore` added | **skill change, not java.md:** add `pom.xml` / `build.gradle*` patterns to `review-code/scripts/floor_guard.py` |
| Work landed on `main`, finish-branch expects a branch | **skill change:** `implement` step 0 should create or confirm a branch |
| Skill tool loaded the 2.1.0 cache, not `main` | **eval setup:** dry runs and evals must load the branch under test |
