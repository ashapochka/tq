# Proposal

## Why

B-215 (first half). The user wants their tasks in their Google calendar (ADR-47). This change
builds the connection only: `tq calendar connect` signs in and makes an empty calendar named
`tq`; `tq calendar disconnect` revokes the sign-in. Nothing is pushed; the push is B-224
(`sync-google-calendar`). Connect is also reconnect. ADR-49 (proposed) amends ADR-47's rules 3, 4
and 9: a one-request listener on `127.0.0.1` receives the redirect, raced against a pasted
address. B-230 rides on this change: QA verifies D-14's fix (QA-269, QA-270) in this change's QA
pass; no code.

## What Changes

- **calendar-connection (new):** `tq calendar connect [--client-file PATH]` prints a link, waits
  up to 5 minutes for the browser's redirect or a pasted address (whichever comes first), then
  creates the calendar `tq`; `tq calendar disconnect` revokes the refresh token and keeps the
  client. Refusals are one `tq: ` line in tq's own words, exit 1, nothing saved.
- **The client file:** the first connect needs `--client-file <path>` (the JSON downloaded from
  the Google Cloud console); only the client ID and secret are copied, the path is never kept,
  printed or traced.
- **The credentials file** (`google-calendar.json` in the data folder, mode 600) holds the client,
  and while connected the refresh token and the calendar ID.
- **program-help:** the command list names `calendar`; `tq calendar --help` lists the two
  subcommands.
- **command-trace:** a calendar command's trace holds no secret, no client file path and no
  Google text (settles B-215's "what a calendar error may put in the trace", RK-57).
- **Settings:** `[tuning]` gains `calendar_timeout_seconds = 10`, `calendar_sign_in_seconds = 300`
  and `calendar_max_read_bytes = 65536`.
- **Lead's group:** the deny rules for `google-calendar.json` and `client_secret*.json` in
  `.claude/settings.json` after a pattern probe, and the README setup section.

## Assumptions

The Lead's choices, not asked:

- A reconnect leaves the old refresh token at Google: Google's revocation removes the project's
  whole grant, so revoking around the new sign-in could kill the new token (security consult F-08).
- A pasted address whose `state` differs is refused (exit 1). A request at the listener whose
  `state` differs is answered with the "not this sign-in" page and ignored, since any local
  program can reach the port.
- A pasted line that is neither a sign-in address nor a refusal address (no `code`, no `error`) is
  asked for again.
- Calendar errors' messages are tq's own words. They may name the HTTP status and Google's short
  error code (`invalid_grant`, `access_denied`, `accessNotConfigured`), never Google's description
  text, a URL, the client file's path, a token, a code, a verifier or a secret. Storage raises
  them `from None`, so the trace's `cause` stays empty (RK-57, QS-19).
- A revocation answered with status 400 counts as "the sign-in had already ended" (no documented
  error code was found); this is a risk to verify at the user's first real disconnect.

## Non-goals

- Pushing tasks (B-224, `sync-google-calendar`); `calendar_event_minutes` waits for it.
- Opening the browser (B-223, narrowed to this half); a paste-only fallback when the bind fails.
- Revoking an old token at reconnect; deleting the calendar at disconnect; a listener that serves
  more than one sign-in; an IPv6 or non-loopback bind.

## Capabilities

### New Capabilities

- `calendar-connection`: connect, reconnect and disconnect (13 requirements, 42 scenarios).

### Modified Capabilities

- `program-help`: one ADDED requirement (3 scenarios).
- `command-trace`: one ADDED requirement (4 scenarios).

## Impact

- Backlog: B-215, B-230 (B-230 is QA only: QA-269 and QA-270 run in this change's QA pass).
  Related, not completed: B-223 (narrowed to opening the browser), B-224 (sync), RK-57.
- Governing records: ADR-47 and ADR-49 (proposed; amends ADR-47 rules 3, 4 and 9); security
  consult findings F-01 to F-08 (ADR-49 rules 5, 7 and 9).
- Code: new `src/tq/cli/calendar.py`, `src/tq/render/calendar_text.py`,
  `src/tq/service/calendar_connect.py`, `calendar_sign_in.py`, `calendar_disconnect.py`,
  `src/tq/domain/calendar_auth.py`, `calendar_client.py`, `calendar_errors.py`,
  `src/tq/storage/calendar_credentials.py`, `calendar_client_file.py`, `calendar_redirect.py`,
  `calendar_random.py`, `google_http.py`, `google_oauth.py`, `google_calendar.py`,
  `calendar_failures.py`; changed `src/tq/cli/__init__.py`, `src/tq/cli/parsers.py`,
  `src/tq/domain/settings.py`, `src/tq/storage/configuration.py`, `src/tq/config.toml`.
- Specs and tests: the three delta specs; `tests/product/features/calendar_connection.feature`
  with `test_calendar_connection.py`, `tests/support/steps_calendar.py` and
  `tests/support/fake_google.py`; unit tests per layer; end-to-end tests; fitness tests in
  `tests/shared/unit/test_architecture_rules.py`; an autouse socket fixture in `tests/conftest.py`.
- Docs and records (Lead): README setup section and package tree; ADR-47's dated line; ADR-22 and
  ADR-10 consequence lines; `docs/architecture/drivers.md` (Out of scope);
  `.claude/rules/architecture.md` and `.claude/rules/storage.md`; RK-21, RK-01, RK-54; B-223.
- Users see: a new command `tq calendar`; nothing else changes. `tq list` and `tq watch --once`
  load no network or socket module.
- Risks: see the design ("Risks").
