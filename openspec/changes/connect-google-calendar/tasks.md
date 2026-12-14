# Tasks

Backlog items: every group serves B-215; B-230 is QA only (QA-269 and QA-270, in this change's QA
pass, no code).

Every `Run:` line uses `-q --tb=line -rf`. One test-engineer run holds about 8 test files at most:
one run serves groups 1 and 2; one serves groups 3 and 4; one serves group 5; one serves group 6
(its feature, steps and fake Google are a mechanical block of 8 files).

## 1. Settings and domain (software engineer)

- [x] 1.1 Settings and config (B-215): `[tuning]` gains `calendar_timeout_seconds`,
  `calendar_sign_in_seconds`, `calendar_max_read_bytes`, validated as positive integers like the
  existing tuning values; `[names]` gains `calendar_credentials_file = "google-calendar.json"`;
  `Settings` gains the four fields.
  - Tests: `tests/product/unit/storage/test_configuration_file.py`,
    `tests/product/unit/service/test_load_settings.py`.
  - Reuse: `tests/support/configuration.py`; the settings fixtures of the two test files.
  - Design: Settings.
  - Signatures: `Settings.calendar_credentials_file: str`, `Settings.calendar_timeout_seconds: int`,
    `Settings.calendar_sign_in_seconds: int`, `Settings.calendar_max_read_bytes: int`.
  - Code: `src/tq/domain/settings.py`, `src/tq/storage/configuration.py`, `src/tq/config.toml`.
  - Run: `uv run pytest tests/product/unit/storage/test_configuration_file.py tests/product/unit/service/test_load_settings.py -q --tb=line -rf`
- [x] 1.2 `calendar_auth`, `calendar_client` and `calendar_errors` (B-215): the PKCE challenge
  (RFC 7636 appendix B vector), the authorization URL, the redirect and pasted-address reader, the
  client shape check, and the error texts.
  - Tests: `tests/product/unit/domain/test_calendar_auth.py` (new),
    `tests/product/unit/domain/test_calendar_client.py` (new),
    `tests/product/unit/domain/test_calendar_errors.py` (new).
  - Reuse: `tests/support/configuration.py` for a `Settings` value; `tests/support/`.
  - Design: Texts, Modules and signatures (domain), Test strategy.
  - Signatures: `pkce_challenge(verifier: str) -> str`;
    `authorization_url(endpoint: str, client_id: str, redirect_uri: str, state: str, challenge: str) -> str`;
    `CALENDAR_SCOPE: str = "https://www.googleapis.com/auth/calendar.app.created"`;
    `SignInKind = Literal["code", "refused", "wrong_state", "unusable", "terminal_line", "time_up"]`;
    `@dataclass(frozen=True) class SignInResult` with `kind: SignInKind`, `code: str = ""`,
    `error: str = ""`;
    `read_redirect_target(target: str, state: str) -> SignInResult`;
    `@dataclass(frozen=True) class OAuthClient` with `client_id: str`, `client_secret: str`;
    `check_client_object(parsed: object) -> OAuthClient`;
    `calendar_description(program: str) -> str`;
    `CalendarHint` (a `Literal` of the nine hints of the design's Texts);
    `class CalendarError(TqError)` with `__init__(self, message: str, hint: CalendarHint | None = None)`;
    the kinds of `CalendarError`, each with `message: str` and `hint`: `ClientFileError`,
    `NoClientError`, `SignInRefusedError`, `SignInTimeoutError`;
    `class CalendarRefusedError(TqError)` with `__init__(self, message: str)`.
    No string in these modules names the program or a command (the design's Texts rules 1 and 2).
  - Code: `src/tq/domain/calendar_auth.py`, `src/tq/domain/calendar_client.py`,
    `src/tq/domain/calendar_errors.py`.
  - Run: `uv run pytest tests/product/unit/domain/test_calendar_auth.py tests/product/unit/domain/test_calendar_client.py tests/product/unit/domain/test_calendar_errors.py -q --tb=line -rf`
- [x] 1.3 The autouse socket fixture (B-215; test only): any `socket.connect` to a non-loopback
  address during the suite is refused, and a test shows the fixture fires (ADR-47 N-2, security
  consult F-08).
  - Tests: `tests/conftest.py`, `tests/shared/unit/test_socket_guard.py` (new).
  - Passing before the code (flow.py red --passing): the fixture's own test, since no module
    connects yet.
  - Reuse: the autouse fixtures of `tests/conftest.py`.
  - Design: Test strategy (Fitness).
  - Signatures: none (a fixture).
  - Code: none (test only).
  - Run: `uv run pytest tests/shared/unit/test_socket_guard.py -q --tb=line -rf`

## 2. Storage files (software engineer)

- [x] 2.1 `calendar_credentials` (B-215): create with mode 600 and `O_EXCL`, read with
  `O_NOFOLLOW`, refuse group or others access, another owner, a symbolic link and damaged JSON;
  atomic replace through a temporary file `google-calendar.json.<16 hex>.tmp` (random suffix from
  `calendar_random`, fsynced before `os.replace`, unlinked in a `finally` when the replace did not
  happen; a test shows no temporary file is left after a failed write); the refusal texts; the
  scenarios "A credentials file owned by another user is refused" (the `owner_id` seam) and
  "Disconnect refuses a credentials file that others can read" are served here at unit level.
  - Tests: `tests/product/unit/storage/test_calendar_credentials.py` (new).
  - Reuse: the file and mode helpers of `tests/product/unit/storage/test_trace_file.py`;
    `tests/support/`.
  - Design: Texts (credentials file rows), Modules and signatures (storage).
  - Signatures: `@dataclass(frozen=True) class Credentials` with `client: OAuthClient`,
    `refresh_token: str | None`, `calendar_id: str | None`;
    `class CredentialsStore` with `__init__(self, path: Path, owner_id: int)`,
    `read(self) -> Credentials | None` and `write(self, credentials: Credentials) -> None`;
    `credentials_store(settings: Settings) -> CredentialsStore`;
    `class CredentialsFileError(CalendarError)` with `__init__(self, path: Path, reason: str)`
    (the damaged row's cause ends at `is damaged.`, hint `set_up_again`; the design's Texts rule 2).
  - Code: `src/tq/storage/calendar_credentials.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_calendar_credentials.py -q --tb=line -rf`
- [x] 2.2 `calendar_client_file` and `calendar_random` (B-215): opened with
  `O_RDONLY | O_NOFOLLOW | O_NONBLOCK`, `S_ISREG` checked, then read; the read limit (a file one
  byte over it is refused); only the client ID and secret copied; the verifier, the state and the
  temporary file's suffix from `secrets`. Unit tests: a FIFO is refused with the
  not-a-regular-file line without blocking; a file that does not exist and a folder give their
  lines.
  - Tests: `tests/product/unit/storage/test_calendar_client_file.py` (new),
    `tests/product/unit/storage/test_calendar_random.py` (new).
  - Reuse: `tests/support/`; `tmp_path` files under neutral names (`desktop-client.json`), fake
    secrets built at run time.
  - Design: Texts (client file rows), Modules and signatures (storage).
  - Signatures: `read_client_file(path: str, max_bytes: int) -> OAuthClient`;
    `random_text() -> str`.
  - Code: `src/tq/storage/calendar_client_file.py`, `src/tq/storage/calendar_random.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_calendar_client_file.py tests/product/unit/storage/test_calendar_random.py -q --tb=line -rf`

## 3. Storage network (software engineer)

- [x] 3.1 `google_http` and `calendar_failures` (B-215): no redirect followed, the Bearer header,
  the timeout, the bounded read; network and Google errors in tq's own words, raised `from None`.
  One plain `http.client` connection per request (the design's google_http bullet, changed at
  BUILD from a `urllib.request` opener): every answer is an `HttpReply` with its status, its body
  read bounded by `max_bytes`; `OSError` and `http.client.HTTPException` give
  `GoogleUnreachableError` `from None`; a body that is not a JSON object becomes an empty mapping
  (`GoogleAnswerError(status, None, program)`). A URL that is not `https://` is refused unless its
  host is `127.0.0.1`; HTTPS uses the default verifying context. Tests include: an HTML 502 page, a JSON list body, a truncated body, a 400
  with `invalid_grant` that gives `SignInRefusedError` and not unreachable, and an `http://` URL
  to another host refused before any connection.
  - Tests: `tests/product/unit/storage/test_google_http.py` (new),
    `tests/product/unit/storage/test_calendar_failures.py` (new).
  - Reuse: a local `http.server` fake on `127.0.0.1` in a thread (a shared helper in
    `tests/support/fake_google.py`, written here, extended in group 6); `tests/support/`.
  - Design: Texts (Google rows), Modules and signatures (storage).
  - Signatures: `class GoogleHttp` with `__init__(self, timeout_seconds: int, max_bytes: int, program: str)`,
    `post_form(self, url: str, fields: Mapping[str, str]) -> HttpReply` and
    `request_json(self, method: str, url: str, token: str, body: Mapping[str, object] | None) -> HttpReply`;
    `@dataclass(frozen=True) class HttpReply` with `status: int`, `body: Mapping[str, object]`;
    `google_error(status: int, body: Mapping[str, object], program: str) -> CalendarError`;
    the kinds of `CalendarError`: `GoogleUnreachableError(timeout_seconds: int, program: str)`,
    `GoogleAnswerError(status: int, reason: str | None, program: str)`,
    `CalendarApiDisabledError()`, `DisconnectRefusedError(status: int | None, reason: str | None, program: str)`,
    `InsecureUrlError(program: str)`, each with the cause and hint of the design's Texts rule 2.
  - Code: `src/tq/storage/google_http.py`, `src/tq/storage/calendar_failures.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_google_http.py tests/product/unit/storage/test_calendar_failures.py -q --tb=line -rf`
- [x] 3.2 `google_oauth` and `google_calendar` (B-215): the token exchange, the revocation (the
  token in the form body through `post_form`, never in the URL; a 400 with `invalid_token` or
  `invalid_grant` is `False`, any other 400 raises the disconnect refusal), the calendar creation
  and the reachability check (404 is `False`, any other failure raises).
  - Tests: `tests/product/unit/storage/test_google_oauth.py` (new),
    `tests/product/unit/storage/test_google_calendar.py` (new).
  - Reuse: `tests/support/fake_google.py`.
  - Design: Texts (Google rows), Modules and signatures (storage).
  - Signatures: `AUTHORIZATION_ENDPOINT`, `TOKEN_ENDPOINT`, `REVOKE_ENDPOINT` (module constants);
    `class GoogleSignIn` with
    `__init__(self, http: GoogleHttp, token_endpoint: str | None = None, revoke_endpoint: str | None = None)`,
    `exchange_code(self, client: OAuthClient, code: str, verifier: str, redirect_uri: str) -> TokenGrant`
    and `revoke(self, token: str) -> bool`;
    `@dataclass(frozen=True) class TokenGrant` with `refresh_token: str`, `access_token: str`;
    `CALENDAR_API = "https://www.googleapis.com/calendar/v3"`;
    `class GoogleCalendar` with `__init__(self, http: GoogleHttp, api: str | None = None)`,
    `create(self, access_token: str, name: str, description: str) -> str` and
    `reachable(self, access_token: str, calendar_id: str) -> bool`.
  - Code: `src/tq/storage/google_oauth.py`, `src/tq/storage/google_calendar.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_google_oauth.py tests/product/unit/storage/test_google_calendar.py -q --tb=line -rf`
- [x] 3.3 The urllib confinement fitness tests (B-215): `urllib.request` and `http.client` are
  imported only in `storage/google_http.py`; after `tq list` and `tq watch --once` none of
  `urllib.request`, `http.client`, `ssl` and `tq.storage.google_*` is loaded; `src/tq` holds no
  `_create_unverified_context`, `CERT_NONE` or `check_hostname = False`.
  - Tests: `tests/shared/unit/test_architecture_rules.py`.
  - Passing before the code (flow.py red --passing): the confinement rule, the import check on
    `src/tq` before `google_http.py` exists.
  - Reuse: the import-confinement tests of `tests/shared/unit/test_architecture_rules.py`.
  - Design: Test strategy (Fitness).
  - Signatures: none.
  - Code: none (test only, in the test engineer's lane).
  - Run: `uv run pytest tests/shared/unit/test_architecture_rules.py -q --tb=line -rf`

## 4. The listener (software engineer)

- [x] 4.1 `calendar_redirect` (B-215): `RedirectListener` bound to `127.0.0.1`, one `select.select`
  call over the socket and the terminal descriptor, the redirect first when both are ready; the
  fixed replies; every ignored request answered with status 400; closed on every path.
  - Tests: `tests/product/unit/storage/test_calendar_redirect.py` (new), on real loopback.
  - Reuse: `tests/support/`; the autouse fixture of 1.3 (it allows loopback).
  - Design: Texts (Browser pages), Modules and signatures (storage).
  - Signatures: `class RedirectListener` with `__init__(self, max_read_bytes: int, timeout_seconds: int, program: str)`,
    `port: int` property,
    `wait(self, state: str, terminal_fd: int | None, seconds: float) -> SignInResult` and
    `close(self) -> None` (a context manager);
    `class RedirectError(CalendarError)` with `__init__(self, reason: str, program: str)`.
  - Code: `src/tq/storage/calendar_redirect.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_calendar_redirect.py -q --tb=line -rf`
- [x] 4.2 The socket confinement fitness tests (B-215): `socket`, `select` and `selectors` imported
  only in `storage/calendar_redirect.py`; no `http.server` or `socketserver` in `src/tq`; after
  `tq list` and `tq watch --once` none of `socket`, `select`, `selectors` is loaded.
  - Tests: `tests/shared/unit/test_architecture_rules.py`.
  - Passing before the code (flow.py red --passing): the no-`http.server` rule.
  - Reuse: the tests of 3.3.
  - Design: Test strategy (Fitness).
  - Signatures: none.
  - Code: none (test only).
  - Run: `uv run pytest tests/shared/unit/test_architecture_rules.py -q --tb=line -rf`

## 5. Service (software engineer)

- [x] 5.1 `calendar_sign_in` (B-215): the wait loop with a fake listener and a fake monotonic
  clock: browser first, paste first, both ready, end of input, an unusable line asked again, the
  time limit.
  - Tests: `tests/product/unit/service/test_calendar_sign_in.py` (new).
  - Reuse: the service test helpers in `tests/support/`.
  - Design: Modules and signatures (service).
  - Signatures: `class SignInWait` with
    `__init__(self, listener: RedirectListener, clock: Callable[[], float], seconds: int)` and
    `wait(self, state: str, terminal_fd: int | None, read_pasted_line: Callable[[], str | None], ask_again: Callable[[], None]) -> SignInResult`.
  - Code: `src/tq/service/calendar_sign_in.py`.
  - Run: `uv run pytest tests/product/unit/service/test_calendar_sign_in.py -q --tb=line -rf`
- [x] 5.2 `calendar_connect` and `calendar_disconnect` (B-215): first connect, reconnect with the
  calendar kept or gone, a client replaced, every refusal leaves the credentials unchanged;
  disconnect revokes first and keeps the client.
  - Tests: `tests/product/unit/service/test_calendar_connect.py` (new),
    `tests/product/unit/service/test_calendar_disconnect.py` (new).
  - Reuse: the fakes of 5.1; `tests/support/`.
  - Design: Modules and signatures (service), Texts.
  - Signatures: `class CalendarConnection` with
    `__init__(self, settings: Settings, store: CredentialsStore, sign_in: GoogleSignIn, calendar: GoogleCalendar, open_listener: Callable[[], RedirectListener], random_text: Callable[[], str], clock: Callable[[], float])`
    and
    `connect(self, client_file: str | None, show_link: Callable[[str], None], terminal_fd: int | None, read_pasted_line: Callable[[], str | None], ask_again: Callable[[], None]) -> ConnectOutcome`;
    `@dataclass(frozen=True) class ConnectOutcome` with `reconnected: bool`, `calendar_created: bool`;
    `calendar_connection(settings: Settings) -> CalendarConnection`;
    `disconnect_calendar(store: CredentialsStore, sign_in: GoogleSignIn) -> DisconnectOutcome`;
    `DisconnectOutcome = Literal["not_connected", "revoked", "already_ended"]`;
    `calendar_disconnection(settings: Settings) -> tuple[CredentialsStore, GoogleSignIn]`.
  - Code: `src/tq/service/calendar_connect.py`, `src/tq/service/calendar_disconnect.py`.
  - Run: `uv run pytest tests/product/unit/service/test_calendar_connect.py tests/product/unit/service/test_calendar_disconnect.py -q --tb=line -rf`
- [x] 5.3 The service's storage boundary-list fitness test (B-215).
  - Tests: `tests/shared/unit/test_architecture_rules.py`.
  - Reuse: the existing boundary-list test of that file.
  - Design: Test strategy (Fitness).
  - Signatures: none.
  - Code: none (test only).
  - Run: `uv run pytest tests/shared/unit/test_architecture_rules.py -q --tb=line -rf`

## 6. Command line and render (software engineer)

- [x] 6.1 `cli/calendar.py`, `render/calendar_text.py` and the wiring (B-215): the scenarios of
  `calendar-connection` (all thirteen requirements), of `program-help` (the command list names
  `calendar`) and of `command-trace` (a calendar command's trace) turn green; the epilog line;
  the `_COMMANDS` entry.
  - Tests: `tests/product/features/calendar_connection.feature` (new),
    `tests/product/features/test_calendar_connection.py` (new), `tests/support/steps_calendar.py`
    (new), `tests/support/fake_google.py` (extended from 3.1), the existing program-help and
    command-trace features: `tests/product/features/test_program_help.py` with
    `program_help.feature`, and `tests/product/features/test_command_trace.py` with
    `command_trace.feature` and its steps in `tests/support/steps_trace.py`,
    `tests/product/e2e/test_calendar_e2e.py` (new: `tq calendar --help`, `tq calendar disconnect`
    when not connected, `tq calendar connect` without a client file),
    `tests/shared/unit/test_architecture_rules.py` (the start-up fitness test:
    `cli/calendar.py` imports its service modules only inside its handler).
  - Reuse: `tests/support/cli_runner.py`, `tests/support/command_run.py`,
    `tests/support/e2e_helpers.py`, `tests/support/configuration.py`;
    `tests/support/steps_purge.py` (the prompt and answer steps); `tests/support/steps_trace.py`
    (the trace steps); the monkeypatching of module attributes in `steps_failures.py` and
    `steps_trace.py`.
  - Design: Texts, Modules and signatures (render and cli), Test strategy.
  - Signatures: `calendar_parser(program: str) -> CommandParser`;
    `calendar_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int`;
    `read_pasted_line(stdin: TextIO, max_read_bytes: int) -> str | None` (one
    `stdin.readline(max_read_bytes)`; a line that reaches the limit is unusable, asked again);
    `terminal_descriptor(stdin: TextIO) -> int | None`; `flush_terminal(stdin: TextIO) -> None`;
    `connect_intro(link: str, program: str) -> list[str]`; `connect_prompt(seconds: int) -> str`;
    `connect_prompt_again(program: str) -> str`; `connect_success(outcome: ConnectOutcome, client_file_given: bool, program: str) -> list[str]`;
    `disconnect_message(outcome: DisconnectOutcome, program: str) -> list[str]`;
    `calendar_hint(hint: CalendarHint, program: str) -> str`. `calendar_command` catches every
    `CalendarError`, appends its hint and raises `CalendarRefusedError` `from None` (the design's
    Texts rule 2).
  - Code: `src/tq/cli/calendar.py`, `src/tq/render/calendar_text.py`, `src/tq/cli/__init__.py`,
    `src/tq/cli/parsers.py`.
  - Run: `uv run pytest tests/product/features/test_calendar_connection.py tests/product/features/test_program_help.py tests/product/features/test_command_trace.py tests/product/e2e/test_calendar_e2e.py tests/shared/unit/test_architecture_rules.py -q --tb=line -rf`

## 7. Docs, rules, records and the deny rules (Lead)

- [x] 7.1 The deny rules in `.claude/settings.json` (B-215): Read, Edit and Bash rules for
  `google-calendar.json*` and `client_secret*.json` (the first with the trailing `*`, so the
  temporary file `google-calendar.json.<16 hex>.tmp` is covered), written as patterns anchored at
  the filesystem root, after the pattern probe (ADR-49 rule 9; the user's answer). The Lead writes
  ADR-49 and the settings. Probe P1 checks the Read, Edit, Grep and Glob tools and Bash, on the
  `.tmp` name too.
- [x] 7.2 `README.md`: the setup section (ADR-47 Must change, ADR-49 README line, security consult
  F-06): run connect in your own WSL terminal, never through Claude Code or `!`; never paste the
  client file or its secret into a chat or an issue; you can delete the download; if lost, add a
  new secret in the console; a project used only by tq, since revoking removes the project's whole
  grant; External, not Internal; a project name of more than four letters; the free-trial billing
  prompt; Testing means a weekly reconnect; the "Google hasn't verified this app" screen and
  Advanced; a Web client fails with `redirect_uri_mismatch`; name the app on the consent screen
  "tq", so it is found under that name at myaccount.google.com/permissions; use a Google Cloud
  project for tq alone, since revoking removes the project's whole grant; Google's own error
  pages (not a test user: "Error 403: access_denied"; a deleted client: `deleted_client`; a Web
  client: `redirect_uri_mismatch`) and that Ctrl-C ends the wait; the data folder holds a secret, do
  not share it whole; the "tq has the sign-in" page and the paste fallback; the package tree lines
  for the 16 new modules; the `config.toml` copies.
- [x] 7.3 Records: ADR-47's dated line; ADR-22 and ADR-10 consequence lines; `drivers.md`, Out of
  scope; `.claude/rules/architecture.md` and `.claude/rules/storage.md`; RK-21, RK-01 and RK-54
  updates; B-223 narrowed to opening the browser.
- [x] 7.4 Safety lines (B-215): a line in `docs/team/profile.md` "Running safely" and in
  `CLAUDE.md` "Safety: the real database": the real data home also holds `google-calendar.json`
  once the user connects; agents never run `tq calendar connect` or `disconnect` (nor `sync`
  later) unless the user asks; the test data home is never connected.
- [x] 7.5 Security probes (B-215): at VERIFY, after BUILD, run P1 (the deny patterns, after the
  settings change), P4 (the listener: `127.0.0.1` only, fixed 400 replies, the port closed after
  Ctrl-C, the code nowhere) and P5 (a FIFO client file) on throwaway data homes in the session
  scratchpad and a fake client file; P2 and P3 ran at PROPOSE.
- [x] 7.6 QA (B-230): at VERIFY, brief the QA engineer to run QA-269 and QA-270 (D-14's fix) with
  the change's QA pass.

## 8. VERIFY round 1 fixes (B-215)

- [x] 8.1 Spec and design (B-215; the Lead's group): the user's answers 1a to 5a in the design's
  Interview; the delta spec's damaged-file exception and scenario, the new prompt and intro texts,
  "the last line of standard error" in the refusals after the prompt; the design's C1 to C12
  decisions.
- [x] 8.2 Tests (B-215): the test-weakness fixes and the new behavior of the round.
  - Tests: `tests/product/unit/storage/test_calendar_credentials.py`,
    `tests/product/unit/storage/test_calendar_client_file.py`,
    `tests/product/unit/storage/test_google_http.py`,
    `tests/product/unit/storage/test_google_oauth.py`,
    `tests/product/unit/storage/test_google_calendar.py`,
    `tests/product/unit/storage/test_calendar_redirect.py`,
    `tests/product/unit/domain/test_calendar_auth.py`,
    `tests/product/unit/service/test_calendar_connect.py`,
    `tests/product/features/calendar_connection.feature` with `tests/support/steps_calendar.py`,
    `tests/product/features/command_trace.feature` with `tests/support/steps_trace.py`,
    `tests/product/features/program_help.feature`, `tests/shared/unit/test_architecture_rules.py`,
    and the test of `calendar_command` and `read_pasted_line`.
    The items:
    - the replace failure test expects `CredentialsFileError` with the text ending
      `cannot be written: <strerror(EIO)>.` (code review F-03);
    - `calendar_command(["connect"], ...)` with a terminal-like stdin calls `tcflush` once after a
      success and once after a refusal (F-04);
    - `read_pasted_line`'s bound: a longer line gives its first `limit` characters; `None` at the
      end; a line of exactly the limit; and C10's drop of the rest of the line (F-05);
    - revoke: 401 with a reason gives the refused text with HTTP 401; 503 gives "answered with an
      error (HTTP 503)"; no network gives "could not be reached" (F-06, C3);
    - `create_calendar` with `200 {}` is refused (C4); the listener is closed before the exchange
      (C5); `sign_in_minutes` (C6); the listener refusal text (C7); the help description (C8); the
      errno-less `OSError` text (C9);
    - a timed-out connect is traced with `kind` `SignInTimeoutError` (C1);
    - the start-up check also keeps `termios` off `tq list` and `tq watch --once` (C2);
    - only `storage/google_http.py` imports `ssl`, and no module imports `urllib.request`
      (architecture F-04);
    - the program-name test also covers the configured `calendar_credentials_file` name; the
      urllib test's docstring cites ADR-47 rule 2, not rule 8;
    - the readability fixes: the listener-open helper as a named function with the type-ignore's
      reason (F-10); `http.client` wording in test_google_http.py's docstrings (F-11);
    - 1a: the scenario "Connect with a client file replaces a damaged credentials file" as a
      behavior test, and a service unit test (a damaged file plus a client file gives a fresh
      file; a damaged file without one is refused; an unsafe file with a client file is
      refused);
    - 2a, 3a, 4a: the steps and scenarios follow the new spec text.
  - Reuse: the fakes and steps of groups 5 and 6; `tests/support/fake_google.py`.
  - Design: Texts, Modules and signatures, Test strategy.
  - Signatures: none new beyond those of 8.3.
  - Code: none (tests only).
  - Run: `uv run pytest tests/product tests/shared -q --tb=line -rf`
- [x] 8.3 Code (B-215): C1 to C12 of the design.
  - Tests: those of 8.2.
  - Design: Texts (rule 2, the disconnect refusals, the bind row), Modules and signatures.
  - Signatures: `CalendarError.add_hint(self, sentence: str) -> None` (`CalendarRefusedError`
    removed); `sign_in_minutes(seconds: int) -> str`;
    `SHORT_CODE = re.compile(r"[A-Za-z_]{1,40}")`; `class CredentialsDamagedError(CredentialsFileError)`;
    `DisconnectRefusedError(status: int | None, reason: str | None, program: str)` with the three
    causes of the design; `RedirectError(reason: str, program: str)` with hint `again`;
    `read_pasted_line(stdin: TextIO, max_read_bytes: int) -> str | None` (drops the rest of an
    over-long line).
  - Code: `src/tq/domain/calendar_errors.py`, `src/tq/domain/calendar_auth.py`,
    `src/tq/cli/calendar.py` (C1, C2, C10), `src/tq/cli/parsers.py` (C8),
    `src/tq/render/calendar_text.py` (the intro and the prompt),
    `src/tq/service/calendar_connect.py` (C5, C12), `src/tq/storage/calendar_failures.py` (C3),
    `src/tq/storage/google_oauth.py` (C3), `src/tq/storage/google_calendar.py` (C4),
    `src/tq/storage/calendar_redirect.py` (C7), `src/tq/storage/calendar_client_file.py` (C9),
    `src/tq/storage/calendar_credentials.py` (C9, C11, C12).
  - Run: `uv run pytest tests/product tests/shared -q --tb=line -rf`
