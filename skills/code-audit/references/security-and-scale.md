# Security and scale checklist

Patterns Lens 1 looks for, beyond the Security rules in
`engineering-standards` (the rules the code was written against: authorize
each access, trust by author, guard fetches and deletes, hash passwords,
generic error bodies). The Security rows below say how to spot a violation by
reading or grepping. Adapted from the security and performance checklists in
addyosmani/agent-skills (MIT). Each row still needs a concrete case before it
becomes a finding: this request, this input or this load leads to this wrong
result.

## Security

| Pattern | Why it hurts | How to spot it |
|---|---|---|
| **No owner check** on a handler that takes an id | Any user reads or edits another user's data by changing the id | For each handler that takes an id, find the line comparing the record's owner to the caller; none, and it's a finding |
| **Route with no auth, or admin route with no role check** | The endpoint is public | List the routes; check each has the auth middleware or decorator the others use, and admin routes check the role |
| **Fails open**: an auth, permission or validation check that returns allowed when it errors (`except: return True`, a default of `allow`) | An outage or a bad input turns the check off | Read each guard's error path; the safe answer on error is deny |
| **Internals in error responses** | Gives an attacker the schema, paths and library versions | `git grep -nE 'traceback|stack|err(or)?\.(message|sql)'` near response-building code |
| **Whole object serialized**: a row returned as is | A hash, token or internal flag leaves in a normal-looking response | Read each response builder; check it picks fields rather than dumping the row |
| **Weak password or token handling**: weak hash; reset or session tokens with no expiry or with reuse allowed; no limit on login attempts | Stolen hashes crack fast; a leaked token works forever | `git grep -niE 'md5|sha1|sha256'` near password code; read the reset-token and login paths for expiry, single use and a rate limit |
| **User-controlled target used server-side**: a URL fetched, a redirect, or a file path built from request data | Server-side request forgery (the server fetches an internal address), open redirect, path traversal | Trace each `requests.get`, `fetch`, `redirect`, `open`, `os.remove` or `shutil` call back to its argument; check for an allowlist or a resolved-path containment check |
| **Untrusted data loaded as code or objects**: a binary object loader (Python's object serializer, `marshal`, `shelve`), `yaml.load` without a safe loader, `eval`, or model output passed to `eval`, SQL, a shell or a file path | Runs the sender's code | `git grep -nE 'yaml\.load\(|eval\(|exec\(|marshal|shelve'` plus the imports of the object serializer; read what feeds each hit |
| **Open CORS with credentials, debug mode or default credentials in a deployed config** | Any site can call the API as the logged-in user; the debugger gives code execution | Read the CORS setup, the deploy and config files, and the compose or env defaults |

## Scale

Check against the load in the Map note. A script that runs once needs none of
these.

| Pattern | Why it hurts | How to spot it |
|---|---|---|
| **Unbounded read**: a list endpoint or query with no `LIMIT` or page size; a whole file or table read into memory | Memory and latency grow with the data until a timeout or a crash | Read each query that feeds a list or an export; ask what happens at 1M rows |
| **Filter or sort column with no index** on a table that grows | Every request scans the table | Compare each `WHERE` and `ORDER BY` column with the schema or migrations |
| **Client or pool created per request**: a database connection, HTTP client or pool built inside the handler | Exhausts the database's connection limit under load | Look for the constructor call inside the request path; it belongs at process start |
| **Heavy work inside the request handler**: a report, export, image job or several chained external calls done before replying | One slow request holds a worker; a few of them stop the service | Read each handler's call chain for work that could run in a job |
| **Network call with no timeout**, or retries with no limit and no backoff | One slow dependency hangs every caller; retries pile load onto a service already down | `git grep` the HTTP and database client calls; check each has a timeout and bounded retries |
| **Loop of single writes** where the library has a bulk call | One round trip per row | A write inside a `for`; check for `executemany`, `bulk_create` or a batch API |
| **Cache that is wrong or unbounded**: the key leaves out the tenant or viewer; no size or time limit; errors or "not found" cached as real results; nothing clears it after a write | One user is served another's data; memory grows; a failure sticks | Read each cache key for every input the response depends on; read the eviction, TTL and invalidation |
