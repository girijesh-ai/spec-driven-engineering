# TypeScript / Node appendix to engineering-standards

Status: draft — one dry run (2026-11-26), not yet reviewed.

How the principles in `SKILL.md` apply to TypeScript on Node.js. "(seen in
dry run)" marks a rule that a real failure in the 2026-11-26 bookmarks-api
run produced; see `research/2026-11-26-typescript-spine-dry-run.md`.

## Environment & dependencies

- Commit `package-lock.json`. Install with `npm ci` in CI and on fresh
  clones: it fails if the lockfile and `package.json` disagree and never
  rewrites either. `npm install` is for changing dependencies.
  [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci)
- Run tools through `npx` or `package.json` scripts, never a global
  install: the lockfile pins the version for everyone.
- Set `engines.node`; it only warns unless `engine-strict` is set.
  [engines](https://docs.npmjs.com/cli/v11/configuring-npm/package-json#engines)
- Spec checks call the `package.json` scripts (`npm test -- ...`), so
  flags like the test timeout live in one place (seen in dry run).

## Type safety

- `tsconfig.json` starts from `"strict": true` plus
  `noUncheckedIndexedAccess` (not part of `strict`; an index lookup gets
  `| undefined`). `exactOptionalPropertyTypes` is worth it; expect to
  write `tag?: string | undefined` where `undefined` is passed on purpose
  (seen in dry run). [tsconfig](https://www.typescriptlang.org/tsconfig/)
- No `any`, including `as any` and `as unknown as T`. Data crossing a
  boundary (`JSON.parse`, request body, env var, file contents) is
  `unknown` until a check narrows it. An unchecked `as T` on parsed data
  is a finding, not a fix (seen in dry run: `parsed as Bookmark[]`).
  [no-explicit-any](https://typescript-eslint.io/rules/no-explicit-any/)
- `catch (error)` is `unknown` under `strict`
  (`useUnknownInCatchVariables`). Narrow with `instanceof` before use.
- `@ts-ignore`/`@ts-expect-error` need a comment naming why; turning
  off a strict flag never fixes a type error (the floor guard flags both).
- `tsc --noEmit` passing is a Success Criterion of its own. Node runs
  `.ts` without checking types, so green tests say nothing about types.
  [Node TypeScript](https://nodejs.org/api/typescript.html)

## Modules: ESM, CJS and running `.ts` directly

- New code is ESM: `"type": "module"`, `module`/`moduleResolution`
  `nodenext`. Don't mix `require` and `import` in one package.
- When Node runs `.ts` directly (type stripping, stable from v24.12),
  only erasable syntax works. Enums, parameter properties
  (`constructor(readonly x: number)`), runtime namespaces and import
  aliases throw `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` at load time and take
  the whole file down. Set `erasableSyntaxOnly` so `tsc` reports them
  (TS1294) before a test run does (seen in dry run).
  [Node TypeScript](https://nodejs.org/api/typescript.html)
- Set `verbatimModuleSyntax`; import types with `import type`. Without
  it Node treats a type import as a value import and fails at runtime.
- Relative imports carry the extension: `./store.ts`, not `./store`.

## Data

Use an `interface` or `type` with `readonly` fields for data crossing a
function boundary, not a loose object or `Record<string, unknown>`.
Use a union of string literals instead of an `enum` (enums aren't
erasable). Validate untrusted input into the type in one parse function
per boundary; past that function, the type is trusted.

## Error handling

- Every promise is awaited, returned, or ends in `.catch`. A promise
  started with `void` inside an HTTP handler that later rejects leaves
  the request with no response, and the client hangs (seen in dry run).
  The handler ends in one `.catch` that maps known errors to responses
  and logs the rest with `error.stack` as a 500.
  [no-floating-promises](https://typescript-eslint.io/rules/no-floating-promises/)
- Error subclasses set `override readonly name`; wrap with
  `new XError(msg, { cause })` so the original stays visible.
- Cleanup goes in `finally` (close a `FileHandle`, release a lock).
- After an `uncaughtException`, log, clean up and exit; never resume.
  [OWASP Node.js](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- Placeholder bodies throw `new Error("not implemented")`; there is no
  `NotImplementedError`.

## Logging

Node has no standard logger. Use the project's logger if it has one;
otherwise inject a `log` function so tests can capture it. One JSON
object per line, fields as keys (`requestId`, `status`, `durationMs`),
not values baked into a message string (seen in dry run: SC-7).

## Filesystem

- `node:fs/promises` only; no `*Sync` calls on a request path.
- Atomic write: write a temp file, `FileHandle.sync()`, close, then
  `rename` over the target. Serialize writes through one promise chain,
  and make that chain survive a failed write
  (`last.catch(() => {}).then(...)`) (seen in dry run).
- Build paths with `node:path` (`join`, `dirname`); in ESM, use
  `import.meta.dirname` instead of `__dirname`.

## HTTP servers and shutdown

- Cap request bodies and return 413 past the cap.
  [OWASP Node.js](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- On `SIGTERM`, call `server.close()` and arm an `unref()`'d deadline
  timer. `close()` only drops connections idle *at that moment*: a
  keep-alive connection that finishes its request afterwards holds the
  process open. Call `server.closeIdleConnections()` after each response
  while shutting down (seen in dry run).
  [http server.close](https://nodejs.org/api/http.html#serverclosecallback)
- Never `eval` or `child_process.exec` with input; use `execFile` with
  an argument array.

## Testing

- `node:test` and `node:assert/strict` need no dependency. `node --test`
  finds `*.test.ts` by default. [node:test](https://nodejs.org/api/test.html)
- The default timeout is `Infinity`: one hung test hangs the whole run.
  Put `--test-timeout=<ms>` in the `test` script (seen in dry run).
- `--test-name-pattern` is a regular expression, so `SC-1` also matches
  `SC-11`. Name tests `SC-n: ...` and filter with `"SC-n:"` (seen in
  dry run).
- A file with no matching test still counts as a pass in `ℹ pass N`.
  Count the `✔` lines for the tests you meant (seen in dry run).
- Tests that start a server listen on port 0 and call
  `server.closeAllConnections()` before `close()` in teardown, or the
  run hangs on keep-alive sockets (seen in dry run).
- Skipped tests have more forms than `.skip`: `{ skip: true }`,
  `{ todo: true }`, `t.skip()`, `t.todo()`, `.only`. A floor check that
  greps only `test.skip` misses the rest (seen in dry run).
- Time-based code uses `mock.timers`, not real sleeps.

## Deprecation over deletion

```ts
import { deprecate } from "node:util";

/** @deprecated Use newName instead; removed in the next major. */
export const oldName = deprecate(newName,
  "oldName is deprecated; use newName. Removed in the next major.", "PKG001");
```

The JSDoc tag marks it in the editor; `util.deprecate` warns once per
`code` at runtime. Keep it one full release cycle.
[util.deprecate](https://nodejs.org/api/util.html#utildeprecatefn-msg-code)

## Performance

- Profile before optimizing; no cache without a number.
- CPU-heavy work blocks every request on the event loop; move it to a
  worker or out of the request path. Avoid regexes on user input that
  can backtrack badly (ReDoS).
  [OWASP Node.js](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- Run independent I/O with `Promise.all`, not one `await` after another.
