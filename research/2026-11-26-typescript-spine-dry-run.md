# TypeScript spine dry run — bookmarks API (2026-11-26)

Goal: run the full spine (`spec-from-idea -> plan-from-spec -> implement ->
review-code -> finish-branch`) on a small, real TypeScript/Node app. Find
where the skills assume Python, and draft
`skills/engineering-standards/references/typescript.md` from what broke.

- App: `~/Documents/sde-dryruns/bookmarks-ts` (local repo, branch `main`).
- Stack: Node v24.22.1 running `.ts` directly (type stripping),
  TypeScript 7.0.2, `@types/node` 24.19.2, `node:test`. No runtime
  dependencies.
- Skills followed: the `main` copies in this worktree. The Skill tool
  loaded the installed 2.1.0 cache, which is older, so it wasn't used.

## Limitations

- **Every human checkpoint was SIMULATED.** A stand-in brief answered the
  skill questions; nobody was asked live. That covers the input ask, the
  interview answers, the six-line restate, the spec approval, the grill-me
  answers, the plan "go", the code-auto choice and the step-3 checkpoint.
  One grill-me answer (is 16 KB the right body limit?) had no answer in
  the brief, so it stays an Open Question in the spec.
- No subagents. `implement` hands each step to a subagent; this run coded
  every step in the main session, so delegation went untested.
- One app, one person, one day. Each rule marked "(seen in dry run)"
  rests on a single failure.

## Step log

### spec-from-idea → `docs/specs/2026-11-26-bookmarks-api.md`

Classified as architectural (a new service). Wrote the full template: the
scale line (about 50 users, under 10k bookmarks, one instance,
long-lived), a minimal approach (`node:http`, an in-memory Map, an atomic
JSON file write), three testing seams (HTTP, store, process), and
SC-1..SC-12, each with a command. grill-me added SC-11 (a corrupt data
file means exit 1, the path is logged and the file is left alone) and
SC-12 (a body over 16 KB gets 413). Nothing in the skill was
Python-specific.

Two spec fixes came later, both made in the spec first and then the plan,
as the skill asks:
- `--test-name-pattern="SC-1"` also ran SC-11, because the pattern is a
  regex. Every pattern now ends with a colon (`"SC-1:"`). Commit `11b766a`.
- The checks call `npm test -- ...` instead of `node --test`, so the 10 s
  timeout added later applies to them too. Commit `3d4fa3d`.

### plan-from-spec → `docs/plans/2026-11-26-bookmarks-api.md`

Five steps, each listing its SCs and its check command. Step 1 (the
store) went to opus because a wrong atomic write loses data. Language
neutral; nothing to fix.

### implement (code-auto), steps 1-5

Commits `d2c6672`, `4b91967`, `8f42385`, `93600e0` and `c954b6d`, one per
step, each with the plan status flipped to `done`.

What broke:

1. **The red run hung (step 2).** Invalid JSON threw inside an async
   route started with `void route()`, so no response was ever sent.
   `node:test` has no default timeout, so the run never finished. Fixes:
   the handler ends in `.catch` → 500, the `test` script uses
   `--test-timeout=10000`, and test teardown calls
   `server.closeAllConnections()`.
2. **A parameter property took down the whole test file (step 2).**
   `constructor(readonly status: number, ...)` in `HttpError` failed at
   load with `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`, so every test in
   `http.test.ts` failed, not just one. `tsc` reports the same thing as
   TS1294 under `erasableSyntaxOnly`. Rewritten with explicit fields.
3. **SC-8 exited 1 instead of 0 (step 5).** The client's keep-alive
   connection went idle *after* `server.close()`, so `close()` never
   dropped it and the 5 s deadline fired. I confirmed it by checking that
   the server exits 0 with no client connected. Fix: while shutting down,
   call `closeIdleConnections()` after each response finishes.
4. **The pass count overstated.** A filtered run counts each file with
   no matching tests as one pass in `ℹ pass N`. I counted `✔` lines per
   SC instead.
5. **`exactOptionalPropertyTypes`** forced `tag?: string | undefined` on
   `ListQuery`. That's correct, but it surprises people.

TDD deviations:
- The SC-4 "unknown id → 404" test passed before any code existed,
  because the catch-all route already returned 404.
- The first red runs failed on a missing module; stubs were needed to get
  a red that tests behaviour.
- One mutation (removing `handle.sync()`) stayed green: you can't test
  durability against power loss here. Left as a known gap.

Tooling, not skill: `sd` silently matched nothing on a multi-line FIND
(exit 0), so step 2 was committed with `Status: todo`; fixed with Edit and
amended. npm failed TLS ("unable to get local issuer certificate") because
`npm config cafile` points at the corporate bundle; `npm_config_cafile=`
fixed it, since `NODE_EXTRA_CA_CERTS` is already set.

### review-code

Base `b589ca5`, head `c954b6d`: 12 files, +1254 lines (including
`package-lock.json`).
- Spec axis: every SC passed. ✔ counts per SC: SC-1 1, SC-2 7, SC-3 1,
  SC-4 2, SC-5 6, SC-6 2, SC-7 1, SC-8 1, SC-11 3, SC-12 1.
- SC-9 (`npx tsc --noEmit`) exited 0. SC-10 printed `1`.
- Full suite: `ℹ pass 25`, `ℹ fail 0`.
- Mutation checks that went red: SC-6 (no write queue → ENOENT on
  rename), SC-2 (`>=` at the title limit), SC-5 (no tag filter), SC-7 (no
  header), SC-8 (no idle close).
- Verdict: **READY**.
- Optional findings: the unchecked `parsed as Bookmark[]` on load; an
  empty `?tag=` matches nothing; a 413 sent mid-upload may reset the
  client connection.

Floor-guard probe: I planted test-weakening edits to see what it catches.
- Caught: `test.only`, `test.skip`, `describe.only`, `@ts-expect-error`,
  `"strict": false`.
- **Missed:** `{ skip: true }`, `{ todo: true }`, `t.skip()`, `as any`,
  `--test-timeout=0`.

### finish-branch

Local-merge path. Nothing to merge: the spine never told me to create a
feature branch, so all the work landed on `main`. Steps 4-5 assume a
branch. Step 7 (the `simple` explainer) was not run.

## Python-flavoured or ambiguous lines in the skills

- `skills/engineering-standards/SKILL.md:26-27`: naming examples are
  snake_case (`compute_score`, the `is_` prefix); TS uses camelCase.
- `skills/engineering-standards/SKILL.md:40`: lists dataclass, struct,
  record and TypedDict, but not a TS `interface`/`type`.
- `skills/engineering-standards/SKILL.md:100`: "One logger per module,
  named after the module." Node has no standard logger; this app injected
  a `log` function.
- `skills/engineering-standards/SKILL.md:120`: `NotImplementedError` (Python only).
- `skills/engineering-standards/SKILL.md:172`: points only to `python.md`
  for the deprecation pattern.
- `skills/review-code/SKILL.md:105-106`: "try/finally, context managers,
  and equivalent cleanup constructs". Mild: it hedges, but names only
  Python's construct. The TS equivalents are `finally`, `using`/`await
  using` and stream `close` events.
- Language-neutral already: `implement/SKILL.md:40` and
  `test-driven-development/SKILL.md:21` (both name `package.json`),
  `plan-from-spec`, `codebase-architecture`.
- Language-neutral gap: no spine skill says to create a feature branch
  before `implement`, yet `finish-branch` assumes one.

## Failures that justify a rule

Each failure maps to a rule in `references/typescript.md`.

| # | Failure in this run | Rule |
|---|---|---|
| 1 | Parameter property → `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`, whole test file failed | Modules: erasable syntax only, `erasableSyntaxOnly` on |
| 2 | Async throw in a `void` handler → no response, run hung | Error handling: every promise handled, the handler ends in `.catch` |
| 3 | No default test timeout → hung run | Testing: `--test-timeout` in the `test` script |
| 4 | `SC-1` pattern also ran SC-11 | Testing: name `SC-n:` and filter with the colon |
| 5 | `ℹ pass N` counted files with no matching tests | Testing: count `✔` lines |
| 6 | Keep-alive connection held the process after `close()` | HTTP: `closeIdleConnections()` after each response while shutting down |
| 7 | Test teardown hung on open sockets | Testing: `closeAllConnections()` before `close()` |
| 8 | Floor guard missed `{skip:true}`, `{todo:true}`, `t.skip()`, `as any`, `--test-timeout=0` | Testing and Type safety: the skip forms and `as any` to look for. The guard itself needs widening: follow-up, not done here |
| 9 | Unchecked `as Bookmark[]` flagged in review | Type safety: `unknown` until narrowed |
| 10 | Failed write could have blocked the write queue | Filesystem: the queue survives a failed write |
| 11 | npm TLS with a corporate `cafile` | None: an environment problem, recorded only |

## Not done

- `engineering-standards/SKILL.md` and `review-code/SKILL.md` are
  unchanged (out of scope for this branch). The lines above are the input
  for that change.
- The floor guard is not widened.
- `typescript.md` is a draft from one run; it needs a second project and
  a human review before `Status: stable`.
