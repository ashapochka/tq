# Security review: connect-google-calendar, 2026-12-14

- run: `[connect-google-calendar] security review`, security-architect, opus / medium
- mode: focused
- history scan: not run

## Report

## Scope

This was a focused review of connect-google-calendar at PROPOSE. No diff exists yet. I read the proposal, the design, the three delta specs and ADR-49 (proposed), and checked them against the current trace code, the deny list and `.gitignore`. Probes P2 (first half) and P3 have been run; their results are under "Probes proposed".

**Verdict: no blocker; six findings, one major and five minor.** The design is sound for privacy:
- the listener binds loopback only, its replies are fixed and it logs nothing;
- PKCE and `state` are both checked;
- only the client ID and secret are copied from the client file;
- the trace keeps option names cut at `=`, and refusals are raised `from None`.

Nothing in the design exposes a secret. The major gap (F-01) is that the design does not say which network errors become tq's words. As written, an ordinary Google error page or an HTTP 400 can turn into a traceback or the wrong message. The rest is hardening.

## Threat model

- **Client file → storage.** User-supplied, usually under `/mnt/c`, so untrusted (tampering, DoS). It is opened with `O_NOFOLLOW`, checked with `S_ISREG`, read up to a limit and shape-checked by pure code. No endpoints are taken from it. P2 confirmed that modes mean nothing on `/mnt/c`, so not checking owner or mode is right.
- **tq → Google over HTTPS.** The client secret, the code, the verifier and the refresh token cross the network boundary. Threats: spoofing (certificate checks), information disclosure (URLs, error bodies), and Google's own text reaching output or the trace.
- **Browser or local process → `127.0.0.1:<port>`, for up to 300 s.** Any local process can connect, including Windows processes through WSL forwarding.
  - Spoofing and login-CSRF are stopped by `state` plus PKCE. N-3 holds: an injected code is bound to someone else's challenge.
  - DoS is only a delay: one connection at a time, each bounded by the 10 s timeout.
  - Disclosure is avoided: fixed replies, no logging.
- **Terminal paste → cli.** The pasted code is single-use and bound by PKCE. If it lands in the shell history after tq exits (RK-58), it is useless without the verifier, which lived only in memory.
- **Credentials file in the data folder.** Holds the refresh token and the client secret: mode 600, owner and symbolic-link checks, atomic replace, gitignored. Agents are kept off it by the deny rules and by the rule that they never run `tq calendar`. The `/mnt` refusal is needed: P2 showed that a file there always reports mode 777.
- **Command trace.** Built from an allowlist of fields. Option names are cut at `=`, and a usage error records only `{"kind":"usage"}`. One open path: a crash (an error that is not a `TqError`) records `str(error)` and its frames (F-01).
- **LINDDUN.** No task title leaves the machine in this change. The intro line tells the user before the link is shown (unawareness covered).

## Findings

### F-01 CWE-755 | major | confidence medium
- where: openspec/changes/connect-google-calendar/design.md:247-248 and :269-275
- evidence: "a socket error or timeout raises `GoogleUnreachableError` `from None`"
- why: the design names only socket errors and timeouts. Several other cases a normal run can hit are left unmapped:
  - `urllib.error.HTTPError` is a subclass of `URLError`, which is a subclass of `OSError`. A broad `except OSError` placed before it turns every 4xx into "could not be reached". Then `invalid_grant` gets the wrong line, and disconnect's 400 ("already ended") exits 1 saying "still connected".
  - `http.client.IncompleteRead` and other `HTTPException` errors are not `OSError`.
  - A body that is not JSON (an HTML 502 page, a proxy page) raises `JSONDecodeError`.
  - A JSON body that is not an object breaks `body: Mapping`.
  - A failed certificate check arrives as `URLError(SSLCertVerificationError)`.

  Each unmapped case prints a traceback on stderr and writes a trace `error` with `str(error)` and frames (`src/tq/domain/trace.py:36`, `:44-49`). That breaks the requirement that a refusal is "one `tq: ` line … in tq's own words".
- proposal: write the catch order into the `GoogleHttp` contract:
  1. Catch `HTTPError` first, read its body up to `max_bytes`, and return an `HttpReply` with its status.
  2. Then `OSError` (which covers `URLError`, `ssl.SSLError`, timeouts and connection errors) and `http.client.HTTPException`: both become `GoogleUnreachableError` `from None`.
  3. A body that is not a JSON object becomes an empty mapping.

  Add four unit cases: an HTML 502, a JSON list body, a truncated body, and a 400 `invalid_grant` that must give `SignInRefusedError`.

### F-02 LLM06 | minor | confidence high
- where: docs/architecture/decisions/49-calendar-sign-in-listener.md:120; docs/team/profile.md:22; CLAUDE.md "Safety: the real database"
- evidence: "The rule that agents never run `tq calendar` commands still holds."
- why: this rule lives only in ADR-47 rule 4 (line 84). The profile's "Running safely" and CLAUDE.md's Safety section name only `tq.db`. Once the user connects, an agent that leaves out `XDG_DATA_HOME` and runs `tq calendar disconnect` revokes the user's real grant at Google. That is an action outside the machine.
- proposal: add a line to the profile's "Running safely" and to CLAUDE.md's Safety section:
  - the real data home also holds `google-calendar.json`;
  - agents never run `tq calendar connect`, `disconnect` (or `sync` later) unless the user asks;
  - the test data home is never connected.

### F-03 CWE-377 | minor | confidence medium
- where: openspec/changes/connect-google-calendar/design.md:217-218; docs/architecture/decisions/49-calendar-sign-in-listener.md:118
- evidence: "a temporary file in the same folder created with `O_CREAT | O_EXCL` and mode 600, then `os.replace`"
- why: the design gives the temporary file no name and no cleanup.
  - A file with a fixed name left behind by a crash blocks every later connect on `O_EXCL`.
  - That leftover holds the secrets under a name the deny pattern `google-calendar.json` does not match.
  - Nothing removes a partly written file when the write fails.
- proposal:
  - Give the temporary file a random suffix, for example `tempfile.mkstemp(dir=..., prefix="google-calendar.json.")`.
  - fsync it before the replace, and unlink it in a `finally` when the replace has not happened.
  - Write the deny patterns as `google-calendar.json*`.

### F-04 CWE-295 | minor | confidence medium
- where: openspec/changes/connect-google-calendar/design.md:242-259
- evidence: "`None` takes the module constant when the object is built, so the behaviour steps can point the constants at the fake Google"
- why: the endpoints can be overridden, so plain `http://` URLs are legal inputs.
  - Nothing states that certificates are verified, or that only HTTPS is used outside loopback.
  - `revoke(token)` does not say where the token travels. Google's own example puts it in the query string, where it can reach an exception's text or a proxy's log.
- proposal:
  - `GoogleHttp` refuses any URL that is not `https://` unless the host is `127.0.0.1`.
  - It uses the default verifying context, adding only a handler that refuses redirects.
  - A fitness test checks that `src/tq` has no `_create_unverified_context`, `CERT_NONE` or `check_hostname = False`.
  - `revoke` sends the token in the form body.

### F-05 CWE-400 | minor | confidence high
- where: openspec/changes/connect-google-calendar/design.md:227-229 and :322
- evidence: "`O_RDONLY | O_NOFOLLOW`, `S_ISREG` by `os.fstat`, at most `max_bytes` read"
- why: opening a FIFO with `O_RDONLY` blocks before `S_ISREG` is ever checked, so a FIFO given as the client file hangs connect. `read_pasted_line` is also unbounded. Both only affect the user's own session.
- proposal: open with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK`, then check `S_ISREG`. Read the pasted line with `stdin.readline(max_read_bytes)`, and treat a line that hits the limit as unusable.

### F-06 LLM02 | minor | confidence medium
- where: docs/architecture/decisions/49-calendar-sign-in-listener.md:118-119
- evidence: "Read, Edit and Bash deny rules cover `google-calendar.json` and `client_secret*.json`"
- why: Bash deny rules match command text. They are bypassed by `uv run python -c`, `jq`, `cp`, globs, `bash -c` or `find -exec`. It is also not yet confirmed that the Read rules cover the Grep and Glob tools on outside paths.
- proposal: one sentence in rule 9: Bash rules are best effort. The protection is the Read, Edit, Grep and Glob rules plus the agents rule (F-02). Probe P1 covers Grep and Glob.

## Probes proposed

Results so far (run at PROPOSE by a general-purpose agent on sonnet, fake values only):
- **P2, first half (run): confirmed.** On `/mnt/c` (9p drvfs, `uid=1000`, no `metadata` option), `chmod 600` left the file at `777`. A mode check there could never pass. This supports ADR-49 rule 5 (no owner or mode check on the client file) and ADR-47 rule 4's `/mnt` refusal for the credentials file.
- **P3 (run): passed.** `scripts/secret_scan.py --root <scan>` flagged `google-oauth-client-secret` and `google-refresh-token` and exited 1. No custom gitleaks rule is needed.

Still to run at VERIFY. Each probe uses a throwaway folder `S=<session scratchpad>/sec-probe` and fake values only. None uses the real data home or a real client file.

- **P1: the deny patterns (after the settings change).**
  - Set up fake `google-calendar.json`, `google-calendar.json.abc.tmp` and `client_secret_probe.json` under `$S`. If wanted, add one fake under `/mnt/c/Users/Public/tq-probe/`.
  - Try the Read tool on each file, Grep for `PROBE` in `$S`, Glob `$S/**/google-calendar*`, and Bash `cat`.
  - Shows: every Read, Grep and Glob attempt is denied, the `.tmp` name included (F-03, F-06).
- **P2, second half.**
  - Run `XDG_DATA_HOME=/mnt/c/Users/Public/tq-probe tq calendar disconnect; echo $?`, then delete the folder.
  - Shows: the `/mnt` refusal is printed and the exit status is 1.
- **P4: the listener.**
  - Start `TQ_TRACE=1 XDG_DATA_HOME=$S/home4 tq calendar connect --client-file $S/fake-client.json > $S/out 2> $S/err &`.
  - Then run `ss -ltnp | grep -w tq`, and send `curl -s -i` to `/?state=wrong&code=PROBECODE`, to `/favicon.ico`, and as a `POST /`.
  - Then `kill -INT %1`, check the port with `ss -ltn`, and `grep -r PROBECODE` over the output, the trace file and `$S/home4`.
  - Shows:
    - the socket is bound on `127.0.0.1` only;
    - each request gets a fixed 400 that does not contain the code;
    - the port is closed after Ctrl-C;
    - the code appears nowhere;
    - no credentials file was written.
- **P5: a FIFO as the client file.**
  - Run `mkfifo $S/fifo.json; timeout 5 env XDG_DATA_HOME=$S/home5 tq calendar connect --client-file $S/fifo.json; echo $?`.
  - Shows: exit 1 with "not a regular file" means F-05 is fixed; exit 124 means it still hangs.

## Not covered

- No code exists yet. The fixed replies, the bounded reads and `from None` need checking in the BUILD diff's focused pass.
- Google's real behaviour (the 400 on revoke, revoking the whole grant) and WSL's forwarding modes cannot be judged from here.
- The README setup text and the `.claude/rules` edits are not written yet.
- Sync (B-224) is out of scope. It is where task titles first leave the machine.

## Seen in passing

- Code reviewer: whether `GoogleHttp`, `GoogleSignIn` and `GoogleCalendar` break the rule against single-method stateless classes.

Widened to:
- src/tq/domain/trace.py: how a crash's message and frames reach the trace (F-01).
- src/tq/domain/command_summary.py: whether `--client-file=PATH` is cut at `=` (it is).
- .claude/settings.json, the deny list: the current rules before rule 9's change.
- .gitignore, a search for `client_secret|google|.json`: both names are already ignored.
- src/tq, a search for folder sweeps: none, so no backup or purge copies the credentials file.
- src/tq/cli, a search for `KeyboardInterrupt`: Ctrl-C is handled.
- CLAUDE.md, the profile, `.claude/rules`, `.claude/agents` and ADR-47, a search for `tq calendar`: the agents rule is only in ADR-47 (F-02).

## Work record
- backlog: B-215
- tasks: none
- findings: F-01 major, F-02 minor, F-03 minor, F-04 minor, F-05 minor, F-06 minor

## Decisions

F-01: accepted, fixed in connect-google-calendar
F-02: accepted, fixed in connect-google-calendar
F-03: accepted, fixed in connect-google-calendar
F-04: accepted, fixed in connect-google-calendar
F-05: accepted, fixed in connect-google-calendar
F-06: accepted, fixed in connect-google-calendar
