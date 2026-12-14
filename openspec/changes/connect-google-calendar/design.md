# Design

## Interview

The user's answers of 2026-12-14.

Round 1:

1. **Client input.** The user asked the security architect for the proper way to store and
   reference the client secret without entering it at prompts; ready to provide the downloaded
   JSON, "but it should be correctly stored and handled" (led to round 2, question 1).
2. **Reconnect.** Reuse the stored client and the calendar. (The user asked which address is
   pasted; answered in chat: the address of the page the browser lands on.)
3. **Disconnect with a sign-in that already ended.** Google's answer that the token is invalid or
   expired counts as revoked (amends ADR-47 rule 4).
4. **Disconnect when not connected.** One line, exit 0.

Round 2 (after the security architect's consult):

1. `--client-file <path>`, read up to the read limit; only the client ID and secret are copied; tq does not delete
   the download.
2. The sign-in redirect: a listener in this change (re-opens ADR-47 rule 3; B-223's listener
   half).
3. Disconnect keeps the client: it removes the refresh token and the calendar ID, and keeps the
   file.
4. Deny rules widened both ways: `client_secret*.json` added, absolute-path patterns (security
   consult F-01, F-02).

Round 3 (the listener branch):

1. Listener plus paste, whichever comes first.
2. Print the link only; no browser opened (B-223 keeps that half).
3. Give up after 5 minutes: new tuning value `calendar_sign_in_seconds` = 300.

G1 (the user's "apply", 2026-12-14T13:40Z) approved the brief with its two open questions'
recommendations: the VERIFY security probes and the QA pass may run `tq calendar connect` and
`disconnect` on throwaway data homes in the session scratchpad with a fake client file, where no
sign-in completes and no request reaches Google; the deny rules of task 7.1 and the safety lines
of task 7.4 are made in group 7.

VERIFY round 1 (the user's answers at the escalation, 2026-12-14T15:12Z): 1a: `tq calendar
connect --client-file` replaces a damaged credentials file; an unsafe one (group or others can
access it, another owner, a symbolic link) is still refused. 2a, 3a and 4a: the waiting prompt,
the intro sentence and the "last line of standard error" wording of the refusals that follow the
prompt, as the Texts below give them. 5a: the safety line gains the gate's tests and the QA
runner exemption.

VERIFY round 2 (the user's answer at the escalation, 2026-12-14T15:51Z): 6a: `sign_in_minutes`
moves to `domain/calendar_client.py`, which the start-up path already loads, so `tq list` and
`tq watch --once` no longer load `domain/calendar_auth` with `hashlib`, `base64` and
`urllib.parse` (measured: about 3.3 ms; QS-06, RK-01); the start-up check watches `hashlib`.

The Lead's choices, not asked, are the proposal's Assumptions.

## Governing records

ADR-47 (`docs/architecture/decisions/47-google-calendar-push.md`) and ADR-49 (proposed;
`49-calendar-sign-in-listener.md`; it amends ADR-47's rules 3, 4 and 9, its Out of reach list, T-2,
N-1 and the B-223 row). This design cites their rules and does not restate them. Security consult
findings are cited as "security consult F-nn"; their content is in ADR-49 rules 5, 7 and 9.

Rules this change implements:

| Record and rule | Where it lands |
|---|---|
| ADR-47 rule 2 (only `google_http.py` imports `urllib.request`, `http.client`) | `storage/google_http.py`; fitness test, group 3 |
| ADR-47 rule 3 (PKCE S256, `state`, scope `calendar.app.created`, link printed), as amended by ADR-49 rule 4 | `domain/calendar_auth.py`, `service/calendar_connect.py` |
| ADR-47 rule 4 (credentials file: create, open, checks, `/mnt` refusal, no secret in a message, `from None`), as amended by ADR-49 rules 6 and 8 | `storage/calendar_credentials.py`, `storage/calendar_failures.py` |
| ADR-47 rule 8 (endpoint URLs as module constants; `calendar_timeout_seconds`) | `storage/google_oauth.py`, `storage/google_calendar.py`, `config.toml` |
| ADR-47 rule 9 (service modules imported inside the handler), as amended by ADR-49 rule 10 | `cli/calendar.py`; start-up fitness test |
| ADR-47 S-1, N-2 (no network module on the start-up path; autouse socket fixture) | group 1 and group 6 tests |
| ADR-49 rule 2 (the listener) | `storage/calendar_redirect.py` |
| ADR-49 rule 3 (the wait: a, b, c, d, e, f) | `RedirectListener.wait`, `service/calendar_sign_in.py`, `cli/calendar.py` |
| ADR-49 rule 5 (the client file) | `storage/calendar_client_file.py`, `domain/calendar_client.py` |
| ADR-49 rule 7 (reconnect), rule 8 (disconnect) | `service/calendar_connect.py`, `service/calendar_disconnect.py` |
| ADR-49 rule 9 (deny rules; the patterns become `google-calendar.json*` and `client_secret*.json`, so the temporary file is covered; the Lead writes ADR-49 and the settings) | group 7, Lead |
| ADR-49 rule 10 (start-up), rule 11 (settings) | tests, `config.toml` |

## Settings

`[tuning]` gains three positive-integer values, each validated like the existing tuning values
(ADR-22 rule 5; ADR-49 rule 11) and added to `Settings`:

```
calendar_timeout_seconds = 10        # how long one request to Google waits
calendar_sign_in_seconds = 300       # the sign-in time limit: how long tq calendar connect waits
calendar_max_read_bytes = 65536      # the read limit (64 KiB): the most bytes read from the client file,
                                     # a request head or a pasted line
```

`[names]` gains `calendar_credentials_file = "google-calendar.json"`, beside `database_file`
(ADR-22: the names in one place).

`Settings` gains `calendar_credentials_file: str`, `calendar_timeout_seconds: int`,
`calendar_sign_in_seconds: int`, `calendar_max_read_bytes: int`. `calendar_event_minutes` waits
for sync-google-calendar. The README copies of `config.toml` follow (group 7).

## Texts

Every text is exact. Lines marked stdout go to standard output, stderr to standard error; the cli
adds `tq: ` before an error. `<link>` is alone on its line.

Calendar name: the command name `tq` (`Settings.command`). Calendar description:
`Filled by tq from your tasks. Edits made here are overwritten, and deleting this calendar removes the tasks from Google.`

Two rules govern where each text is built (found at group 2 of BUILD; two fitness tests hold
them, and the texts below do not change):

1. **The program's name comes from `Settings.command`.** No string in `src/tq` names the
   program (`tests/shared/unit/test_configuration_copies.py::test_the_source_names_no_configured_value`).
   Every text below that says `tq` (the program, the calendar's name, the browser pages) is
   built with a `program: str` argument, as `storage/failures.py` builds its errors.
2. **Below the cli, no text names a command or an option** (ADR-24 rule 7;
   `test_the_layers_below_the_command_line_name_no_command_and_no_option`). A refusal row
   that ends in a hint naming a command (`Run tq calendar connect again.`, `... tq calendar
   connect --client-file <path>.`) is split: the error class below the cli builds the cause,
   up to and including `so tq is not connected.` (or `still connected.`), and carries a
   `hint: CalendarHint | None`; `cli/calendar.py` catches every `CalendarError`, appends the
   hint sentence from `render/calendar_text.calendar_hint(hint, program)` to the error with
   `error.add_hint(...)` (which appends one space and the sentence to the message, so
   `str(error)` is the whole line) when `error.hint` is not `None`, and re-raises the same error
   `from None`. The cli prints it after `tq: ` and the trace records it with no cause, and its
   `kind` names the step that failed (`SignInTimeoutError`, `GoogleUnreachableError`, ...).

The hints (`CalendarHint`, a `Literal` in `domain/calendar_errors.py`) and their sentences:

| `hint` | Sentence (with `program` = `tq`) |
|---|---|
| `give_client_file` | `Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.` |
| `again` | `Run tq calendar connect again.` |
| `again_allow` | `Run tq calendar connect again and allow access to the calendar.` |
| `again_paste` | `Run tq calendar connect again and paste the address of this sign-in.` |
| `again_later` | `Run tq calendar connect again later.` |
| `check_connection` | `Check the connection and run tq calendar connect again.` |
| `enable_api` | `Enable it in the console, then run tq calendar connect again.` |
| `set_up_again` | `Run tq calendar connect --client-file <path to the downloaded client file> to set it up again.` |
| `try_later` | `Try again later, or remove tq's access at https://myaccount.google.com/permissions.` |

A row with no hint (the client-file rows, the credentials-file rows other
than damaged) is the cause alone, `hint` `None`. Example: the no-network row is
`GoogleUnreachableError(timeout_seconds=10, program="tq")` with the cause `Google could not be
reached (no network, or no answer within 10 seconds), so tq is not connected.` and the hint
`check_connection`.

### Connect, before waiting (stdout)

```
<program> will later send the titles and due times of your open tasks to a Google calendar named "tq"; edits made there will be overwritten.
Open this link in your browser and sign in:
<link>
```

### Prompts (stderr; program-help: "Prompts are written on standard error")

- First: `Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, paste the address from its address bar here: `
  (`5 minutes` from `calendar_sign_in_seconds`, the sign-in time limit, by the domain helper
  `sign_in_minutes`: minutes rounded up, `1 minute` or `N minutes`. The text does not quote
  Chrome's "This site can't be reached": Edge and Firefox word it differently.)
- Asked again after an unusable line: `That is not the address tq is waiting for; paste the whole address from the browser's address bar: `
- Each prompt's line is ended as `cli/prompts.ask` ends its own: when the wait ends any way
  other than a line typed at a terminal with its line end (the browser's sign-in, the time
  limit, Ctrl-C, the end of input, a line read from a pipe), the cli writes one line end on
  standard error before anything else, so what follows starts on its own line. Standard error
  of a refused connect is therefore the prompt, a line end, then the refusal line; the
  scenarios of a refusal after the prompt say "the last line of standard error is `tq: ...`"
  (the user's answer 4a); a refusal before the prompt (no client file, a bad client file, an
  unsafe or damaged credentials file, usage errors) keeps "standard error is".

### Browser pages (text/plain, fixed)

- The sign-in (status 200): `Signed in to tq. You can close this tab and return to the terminal.`
- Google's error (status 200, since the request was the one tq waited for): `The sign-in was declined. You can close this tab; tq is not connected.`
- Any ignored request (status 400): `This is not the sign-in tq is waiting for.`

Every page has the headers `Content-Type: text/plain; charset=utf-8`, `Cache-Control: no-store`
and `Connection: close`.

### Connect success (stdout)

- First connect: `Connected to Google Calendar: tq created the calendar "tq". No task has been sent yet.`
- Reconnect: `Connected to Google Calendar again: tq kept the calendar "tq".`
- Reconnect, the old calendar cannot be reached (the check answered 404): `Connected to Google Calendar: tq could not reach the calendar it used before (deleted, or in another Google account or project), so it created a new calendar "tq". If the old one still exists, you can delete it in Google.`
  Any other failure of the check is a refused connect (the refusal rows).
- With `--client-file`, after the matching line above: `You can delete the downloaded client file; tq keeps what it needs.`

### Connect refusals (stderr, exit 1)

| Cause | Text (after `tq: `) |
|---|---|
| no client stored, no file | `tq has no Google client yet. Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.` |
| client file missing or unreadable | `The client file cannot be read: <strerror>.` (never the path) |
| symbolic link | `The client file is a symbolic link; give the downloaded file itself.` |
| not a regular file | `The client file is not a regular file; give the downloaded file itself.` |
| not JSON, too large, no `installed` | `The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console.` |
| `web` | `The client file is for a web application; create a client of type Desktop app in the Google Cloud console.` |
| `service_account` | `The client file holds a service account key, not an OAuth client; create a client of type Desktop app in the Google Cloud console.` |
| bad ID or secret shape | `The client file's client ID or secret does not look like Google's; download the client's JSON again.` |
| declined (`error=access_denied`, either way in) | `The sign-in was declined, so tq is not connected. Run tq calendar connect again and allow access to the calendar.` |
| any other `error=` value | `The sign-in failed (<code>), so tq is not connected. Run tq calendar connect again.` (`<code>` only when it matches `[a-z_]{1,40}`; else omitted with its brackets and the space before them) |
| pasted `state` differs | `That address comes from another sign-in, so tq is not connected. Run tq calendar connect again and paste the address of this sign-in.` |
| time limit | `No sign-in arrived within 5 minutes, so tq is not connected. Run tq calendar connect again.` |
| bind failed | `tq could not listen for the sign-in on 127.0.0.1 (<reason>), so tq is not connected. Run tq calendar connect again.` (hint `again`; `<reason>` is the error's text) |
| code refused (`invalid_grant`) | `Google refused the sign-in code (invalid_grant), so tq is not connected. Run tq calendar connect again.` |
| scope missing from the token answer | `The sign-in did not give tq access to its calendar, so tq is not connected. Run tq calendar connect again and allow access to the calendar.` |
| 403 `accessNotConfigured` on creating or checking the calendar | `The Google Calendar API is not enabled in your Google Cloud project. Enable it in the console, then run tq calendar connect again.` |
| no network or timeout | `Google could not be reached (no network, or no answer within 10 seconds), so tq is not connected. Check the connection and run tq calendar connect again.` (`10` from `calendar_timeout_seconds`) |
| any other Google answer | `Google answered with an error (HTTP <status>[, <reason>]), so tq is not connected. Run tq calendar connect again later.` (`<reason>` is Google's short `error` or `reason` code only when it matches `[A-Za-z_]{1,40}`; never its description or message text) |
| an answer that names no calendar (the calendar's creation answered 200 without a non-empty string `id`) | `Google's answer held no calendar ID, so tq is not connected. Run tq calendar connect again later.` |
| credentials file, group or others have access | `The Google Calendar credentials file <path> is refused: group or others have access to it (run: chmod 600 <path>).` |
| credentials file, another owner | `The Google Calendar credentials file <path> is refused: it belongs to another user.` |
| credentials file, symbolic link | `The Google Calendar credentials file <path> is refused: it is a symbolic link.` |
| credentials file, damaged | `The Google Calendar credentials file <path> is damaged. Run tq calendar connect --client-file <path to the downloaded client file> to set it up again.` |

`<path>` of the credentials file is written bare, as the data-location messages of
`storage/paths.py` write theirs: it is tq's own path, not a value the user typed (program-help,
"A typed value in a message is quoted in single quotes"). The client file's path is never written.

### Disconnect (stdout)

- Revoked: `Disconnected from Google Calendar.`
- Already ended: `Disconnected from Google Calendar; the sign-in had already ended.`
- Then, for both: `The calendar "tq" stays in Google with its events; delete it there to remove the task titles.`
  and `tq kept your Google client, so tq calendar connect needs no client file next time.`
- Not connected (exit 0): `tq is not connected to Google Calendar; nothing to do.`

Disconnect refusals (stderr, exit 1), each with the hint `try_later`
(` Try again later, or remove tq's access at https://myaccount.google.com/permissions.`):

- no network or a timeout: `Google could not be reached, so tq is still connected.`
- a 5xx answer: `Google answered with an error (HTTP <status>), so tq is still connected.`
- any other answer that is not 200 or 400: `Google refused to end the sign-in (HTTP <status>), so tq is still connected.`,
  with `, <reason>` after the status when the body gives one.

A 400 whose `error` is not `invalid_token` or `invalid_grant` gives its own refusal (exit 1):
`Google refused to end the sign-in (HTTP 400[, <reason>]), so tq is still connected. Try again later, or remove tq's access at https://myaccount.google.com/permissions.`
(`<reason>` as in the connect refusals: Google's short code only when it matches
`[A-Za-z_]{1,40}`). Only a 400 with one of those two `error` values counts as already
ended (the subject-matter expert found no documented error code; a risk, verified at the user's
first real disconnect).
"Not connected" means no credentials file, or a file with no refresh token (a second disconnect
says the not-connected line and sends nothing).

### Help

- The top-level epilog gains one line in the existing form (`cli/parsers.py`, after `watch`;
  `epilog` has 4 lines of room under the 200-line module limit): `  calendar connect a Google calendar for your tasks, or disconnect it`
  (one space: `calendar` has 8 letters, so its description starts in the same column as
  `  restore  take ...`).
- `tq calendar --help`: `usage: tq calendar <connect|disconnect> [options]`, then
  `  connect [--client-file PATH]  sign in to Google and create the calendar "tq"` and
  `  disconnect                    end the sign-in; tq keeps the client` (the line is `disconnect  end the sign-in; <program> keeps the client` after the column of the `connect` line).
- `tq calendar connect --help`: the option help of `--client-file PATH` is
  `the client file downloaded from the Google Cloud console; needed the first time`.
  `tq calendar disconnect --help`: usage and the description `End the sign-in to Google; tq keeps the client.`
- Refusals of the subcommand word (stderr, exit 2, the pattern of program-help's "An unknown
  command or option is refused"): no subcommand, `tq: calendar needs connect or disconnect. Try 'tq calendar --help'.`;
  another word, `tq: unknown calendar command '<word>'. Try 'tq calendar --help'.` (the word
  quoted as program-help's quoting rule says).

## Modules and signatures (package tree; each module under 200 lines)

New public names with their signatures (L-16); the tasks' `Signatures:` lines copy them.

### domain

- `domain/calendar_auth.py` (pure; no `os`, `pathlib`, no network):
  - `pkce_challenge(verifier: str) -> str`: S256, base64url without padding.
  - `authorization_url(endpoint: str, client_id: str, redirect_uri: str, state: str, challenge: str) -> str`:
    the link; the endpoint is an argument, since its constant lives in storage (ADR-47 rule 8)
    and the domain imports no storage.
  - `CALENDAR_SCOPE: str = "https://www.googleapis.com/auth/calendar.app.created"`.
  - `SignInKind = Literal["code", "refused", "wrong_state", "unusable", "terminal_line", "time_up"]`
    (a `Literal`, not an `Enum`: plain strings that mypy checks).
  - `@dataclass(frozen=True) class SignInResult` with `kind: SignInKind`, `code: str = ""`,
    `error: str = ""`.
  - `read_redirect_target(target: str, state: str) -> SignInResult`: reads a request target
    (`/?state=...&code=...`) or a pasted whole address; returns `code`, `refused` (Google's
    `error`), `wrong_state` or `unusable`.
- `domain/calendar_client.py`:
  - `sign_in_minutes(seconds: int) -> str`: `"5 minutes"`, `"1 minute"`; rounds up with
    `math.ceil(seconds / 60)`; used by the waiting prompt and the timeout refusal. It lives
    here, not in `calendar_auth`, because `render/calendar_text` is on every command's start-up
    path and `calendar_auth` imports `hashlib`, `base64` and `urllib.parse` (VERIFY round 2, 6a).
  - `@dataclass(frozen=True) class OAuthClient` with `client_id: str`, `client_secret: str`
    (named for OAuth, so it is not mistaken for the storage objects that talk to Google).
  - `check_client_object(parsed: object) -> OAuthClient`: the pure shape check of the parsed JSON;
    raises `ClientFileError` (below).
  - `calendar_description(program: str) -> str`: the calendar's description of Texts, which the
    service passes to `GoogleCalendar.create` with the name `program` (Texts rule 1).
- `domain/calendar_errors.py` (errors.py is at 180/200): error classes of `TqError`, one per kind
  of refusal, so the trace's `kind` tells an agent which step failed without the message text:
  - `CalendarHint = Literal["give_client_file", "again", "again_allow", "again_paste", "again_later", "check_connection", "enable_api", "set_up_again", "try_later"]`
    (Texts, rule 2);
  - `SHORT_CODE = re.compile(r"[A-Za-z_]{1,40}")`: the one pattern for Google's short codes,
    used by the service and storage (it replaces `_SHORT_CODE` and `_REASON`);
  - `class CalendarError(TqError)` with `__init__(self, message: str, hint: CalendarHint | None = None)`,
    the attribute `hint` (no `message` attribute: `str(error)` is the one text, VERIFY round 2) and `def add_hint(self, sentence: str) -> None` (appends `" " + sentence`
    to the message, its `args[0]`, so `str(error)` is the whole line): the base of every calendar refusal below the cli, domain and
    storage alike, so the cli catches one class; it is no refusal kind of its own and is never
    raised itself;
  - each kind a `CalendarError` taking its cause from Texts as `message: str` and its hint:
    `ClientFileError` (every client-file row, no hint), `NoClientError` (`give_client_file`),
    `SignInRefusedError` (declined and the scope missing: `again_allow`; another `error=` value
    and the code refused: `again`; a pasted address from another sign-in: `again_paste`),
    `SignInTimeoutError` (`again`);
  Storage's own classes are listed with their modules below; each is a `CalendarError`.

### storage

- `storage/calendar_credentials.py` (ADR-47 rule 4; ADR-49 rules 6, 8):
  - `@dataclass(frozen=True) class Credentials` with `client: OAuthClient`,
    `refresh_token: str | None`, `calendar_id: str | None` (`None` for both after a disconnect).
  - `class CredentialsStore` with `__init__(self, path: Path, owner_id: int)`,
    `read(self) -> Credentials | None` (`None` when the file is absent; opens with
    `O_RDONLY | O_NOFOLLOW`, checks `fstat`: owner equal to `owner_id`, mode `& 0o077` clear;
    parses JSON) and `write(self, credentials: Credentials) -> None` (a temporary file in the
    same folder named `google-calendar.json.<16 hex>.tmp`, the suffix from `calendar_random`,
    created with `O_CREAT | O_EXCL` and mode 600, fsynced before `os.replace`, and unlinked in a
    `finally` when the replace did not happen).
    `owner_id` is the seam for "another owner": production passes `os.getuid()`; a unit test
    passes another number, and the behaviour steps pass a user id other than the one the store
    compares against, for "A credentials file owned by another user is refused".
  - `credentials_store(settings: Settings) -> CredentialsStore`: the path in the data folder
    (`paths.data_folder`, with its `/mnt` refusal) and `os.getuid()`.
  - `class CredentialsFileError(CalendarError)` with `__init__(self, path: Path, reason: str)`:
    the cause of its row (`<path>` bare); `hint` is `set_up_again` for the damaged row and
    `None` for the others. Its texts name no program, so it takes none. An `OSError` without an
    errno gives the error's own text, not `os.strerror(0)` ("Success"), here and in
    `calendar_client_file`.
  - `class CredentialsDamagedError(CredentialsFileError)`: raised for text that is not the
    expected JSON, hint `set_up_again` (no comparison of reason strings). `connect` with a client
    file catches only this class around the store's read and goes on as a first connect; the
    atomic write replaces the file after a successful sign-in. Without a client file, and in
    disconnect, it is refused as before.
  - The temporary file's random suffix is a named local with a comment: 16 hex digits (48
    random bits) from `calendar_random`.
  - The file's name is a `[names]` setting, `calendar_credentials_file = "google-calendar.json"`,
    beside `database_file` (ADR-22: the names in one place; Settings).
- `storage/calendar_client_file.py` (ADR-49 rule 5):
  - `read_client_file(path: str, max_bytes: int) -> OAuthClient`:
    `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` (a FIFO then cannot hang the open), `S_ISREG` by
    `os.fstat` (a FIFO or a folder gives the not-a-regular-file line), at most `max_bytes` read (a
    file of `max_bytes + 1` bytes is too large), no owner or mode check; the path arrives as the
    typed string, since the service imports no `pathlib`.
- `storage/calendar_random.py`:
  - `random_text() -> str`: `secrets.token_urlsafe(48)`, 64 characters of the URL-safe alphabet,
    used for both the PKCE verifier (43 to 128 characters, ADR-47 rule 3) and the `state`; the
    only module that imports `secrets`.
- `storage/calendar_redirect.py` (ADR-49 rules 2, 3a), the only module importing `socket`,
  `select` or `selectors`:
  - `class RedirectListener` with `__init__(self, max_read_bytes: int, timeout_seconds: int, program: str)`
    (binds `127.0.0.1`, port 0, backlog 1; `program` names the program in the browser pages and
    the bind-failure line, Texts rule 1), `port: int` property,
    `wait(self, state: str, terminal_fd: int | None, seconds: float) -> SignInResult`, and
    `close(self) -> None`; usable as a context manager so it closes on every path.
  - `class RedirectError(CalendarError)` with `__init__(self, reason: str, program: str)` for a
    failed bind (`<program> could not listen for the sign-in on 127.0.0.1 (<reason>), so
    <program> is not connected.`; hint `again`); `<reason>` comes from `os_reason(error)` in
    `calendar_failures`, as for the client and credentials files (VERIFY round 2).
- `storage/google_http.py` (the only module importing `http.client` and `ssl`; no module
  imports `urllib.request`, ADR-49 rule 12):
  - `class GoogleHttp` with `__init__(self, timeout_seconds: int, max_bytes: int, program: str)`
    (`program` kept as the attribute `program`, for its own errors and for `GoogleSignIn` and
    `GoogleCalendar`, which read it to build theirs; Texts rule 1),
    `post_form(self, url: str, fields: Mapping[str, str]) -> HttpReply` and
    `request_json(self, method: str, url: str, token: str, body: Mapping[str, object] | None) -> HttpReply`.
  - `@dataclass(frozen=True) class HttpReply` with `status: int`, `body: Mapping[str, object]`.
  - No redirect followed; `Authorization: Bearer` header; the read bounded by `max_bytes`. A URL
    that is not `https://` is refused unless its host is `127.0.0.1` (before any connection).
    One plain `http.client` connection per request (`HTTPSConnection` with
    `ssl.create_default_context()`, `HTTPConnection` only for `127.0.0.1`): no redirect is
    followed and no proxy variable is read. (Changed at BUILD from a `urllib.request` opener,
    whose redirect-refusing handler would be a subclass the base-class rule forbids.) Every
    answer, an error status included, is an `HttpReply` with its status and its body read
    bounded by `max_bytes`; `OSError` (which covers `ssl.SSLError`, timeouts and
    `ConnectionError`) and `http.client.HTTPException` raise `GoogleUnreachableError` `from
    None`; a body that is not a JSON object becomes an empty mapping, so `google_error` gives
    `GoogleAnswerError(status, None, program)`. `GoogleSignIn.exchange_code` reads a 200 answer
    that lacks a string refresh token, access token or scope as the scope refusal
    (`again_allow`); `revoke` reads any status other than 200 and 400 as Google refusing
    (`DisconnectRefusedError(status, reason, program)`: it passes the status, and the reason,
    for every answer it got).
- `storage/google_oauth.py`:
  - `AUTHORIZATION_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"`,
    `TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"`,
    `REVOKE_ENDPOINT = "https://oauth2.googleapis.com/revoke"` (module constants, ADR-47 rule 8).
  - `class GoogleSignIn` with `__init__(self, http: GoogleHttp, token_endpoint: str | None = None, revoke_endpoint: str | None = None)`
    (`None` takes the module constant when the object is built, so the behaviour steps can point
    the constants at the fake Google; unit tests pass the fake's URLs),
    `exchange_code(self, client: OAuthClient, code: str, verifier: str, redirect_uri: str) -> TokenGrant`
    (refuses a grant whose `scope` lacks `CALENDAR_SCOPE`) and
    `revoke(self, token: str) -> bool` (`True` when revoked, `False` when Google answered 400 with
    the `error` `invalid_token` or `invalid_grant`: already ended; any other 400 raises the error
    that gives the disconnect refusal line). The token goes in the form body through `post_form`,
    never in the URL.
  - `@dataclass(frozen=True) class TokenGrant` with `refresh_token: str`, `access_token: str`.
    The access token goes from the grant straight to `GoogleCalendar`'s calls and is never stored
    (ADR-49 rule 4).
- `storage/google_calendar.py`:
  - `CALENDAR_API = "https://www.googleapis.com/calendar/v3"`.
  - `class GoogleCalendar` with `__init__(self, http: GoogleHttp, api: str | None = None)`,
    `create(self, access_token: str, name: str, description: str) -> str` (returns the calendar
    ID; a 200 answer without a non-empty string `id` is `CalendarIdMissingError(program)`,
    the row "an answer that names no calendar") and `reachable(self, access_token: str, calendar_id: str) -> bool` (an events listing of
    at most one, `maxResults=1`, the call the spike verified; `False` on 404; any other
    failure raises, which refuses the connect).
- `storage/calendar_failures.py` (storage/failures.py is at 195/200): the translation of network
  and Google answers to tq's words, each raised `from None`:
  - `google_error(status: int, body: Mapping[str, object], program: str) -> CalendarError`: `invalid_grant` becomes
    `SignInRefusedError`, 403 `accessNotConfigured` `CalendarApiDisabledError`, anything else
    `GoogleAnswerError`. The reason is read from a string `error` (the token endpoint's shape)
    or from `error.errors[0].reason` (the Calendar API's shape), kept only when it matches
    `[A-Za-z_]{1,40}`;
  - the classes, one per kind, as in domain, each a `CalendarError` whose `message` is the
    cause of its row and whose `hint` is fixed per class (Texts, rule 2); the last argument
    `program` of each names the program:
    `GoogleUnreachableError(timeout_seconds: int, program: str)` (the connect row "no network
    or timeout", hint `check_connection`; `GoogleHttp` raises it with its own
    `timeout_seconds`), `GoogleAnswerError(status: int, reason: str | None, program: str)` (the
    row "any other Google answer", hint `again_later`), `CalendarIdMissingError(program: str)`
    (the row "an answer that names no calendar", hint `again_later`; VERIFY round 2: a status
    200 is no error, so the cause names none), `CalendarApiDisabledError()` (the 403
    row: its cause names no program, hint `enable_api`), `DisconnectRefusedError(status: int |
    None, reason: str | None, program: str)` (hint `try_later`; status `None`: the cause
    `Google could not be reached, so tq is still connected.`; a 5xx status: `Google answered
    with an error (HTTP <status>), so tq is still connected.`; any other status: `Google refused
    to end the sign-in (HTTP <status>[, <reason>]), so tq is still connected.`), and
    `InsecureUrlError(program: str)` (`tq refused to send a request to Google without
    encryption.`, no hint; raised by `GoogleHttp` for a URL that is not `https://` and not on
    `127.0.0.1`, which only a bug can give, since the endpoints are constants);
  - the `invalid_grant` refusal and the scope refusal of `GoogleSignIn.exchange_code` are the
    domain's `SignInRefusedError` with hints `again` and `again_allow`;
  - `GoogleSignIn.revoke` raises `DisconnectRefusedError(None, None, program)` `from None` when
    Google cannot be reached, and `DisconnectRefusedError(<status>, <reason>, program)` for any
    answer that is not 200 or an ended-sign-in 400 (a 5xx, a 401, any other 400), so the
    disconnect service passes the error on unchanged.

### service

- `service/calendar_sign_in.py` (ADR-49 rule 3b):
  - `class SignInWait` with
    `__init__(self, listener: RedirectListener, clock: Callable[[], float], seconds: int)` and
    `wait(self, state: str, terminal_fd: int | None, read_pasted_line: Callable[[], str | None], ask_again: Callable[[], None]) -> SignInResult`.
    It computes the time left (monotonic clock) and passes it to `listener.wait`; on
    `terminal_line` it calls `read_pasted_line`, reads the line with `read_redirect_target`,
    and asks again on `unusable`; on `None` (end of input) it stops watching the terminal and
    waits on the listener alone.
- `service/calendar_connect.py`:
  - `class CalendarConnection` with
    `__init__(self, settings: Settings, store: CredentialsStore, sign_in: GoogleSignIn, calendar: GoogleCalendar, open_listener: Callable[[], RedirectListener], random_text: Callable[[], str], clock: Callable[[], float])`
    (ADR-47 rule 9: the HTTP objects and the random source come through the constructor) and
    `connect(self, client_file: str | None, show_link: Callable[[str], None], terminal_fd: int | None, read_pasted_line: Callable[[], str | None], ask_again: Callable[[], None]) -> ConnectOutcome`:
    the client (the file, else the stored one, else `NoClientError`), the listener opened, the
    link built and handed to `show_link` (callbacks rather than two steps, so the listener's
    `with` block spans the whole sign-in and closes on every path), the wait (`SignInWait`)
    inside the `with`; after the `with` ends (the listener is closed before the code is
    exchanged, ADR-49 rule 2) the code exchanged, reachability checked, the calendar kept or
    created (ADR-49 rule 7), the file written last. With a client file, a
    `CredentialsDamagedError` from the store's read (and only that) goes on as a first connect. The
    service prints nothing and imports neither `sys` nor `cli`.
  - `@dataclass(frozen=True) class ConnectOutcome` with `reconnected: bool` and
    `calendar_created: bool` (first connect: `False`, `True`; reconnect: `True`, `False`;
    reconnect with the calendar gone: `True`, `True`). It and `DisconnectOutcome` live in
    `domain/calendar_client.py` (moved at BUILD: `render/calendar_text.py` takes both and may
    import only the domain); the service modules import them from there.
  - `calendar_connection(settings: Settings) -> CalendarConnection`: builds the real storage
    objects (`credentials_store`, `GoogleHttp`, `GoogleSignIn`, `GoogleCalendar`,
    `RedirectListener`, `calendar_random.random_text`, `time.monotonic`); the cli calls it inside its
    handler. The behaviour steps replace `RedirectListener` as this module names it and point
    the endpoint constants at the fake Google.
- `service/calendar_disconnect.py`:
  - `disconnect_calendar(store: CredentialsStore, sign_in: GoogleSignIn) -> DisconnectOutcome`,
    `DisconnectOutcome = Literal["not_connected", "revoked", "already_ended"]`;
    `calendar_disconnection(settings: Settings) -> tuple[CredentialsStore, GoogleSignIn]` builds
    the real ones.

### render and cli

- `render/calendar_text.py` (every function takes the program's name, Texts rule 1):
  `connect_intro(link: str, program: str) -> list[str]`,
  `connect_prompt(seconds: int) -> str`, `connect_prompt_again(program: str) -> str`,
  `connect_success(outcome: ConnectOutcome, client_file_given: bool, program: str) -> list[str]`,
  `disconnect_message(outcome: DisconnectOutcome, program: str) -> list[str]` and
  `calendar_hint(hint: CalendarHint, program: str) -> str` (the hint table of Texts). The
  listener's browser pages are texts of `storage/calendar_redirect.py`, built with `program`;
  the causes of the refusals live with their error classes, the hints here (Texts, rule 2).
- `cli/calendar.py`, in the shape of `cli/purge.py`: `calendar_parser(program: str) -> CommandParser`
  (the subcommand word read first, then `connect [--client-file PATH]` or `disconnect`),
  `calendar_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int`
  (the `_COMMANDS` handler; imports its service modules inside it, ADR-47 rule 9),
  `read_pasted_line(stdin: TextIO, max_read_bytes: int) -> str | None` (one
  `stdin.readline(max_read_bytes)`; `None` at end of input; a line that reaches the limit
  without a line end is unusable: it reads on and drops the rest of that line, in bounded
  reads of the same size, and returns it as unusable once, so the prompt asks again once, not
  once per part), `terminal_descriptor(stdin: TextIO) -> int | None` (`stdin.fileno()`, `None` when the
  stream has none, as the behaviour tests' in-memory input) and
  `flush_terminal(stdin: TextIO) -> None` (`termios.tcflush(fd, termios.TCIFLUSH)` when
  `stdin.isatty()`, ADR-49 rule 3e; `termios` is imported inside this function, not at the
  top, so no command's start-up loads it, and the start-up check watches `termios` too,
  ADR-49 rule 10). `calendar_command` catches `CalendarError`, calls
  `error.add_hint(calendar_hint(error.hint, program))` when `error.hint` is not `None`, and
  re-raises the same error `from None`.
- `cli/__init__.py`: the `_COMMANDS` entry for `calendar`. `cli/parsers.py`: the epilog line.

### Why the new abstractions have two uses

`google_http.py` serves `google_oauth.py` and `google_calendar.py` (and the sync change after).
`calendar_failures.py` serves all three storage network modules. `SignInResult` is the shared
value of the pure reader, the listener and the wait. `calendar_credentials.py` serves connect and
disconnect.

## Package tree

New modules (the README's tree gains their lines, group 7):

```
src/tq/cli/calendar.py
src/tq/render/calendar_text.py
src/tq/service/calendar_connect.py
src/tq/service/calendar_sign_in.py
src/tq/service/calendar_disconnect.py
src/tq/domain/calendar_auth.py
src/tq/domain/calendar_client.py
src/tq/domain/calendar_errors.py
src/tq/storage/calendar_credentials.py
src/tq/storage/calendar_client_file.py
src/tq/storage/calendar_redirect.py
src/tq/storage/calendar_random.py
src/tq/storage/calendar_failures.py
src/tq/storage/google_http.py
src/tq/storage/google_oauth.py
src/tq/storage/google_calendar.py
```

## Test strategy (`.claude/rules/testing.md`)

- **Unit:**
  - domain: the authorization URL, the PKCE known-answer vector from RFC 7636 appendix B, the
    redirect reader, the client shape check;
  - storage: credentials file modes, `O_EXCL`, symbolic link, damaged JSON, another owner by the
    seam named above (`owner_id`), no temporary file left after a failed write, the client file
    (a file of 65537 bytes, a FIFO refused with the not-a-regular-file line without blocking, an
    over-long pasted line asked again); `google_http` against a local
    `http.server` fake on `127.0.0.1` in a thread (no redirect followed, the Bearer header, the
    timeout, an HTML 502 page, a JSON list body, a truncated body, a 400 with `invalid_grant`
    that gives `SignInRefusedError` and not unreachable, an `http://` URL to another host refused
    before any connection); `google_oauth` and `google_calendar` against the same fake; `calendar_redirect` on
    real loopback (bound to `127.0.0.1`, ignored requests, a reply never holds the code, closed on
    every path);
  - service: a fake listener, a fake HTTP object, a fake monotonic clock.
- **Behaviour (Gherkin):** `tests/product/features/calendar_connection.feature` with
  `tests/product/features/test_calendar_connection.py` and steps in
  `tests/support/steps_calendar.py`. The steps replace `RedirectListener` with a scripted fake and
  point the endpoint constants at a fake Google (`tests/support/fake_google.py`: a local
  `http.server` on `127.0.0.1` that records requests and answers by script), as the existing steps
  already monkeypatch module attributes. Fake secrets are built at run time
  (`"GOCSPX-" + "x" * 28`), never committed; client files are written to `tmp_path` under a
  neutral name such as `desktop-client.json` (security consult F-07; `.gitignore` ignores
  `client_secret*.json`). The program-help and command-trace scenarios go in their existing
  feature files.
- **End-to-end:** the installed `tq calendar --help`, `tq calendar disconnect` when not connected,
  and `tq calendar connect` without a client file (no network needed).
- **Fitness** (`tests/shared/unit/test_architecture_rules.py`): after `tq list` and
  `tq watch --once` none of `urllib.request`, `http.client`, `ssl`, `socket`, `select`,
  `selectors`, `tq.storage.google_*`, `tq.storage.calendar_*` is loaded; `urllib.request` and
  `http.client` are imported only in `storage/google_http.py`; `socket`, `select` and `selectors`
  only in `storage/calendar_redirect.py`; no `http.server` or `socketserver` in `src/tq`; `src/tq`
  holds no `_create_unverified_context`, `CERT_NONE` or `check_hostname = False`; the
  service's storage boundary list. An autouse fixture in `tests/conftest.py` refuses any
  `socket.connect` to a non-loopback address during the suite, with a test that shows it fires
  (ADR-47 N-2, security consult F-08). Tests already green when written (a confinement rule with
  no module yet) are named with `--passing` in their task.
- **Lint and coverage:** ruff with `--no-cache`, strict mypy (the signatures above are the
  contract), 100% branch coverage of `src/` and `scripts/`.
- **QA:** B-230: QA-269 and QA-270 verify D-14's fix in this change's QA run; no code.

## Security probes

P1 (the deny patterns `google-calendar.json*` and `client_secret*.json`, after the settings
change, group 7; checks the Read, Edit, Grep and Glob tools and Bash, on the `.tmp` name too),
P4 (the listener: `127.0.0.1` only, fixed 400 replies, the port closed after Ctrl-C, the code
nowhere) and P5 (a FIFO client file) run after BUILD, at VERIFY, on throwaway data homes in the
session scratchpad and a fake client file. P2 and P3 ran at PROPOSE (results in the security
review record).

## Estimate

- Counts: 7 task groups (6 software-engineer groups, 1 Lead group), about 10 maker runs (6
  software-engineer runs, about 3 test-engineer runs, 1 for the fixes); about 35 files changed or
  added (16 source modules, about 12 test files, 3 delta specs, README, rules, ADRs, settings);
  49 scenarios added; about 30 new public names; a decision draft (ADR-49); reviewers: code,
  architecture, UX, security (focused, with probes), prompt audit (the deny rules and the rules
  files), QA; no risk rated high.
- Size: large (7 task groups, more than 20 files, a decision draft).
- Comparables (the estimates record): build-notifier ($23.56, 62 min: a network client and a
  secret file), add-task-notifications ($26.41, 78 min: a new capability with an outside
  program), add-agent-logging ($42.05, 103 min: the latest large change, with two review rounds).
  No overrun inflated their times (add-task-notifications' QA run passed its box by 4 minutes).
- Range before the correction: cost $24-58 (the comparables' $24-42, widened by about $12 for
  four more maker runs and the security architect's two runs, and by $4 for the 13 scenarios the
  spec reviews added); time 60-170 min (62-103, widened by about 45 min for four more task groups
  and 20 min for those scenarios).
- Correction (the record's `Correction` line, cost x0.66, time x0.50): **$16-38, 30-85 min** from
  G1 to G2.
- The correction pulls the range below add-agent-logging's actual ($42.05 and 103 min against an
  estimate of $19-26 and 25-40 min); the next retro's `bias` run shows whether the factors hold.

## Risks

- RK-58 (new, in the register): a sign-in address reaches the shell or its history; low/low;
  reduced by the terminal flush (ADR-49 rule 3e).
- This change: Google's answer to revoking a token that already ended is not documented (the
  subject-matter expert found no primary source), and disconnect reads an HTTP 400 from the
  revoke endpoint whose `error` is `invalid_token` or `invalid_grant` as "already ended" (any
  other 400 keeps the file and refuses). Medium/low: a wrong reading says disconnected while the
  token stays usable at Google until it expires; the README names Google's manual revoke page.
  Reduce: the user's first real disconnect checks it. Owner: Lead. Ends with the change.
- This change: WSL's localhost forwarding fails for the listener. Medium/low: the paste still
  works (ADR-49 N-1). Ends with the change.
- This change: `cli/parsers.py` is at 196/200 and takes one epilog line. Low/low: RK-19's split
  comes first if it overflows.
- RK-54 (the refresh token leaks): its mitigation gains the anchored deny patterns, the client
  kept after a disconnect and the old token left at Google on a reconnect (group 7). RK-21 and
  RK-01 are updated as ADR-47's Must change lists.
