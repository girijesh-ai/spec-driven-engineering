# Java appendix to engineering-standards

Status: draft — one dry run (2026-11-26), not yet reviewed.

Concrete conventions for Java 21 codebases. The principles in `SKILL.md`
apply regardless of language; this file is how they translate to Java.
"(seen in dry run)" marks a rule a real failure in
`research/2026-11-26-java-spine-dry-run.md` backs; the rest cite a source.

## Environment and build

- Commit the Maven Wrapper (`mvnw`, `mvnw.cmd`,
  `.mvn/wrapper/maven-wrapper.properties`, added with `mvn wrapper:wrapper`)
  or the Gradle Wrapper, and run builds through it. It pins the build
  tool's version for everyone. [Maven Wrapper](https://maven.apache.org/tools/wrapper/)
- Set `<maven.compiler.release>21</maven.compiler.release>`, not
  `source`/`target`: `release` also checks you only call that JDK's API.
- Pin every plugin version, including the defaults Maven binds for you.
  Enforce it with `maven-enforcer-plugin`'s `requirePluginVersions`, plus
  `dependencyConvergence` so one library has one version across the tree.
  The first build failed on an unpinned `maven-site-plugin` that nobody had
  declared (seen in dry run).
  [requirePluginVersions](https://maven.apache.org/enforcer/enforcer-rules/requirePluginVersions.html),
  [dependencyConvergence](https://maven.apache.org/enforcer/enforcer-rules/dependencyConvergence.html)
- Compile with `-Xlint:all -Werror`. Lint and test settings in `pom.xml`
  (`-Werror`, `testFailureIgnore`, `skipTests`, coverage thresholds) are
  part of the test floor: loosening one is a review finding.
- Don't put `-q` on a verification command whose expected output is
  `Tests run: …`: quiet mode prints nothing on success (seen in dry run).
  Use `mvn -B test -Dtest=Class#method*`.

## Data

```java
public record Bookmark(String id, String url, String title, List<String> tags) {
  public Bookmark {
    tags = List.copyOf(tags); // unmodifiable, rejects null elements
  }
}
```

Use a `record` for data crossing a function boundary, never a raw `Map`.
Make collections in it unmodifiable (`List.copyOf`, `Map.copyOf`) in the
compact constructor. `Optional` is a return type for "no result" only, not
a field or parameter, and a variable of type `Optional` is never `null`.
[Optional](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Optional.html)

`String.length()` counts UTF-16 code units, so one emoji counts as 2. A
limit stated in "characters" needs `codePointCount`, or the spec should
say code units. [String](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/String.html)

Sort and compare time as `Instant`, never as its string form.
`Instant.toString()` prints 0, 3, 6 or 9 fraction digits "as necessary",
so `…:00Z` sorts after `…:00.500Z` as text (seen in dry run).
[ISO_INSTANT](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/time/format/DateTimeFormatter.html)

## Error handling

```java
try {
  save();
} catch (IOException e) {
  throw new UncheckedIOException("cannot save bookmarks file " + file, e);
}
```

Catch the narrowest type. Wrap with context and keep the cause; never
`catch (Exception e) {}`: "It is very rarely correct to do nothing in
response to a caught exception." [Google Java Style §6.2](https://google.github.io/styleguide/javaguide.html#s6.2-caught-exceptions)
If a step that changes memory then disk fails, roll memory back before
rethrowing, so the two still agree.

## Logging

```java
private static final System.Logger LOG = System.getLogger(HttpApi.class.getName());
LOG.log(Level.INFO, "requestId={0} path={1} status={2}", id, rawPath, status);
```

- Name the logger after the class. Use the parameter or `Supplier` forms
  so a disabled level builds no string.
  [System.Logger](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/System.Logger.html)
- Never log a decoded value from a request. `URI.getPath()` turns `%0A`
  into a newline, which forges a log line; log `getRawPath()` or strip
  CR/LF (caught in dry run).
  [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- Don't rely on `java.util.logging` inside a shutdown hook. Hooks run "in
  some unspecified order", and the logging hook can close handlers first:
  our last line was lost in 2 of 2 runs (seen in dry run). Write the final
  line to `System.err`, or use a logging backend that flushes on its own
  terms. [Runtime.addShutdownHook](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Runtime.html#addShutdownHook(java.lang.Thread))

## Filesystem

Use `java.nio.file.Path` and `Files`, not `java.io.File`. To replace a file
safely, write a temp file in the same folder, `force(true)` its channel,
then `Files.move(tmp, file, ATOMIC_MOVE)`. Without the `force`, a power
cut can leave the renamed file empty (caught in dry run). With
`ATOMIC_MOVE`, "all other options are ignored", and replacing an existing
target is implementation-specific: it works on Linux and macOS. Test it
on any other target OS.
[Files.move](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/nio/file/Files.html#move(java.nio.file.Path,java.nio.file.Path,java.nio.file.CopyOption...))

## Imports and packages

No wildcard imports, static or otherwise. One top-level class per file.
Constants are `UPPER_SNAKE_CASE`. `@Override` wherever it's legal.
[Google Java Style §3.3, §3.4.1, §5.2.4, §6.1](https://google.github.io/styleguide/javaguide.html)

## Deprecation over deletion

```java
/** @deprecated use {@link #find(Predicate)}; removed in 2.0. */
@Deprecated(since = "1.4", forRemoval = true)
public Bookmark byId(String id) {
  return find(b -> b.id().equals(id)).orElseThrow();
}
```

Explain the replacement in the `@deprecated` Javadoc tag. `forRemoval =
true` makes callers' builds warn. Keep the wrapper for one full release.
[Deprecated](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Deprecated.html)

## Concurrency

- For blocking request work, use `Executors.newVirtualThreadPerTaskExecutor()`.
  Don't pool virtual threads: each one is a task, not a shared resource.
- On JDK 21, a `synchronized` block pins the virtual thread to its carrier.
  Guard long or frequent I/O with a `ReentrantLock` instead.
  [Virtual threads guide](https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html)
- A check-then-act (duplicate check, then insert) runs under one lock, and
  a test races at least 20 callers on it. In the dry run, that test caught
  the lock's removal in 3 of 5 runs, so a single green run is not proof.

## Testing

JUnit 5 (`junit-jupiter` through `junit-bom`): `@TempDir` for files,
`assertThrows` returning the exception, and `@Disabled("reason")`, never a
bare `@Disabled`. Test classes are `<Name>Test`. Start a real server on
port 0 and call it with `java.net.http.HttpClient` instead of mocking the
HTTP layer. When something happens after the response is sent (an access
log line), the test waits with a deadline. A plain assert races (seen in
dry run). [JUnit user guide](https://docs.junit.org/current/user-guide/)

## Process signals

On SIGTERM the JVM runs its shutdown hooks and exits with status 143 (128 +
15), not 0. Write success criteria and container health checks to expect
143 (seen in dry run). In the hook, stop accepting work
(`HttpServer.stop(grace)`), then close the executor so running handlers
finish.

## Performance

Measure before optimizing: a profile (for example JDK Flight Recorder),
not a guess, justifies a cache or a parallel stream.
