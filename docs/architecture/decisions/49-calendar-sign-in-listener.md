# ADR-49 Calendar sign-in: a one-request loopback listener on a plain socket, raced against the pasted address by one `select` in storage; ADR-47 rules 2, 3, 4 and 9 amended
- status: accepted
- date: 2026-12-14
- origin: connect-google-calendar

## Context

- **The question.** How does `tq calendar connect` receive the OAuth redirect, now that the user chose a loopback listener with the pasted address as a fallback? Where does that wait sit in ADR-04's layers? How are ADR-47's rules 3 and 4 amended?
- **What forces it now.** connect-google-calendar (B-215) builds connect and disconnect. In its PROPOSE interview (2026-12-14) the user chose these, each marked `[user: …]` where the decision applies it:
  - **client:** `--client-file` read once;
  - **reconnect:** connect is also reconnect;
  - **redirect:** listener plus paste, whichever comes first;
  - **wait:** `calendar_sign_in_seconds` = 300, then one line and exit 1, nothing saved;
  - **disconnect:** keeps the client;
  - **deny:** absolute-path deny rules.

  The Lead chose, without asking, that a reconnect leaves the old refresh token at Google.
- **ADR-47 as accepted.**
  - Rule 3: "Nothing listens there. The user pastes the address … read with `input()`".
  - Out of reach lists "a loopback listener".
  - Its Options row "Listener with paste as fallback" scored 86 against the paste's 94 ("Two code paths").
  - T-2 leans toward readability: "the listener is deferred".
  - N-1: "every connection is outbound".
  - The Deferred row B-223 has the trigger "the user asks".
  - drivers.md, Out of scope: "Nothing listens for a connection".
- **Rules in force.**
  - ADR-47 rule 2: only `storage/google_http.py` imports `urllib.request` or `http.client`.
  - `.claude/rules/architecture.md`: "`cli`: the only module that reads arguments or stdin"; "`service`: … never imports `cli`, `argparse`, `sys`"; storage is "the only one that reads the surroundings".
  - `.claude/rules/storage.md`: "A new kind of external read is a decision".
  - ADR-47 S-1: nothing on the start-up path loads `urllib.request` or `ssl`.
  - ADR-22 rule 5: tuning limits live in `config.toml`.
- **The record format.** `tests/records/unit/test_arch_docs.py` knows only the fields `supersedes` and `superseded-by`, and requires a record named by `superseded-by` to have status `superseded`. There is a precedent for amending one rule of a live record from a newer one: ADR-16, "Rule 2 amended by ADR-25", with ADR-25 rule 3 stating the new wording.
- **Standard-library facts** (CPython 3.13 source, not measured here):
  - `http.server` imports `http.client`, `socketserver`, `email.utils`, `html` and `mimetypes`.
  - `BaseHTTPRequestHandler.log_message` writes each request line to stderr. For this redirect, that line holds the code.
  - `select.select` accepts a regular file, a pipe and a terminal.
  - Linux `epoll` (the `selectors.DefaultSelector` there) refuses a regular file with `EPERM`.
  - A terminal in canonical mode makes standard input readable only after Enter.
- **Hypotheses, not measured.**
  - WSL2's forwarding of Windows `127.0.0.1` to a WSL listener can fail in some networking modes (ADR-47's [W1]). That is why the paste stays.
  - The listener costs about 50 to 80 lines in storage and about 30 in service. B-223's estimate of 60 to 100 lines assumed `http.server`.
  - Today nothing on the `list` or `watch --once` path loads `socket` or `select`. The fitness test of Must change confirms or refutes this.
- **Drivers**, most important first:
  - private by default (QS-19, RK-54);
  - readable for the reviewer (QS-03);
  - predictable behaviour (QS-04);
  - testable without the machine (QS-05);
  - fast start (QS-06, RK-01);
  - shows tasks in the user's calendar (B-215).

  Constraints: standard library only (ADR-01), Python 3.13, WSL, one user, 200-line modules.

  Left out: data safety (QS-01, QS-02). Connect never opens `tq.db`.

## Decision

1. **How ADR-47 changes.**
   - This record amends ADR-47 rules 2, 3, 4 and 9, its Out of reach list, T-2, N-1 and its Deferred row for B-223.
   - ADR-47 stays accepted, and it gets a dated consequence line naming this record.
   - ADR-47's Options rows stay as scored history.
   - Everything in ADR-47 that this record does not name still holds.
2. **The listener (replaces ADR-47 rule 3's "Nothing listens there").**
   - `storage/calendar_redirect.py` holds `RedirectListener` and its error class. It is the only module of `src/tq` that imports `socket`, `select` or `selectors`.
   - No module of `src/tq` imports `http.server` or `socketserver`. Tests may use them for their fakes.
   - It binds `127.0.0.1` at port 0, never `""` or `0.0.0.0`. The OS-given port makes the redirect URI `http://127.0.0.1:<port>`. It listens with a backlog of 1.
   - It is opened before the link is printed and closed on every path before the code is exchanged, including the time limit, a refusal and Ctrl-C.
   - It accepts one connection at a time and reads the request head up to `\r\n\r\n`. The read is bounded by `calendar_max_read_bytes`, and each connection by `calendar_timeout_seconds`.
   - It hands the request target to the pure reader in `domain/calendar_auth.py`, the same reader that reads a pasted address.
   - **It accepts only** a `GET` whose path is `/` and whose query carries the expected `state`:
     - with a `code`, it answers `200`;
     - with Google's `error`, it answers with a fixed refusal page, and the wait ends as a refusal.
   - **It ignores everything else:** another method, another path such as `/favicon.ico`, a wrong or missing `state`, an oversized or malformed head, a connection idle past its timeout. Each gets one fixed `400` reply and a close, and the wait goes on.
   - Every reply is fixed text: `Content-Type: text/plain; charset=utf-8`, `Cache-Control: no-store`, `Connection: close`. A reply never repeats any part of the request.
   - Nothing about a request is printed, logged or traced. Its errors are raised `from None` with no URL or target in the message (ADR-47 rule 4).
3. **The wait (where both inputs meet).**
   - a. `RedirectListener.wait(terminal_fd, seconds)` makes one `select.select` call on the listening socket and, when it is not `None`, the terminal's descriptor, which it never reads. It returns a domain value: the code, Google's refusal, "the terminal has a line", or "time is up". When both are ready at once, the redirect is taken first.
   - b. The loop lives in the service (`service/calendar_sign_in.py`, beside `calendar_connect.py`):
     - it takes the listener, a monotonic clock and the `calendar_sign_in_seconds` value through its constructor (ADR-22 rules 2 and 6; ADR-47 rule 9);
     - it takes a `read_pasted_line: Callable[[], str | None]` from the cli as an argument;
     - it computes the time left and passes it to `wait`.
   - c. The cli defines `read_pasted_line` (one `sys.stdin.readline()`; `None` at end of input). It passes `sys.stdin.fileno()` as the descriptor, or `None` when there is none, so standard input is still read only in `cli`. At end of input the service stops watching the terminal and waits on the listener alone until the time limit.
   - d. When the time limit passes: one line, exit 1, nothing saved, the listener closed `[user: wait]`. A pasted line the reader cannot use is asked for again (connect-google-calendar's spec).
   - e. When the browser wins on a terminal (`isatty`), the cli discards pending terminal input with `termios.tcflush(fd, termios.TCIFLUSH)`. A paste finished at the same moment then never reaches the shell or its history (RK-58).
   - f. A failed bind is a refusal: one line, exit 1. Connect does not fall back to the paste alone.
4. **The sign-in otherwise stays as ADR-47 rule 3 says.**
   - PKCE S256 and a checked `state`.
   - The scope `calendar.app.created`.
   - The link printed, no browser opened (the browser half of B-223 stays deferred) `[user: redirect]`.
   - The verifier, state, code and access token held in memory only.
5. **The client file (a new external read, in storage).**
   - `tq calendar connect --client-file <path>` is required on the first connect. Given again, it replaces the stored client `[user: client]`.
   - `storage/calendar_client_file.py` reads it once:
     - it opens it with `O_RDONLY | O_NOFOLLOW` and requires `S_ISREG` by `os.fstat`;
     - it reads at most `calendar_max_read_bytes`;
     - it runs no owner or mode check, because the file sits under `/mnt/c`, where modes mean nothing.
   - The JSON's shape is checked by pure domain code:
     - an `installed` object is required;
     - `web` and `service_account` are refused;
     - the client ID and the `GOCSPX-` secret are checked for shape.
   - Only `installed.client_id` and `installed.client_secret` are copied into `google-calendar.json`. Endpoints and the redirect URI are never taken from it (security consult F-03).
   - The path and the values are never kept, printed or traced (F-05).
6. **What the credentials file holds (amends ADR-47 rule 4's first bullet).**
   - It always holds the client ID and the client secret.
   - While connected, it also holds the refresh token and the calendar ID.
   - Creation, opening, checks and the `/mnt` refusal stay as ADR-47 rule 4 says.
7. **Reconnect** `[user: reconnect]`:
   - connect reuses the stored client and calendar ID while the new token can reach that calendar;
   - when it cannot, connect creates a new calendar and says so;
   - the old refresh token is left at Google, not revoked, since Google's revocation removes the project's whole grant, the new token included (the Lead's choice; security consult F-08);
   - the file is replaced atomically, so the old token leaves the disk.
8. **Disconnect (amends ADR-47 rule 4's `disconnect` bullet).**
   - Revoke first.
   - After Google confirms, or answers with a 400 whose `error` is `invalid_token` or `invalid_grant` (the token already ended), the file is rewritten atomically without the refresh token and the calendar ID. It is no longer deleted.
   - No network, a timeout, a 5xx or any other 400 keeps the file and exits 1 with one line naming Google's manual revoke page. Google documents only "400 along with an error code", so counting every 400 as ended would also hide a refused request (the subject-matter expert's spec pass, F-04).
   - Not connected: one line, exit 0.
   - The calendar stays in Google, with the line about the titles (ADR-47 F-07) `[user: disconnect]`.
9. **Deny rules (amends ADR-47 rule 4's deny bullet).**
   - Read, Edit and Bash deny rules cover `google-calendar.json*` (the trailing `*` also covers a temporary file a crash leaves behind) and `client_secret*.json`, written as patterns anchored at the filesystem root, not `**/…` (which the security architect found likely matches only inside the repository) `[user: deny]`.
   - The exact pattern syntax is checked by a probe when the settings change is made (hypothesis: Claude Code's `//` prefix, as in `Read(//**/google-calendar.json*)`). The probe also checks the Grep and Glob tools.
   - The Bash rules are best effort: they match a command's text, so a command that does not name the file (an interpreter, a glob, a copy under another name) passes them. The protection is the Read, Edit, Grep and Glob rules and the rule that agents never read these files or run `tq calendar` commands unless the user asks, as for the notifier's secret file (security review F-06).
   - The rule that agents never run `tq calendar` commands still holds, and it moves to where agents read it: the profile's "Running safely" and `CLAUDE.md`'s "Safety" section (security review F-02).
10. **Start-up.**
    - `socket`, `select` and `selectors` join ADR-47 S-1's list.
    - `cli/calendar.py` still imports its service modules only inside its handler (ADR-47 rule 9). The new storage modules carry the `calendar_` prefix that the start-up check already names.
11. **Configuration** (ADR-22 rule 5): `[tuning] calendar_sign_in_seconds = 300` and `calendar_max_read_bytes = 65536`. The second bounds both untrusted reads: the client file and a request head. ADR-47 rule 8's `calendar_timeout_seconds` (10) joins with connect; `calendar_event_minutes` waits for sync-google-calendar.
12. **Access mechanism (amends ADR-47 rule 2).**
    - `storage/google_http.py` opens one `http.client` connection per request: HTTPS with `ssl.create_default_context()`, plain HTTP only to `127.0.0.1`. No redirect is followed and no proxy variable is read.
    - No module of `src/tq` imports `urllib.request`. A `urllib.request` opener would need a redirect handler subclass, which the base-class rule forbids (found at BUILD of connect-google-calendar).
    - The trace keeps each refusal's class as its `kind` (the cli re-raises the same error after adding the hint), so an agent sees which step failed. The listener closes before the code is exchanged, as rule 2 already says.

Out of reach:
- opening the browser (B-223, narrowed);
- a listener that serves more than one sign-in, or stays open after connect;
- an IPv6 or non-loopback bind;
- revoking an old token at reconnect;
- threads.

## Options considered

| Question | Option | Why not, or why chosen |
|---|---|---|
| How to record | A new record with `supersedes: ADR-47` | The format check would mark ADR-47 superseded while its rules 1, 2 and 5 to 8 stand; copying them into a new record doubles about 250 lines |
| How to record | Dated lines in ADR-47 only | Reverses "Nothing listens there" and "a loopback listener" (Out of reach) inside the record, which `.claude/rules/adr.md` forbids; leaves no place for this choice's options and reasons |
| How to record | **A new record that amends named rules, plus one dated line in ADR-47** | Chosen. The precedent of ADR-25 and ADR-16; passes the format check |
| Redirect | Keep current: paste only (ADR-47, scored 94) | The user chose the listener with paste as fallback (ADR-47's row, scored 86) `[user: redirect]` |
| Redirect | Listener only | A WSL forwarding failure [W1] would leave no way in (hypothesis) |
| Redirect | **Listener and paste, first wins** | Chosen by the user |
| Listener mechanism | `http.server` with `log_message` silenced (B-223's estimate) | Loads `http.client` outside `google_http.py` (ADR-47 rule 2's intent); one forgotten override prints the code (QS-19); a framework for one request |
| Listener mechanism | **Plain `socket`, one request, a fixed reply** | Chosen. Readable at this size (hypothesis: about 50 to 80 lines); nothing logs by default |
| Access mechanism | A `urllib.request` opener with a redirect-refusing handler | The handler is a subclass, which the base-class rule forbids; `http.client` per request follows no redirect and reads no proxy variable (found at BUILD) |
| Access mechanism | **One `http.client` connection per request** | Chosen (rule 12) |
| Where the wait sits | Storage reads the terminal itself | Breaks "`cli`: the only module that reads … stdin" |
| Where the wait sits | `cli` runs `select` on a socket descriptor from storage | A storage detail (a raw socket descriptor) crosses into `cli`; the network wait would sit in `cli` |
| Where the wait sits | **Storage selects, service loops, `cli` reads the line** | Chosen. Each layer keeps its own job; the service tests use a fake listener and a fake clock (QS-05) |
| Wait primitive | A thread for `input()` and a queue | A blocked `input()` cannot be cancelled when the browser wins; threads are a second concurrency idea for the reviewer (QS-03) |
| Wait primitive | `selectors.DefaultSelector` | Linux `epoll` refuses a regular file on standard input (`EPERM`) |
| Wait primitive | **`select.select`, two descriptors** | Chosen. One call; works for a terminal, a pipe and a file |
| Bind failure | Fall back to the paste alone | A second path for a failure not seen on loopback (QS-03) |
| Bind failure | **One-line refusal** | Chosen |
| Reconnect | Revoke the old token first | Google's revocation removes the project's whole grant, the new token included (the Lead's choice) |
| Read limits | Code constants | A new limit in code is a decision against ADR-22 rule 5 |
| Read limits | **One tuning value for both reads** | Chosen. Both bound an untrusted read; one value fewer |

Sensitivity and trade-off points:
- **S-1.** QS-06 depends on `socket` and `select` being imported only by `storage/calendar_redirect.py`, and only reached from inside `cli/calendar.py`'s handler (rules 2 and 10).
- **S-2.** QS-19 depends on the listener never writing a request anywhere: fixed replies, no logging, errors `from None` (rule 2). It also depends on the terminal flush (rule 3e).
- **S-3.** QS-04 depends on the stated order when both inputs are ready: the redirect first (rule 3a).
- **T-1** (replaces ADR-47 T-2). QS-03 against user effort: the design now leans toward user effort, by the user's choice. The cost is held down by a plain socket and by one select in one module.

Non-risks:
- **N-1** (amends ADR-47 N-1). Google traffic is still all outbound. The one inbound connection is on loopback, during connect only. When WSL forwarding fails, the paste still works, so no networking mode leaves the user without a way in.
- **N-2.** QS-05: the autouse fixture that refuses non-loopback connections (ADR-47, F-08) allows the listener's storage tests on `127.0.0.1`. Behaviour tests use a fake listener and a fake monotonic clock, so the time limit is tested without waiting.
- **N-3.** A local process that connects first without the `state` is ignored. One that somehow had the `state` still lacks the PKCE verifier (ADR-47 rule 3).

## Consequences

**Easier:**
- The common path needs no paste: the browser lands on a page that says tq has the sign-in.
- The paste still works wherever forwarding fails.

**Harder:**
- Two ways in to test.
- tq listens on a port for the first time, for up to `calendar_sign_in_seconds`.
- One more storage module and one more service module.
- An idle browser connection can delay a paste by up to `calendar_timeout_seconds`. The pasted line waits in the terminal buffer, not lost.

**Must change now** (connect-google-calendar):
- **ADR-47:** a dated line under Consequences: rule 3's redirect bullet, rule 4's contents, disconnect and deny-rule bullets, rule 9's module lists, Out of reach's "a loopback listener", T-2, N-1 and the B-223 row are amended by ADR-49.
- **ADR-22:** a consequence line. Rule 5's list gains `calendar_timeout_seconds`, `calendar_sign_in_seconds` and `calendar_max_read_bytes`, and storage gains three kinds of external read: the network, the client file and the loopback listener (beside ADR-47's credentials file).
- **`docs/architecture/drivers.md`, Out of scope:** "Nothing listens for a connection" becomes "Nothing listens for a connection, except `tq calendar connect`'s one-request listener on `127.0.0.1`, closed when connect ends (ADR-49)".
- **`.claude/rules/architecture.md`:** only `storage/calendar_redirect.py` imports `socket`, `select` or `selectors`, and no module of `src/tq` imports `http.server` or `socketserver`.
- **`.claude/rules/storage.md`:** the surroundings list gains the client file and the listener. The boundary list gains `RedirectListener`, the client-file reader and their error classes.
- **Fitness tests** in `tests/shared/unit/test_architecture_rules.py`:
  - after `tq list` and `tq watch --once`, none of `socket`, `select`, `selectors` is loaded, beside ADR-47's list;
  - the socket and select import is confined to the one module;
  - no `http.server` or `socketserver` in `src/tq`;
  - the boundary list.
- **Storage tests on real loopback:**
  - the bound address is `127.0.0.1`;
  - wrong `state`, another path, another method, an oversized head and an idle connection are each answered and ignored;
  - a reply never contains the request's code;
  - the listener is closed after the code, the time limit and an error.
- **Behaviour tests with a fake listener:** browser first, paste first, both at once, end of input, the time limit, a refusal from Google.
- **QS-19's test:** fake codes sent to the listener appear in no output and no trace.
- **README:** the setup section describes the "tq has the sign-in" page and the paste fallback.
- **The user's settings change:** the deny rules of rule 9, after the pattern probe.
- **The profile's "Running safely" and `CLAUDE.md`'s "Safety" section:** the real data home also holds `google-calendar.json` once the user connects; agents never run `tq calendar connect` or `disconnect` (nor `sync` later) unless the user asks; the test data home is never connected.
- **`storage/google_http.py`** (security review F-01, F-04): an HTTP error answer is read as a reply with its status before any `OSError` is caught; `OSError` and `http.client.HTTPException` become one "could not be reached" refusal; a body that is not a JSON object is an empty mapping; a URL that is not `https://` is refused unless its host is `127.0.0.1`; one plain `http.client` connection per request, so no redirect is followed and no proxy variable is read (a `urllib.request` opener would need a handler subclass, which the base-class rule forbids; found at BUILD); the default verifying TLS context (`ssl.create_default_context()`); the revoke token in the form body, never in a URL; a fitness test that `src/tq` holds no unverified context.
- **RK-54:** its mitigation names the anchored deny patterns, the kept client after disconnect, and the old token left at Google on reconnect. RK-01: the new start-up check. RK-58 is new.
- **B-223:** narrowed to opening the browser; its estimate drops the listener.

**Deferred:**

| Item | Trigger |
|---|---|
| Opening the browser (B-223) | The printed link proves awkward, or the user asks |
| Revoking old tokens at reconnect | Google offers a per-token revocation that keeps the grant, or the user asks to clean up old grants |
| A paste-only fallback when the bind fails | A bind failure is seen on a real machine |
