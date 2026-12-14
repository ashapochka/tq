# ADR-47 Google Calendar: a one-way push into a calendar tq creates, through the Calendar REST API on urllib, authorized by OAuth for installed apps with PKCE and a pasted redirect address, the refresh token in an owner-only file in tq's data folder
- status: accepted
- date: 2026-12-14
- origin: investigate-google-calendar

## Context

- **The question.** How does tq put the user's tasks into their Google Calendar, and what is the end-to-end architecture? The user asked on 2026-12-08 (B-166) and gave it priority at the grooming of 2026-12-13. It is tq's first network access and its first secret. B-215 (connect-google-calendar) builds on this record.
- **The user's choices** (investigate-google-calendar's interview, 2026-12-14; each marked `[user: Nx]` where the decision applies it):
  - 1a, the direction: a one-way push into a calendar tq creates (not b, calendar events shown in tq; not c, two-way sync);
  - 2a, date-only tasks: pushed as their stored 09:00 events (not all-day events, not left out);
  - 3a, the OAuth client: the user's own Desktop client, set In production (not left in Testing);
  - 4a, events the user adds to tq's calendar: left alone (not deleted);
  - 5a, the setup spike ran before this record was accepted;
  - 6a, a deny rule for the credentials file comes with connect-google-calendar.
- **Security review** (`docs/reviews/security/2026-12-14-investigate-google-calendar.md`, focused, no blocker): its F-02 and F-05 to F-07 are in rules 2 and 4 below, and F-08 is a line of Must change; its probe P1 found that gitleaks' default rules miss a Google refresh token, so investigate-google-calendar added Google's two shapes to both secret gates before the spike.
- **Drivers served**, most important first:
  - private by default (RK-21, RK-41; QS-17);
  - data safety (QS-01, QS-02);
  - readable for the reviewer (QS-03);
  - predictable behaviour (QS-04);
  - testable without the machine (QS-05);
  - fast start (QS-06).

  Constraints:
  - standard library only (ADR-01);
  - Python 3.13;
  - WSL, one user, one machine;
  - 200-line modules.

  Left out: reaches the user on time (QS-08). The calendar is a second view of the tasks, not a reminder channel, so reminders on events are out of reach.
- **Out of scope as written.** drivers.md lists "any network service" as out of scope. On the drivers as written, keeping the current choice scores 125 of 145 and the best integration 118 (the stack evaluation's F-01). The integration rests on the user's request. This record lifts that line for one outbound use and adds the need as a driver.
- **Facts.** Sources are the stack evaluation's [G1]-[G9], [L1]-[L2], [M1]-[M2], [P1]-[P3] and the expert's [1]-[13], all accessed 2026-12-14 and listed in investigate-google-calendar's `research/stack-report.md` and `research/expert-report.md` (kept in its archived change folder, with the architect's diagrams in `research/architect-report.md`).
  - Google's device flow allows no Calendar scope [G2].
  - Out-of-band copy and custom URI schemes are no longer supported. The loopback redirect is recommended, and PKCE is "always" used [G1].
  - Desktop clients are public, and their secret "is obviously not treated as a secret" [G1, G3].
  - Testing-status clients get refresh tokens that expire in 7 days. Tokens unused for 6 months are revoked, and each account keeps at most 100 per client [G3].
  - `calendar.app.created` reaches only calendars the app created, and allows `calendars.insert` and `events.insert` [G4, G6, G7].
  - Event IDs supplied by the client are base32hex, 5 to 1024 characters. Google does not guarantee to catch ID collisions on insert [G7].
  - The Google client libraries need five dependencies and are in maintenance mode [L1, L2].
  - `webbrowser` has no WSL handling [P2].
  - Todoist, gcalcli, syncall and org-gcal: a dedicated calendar, one-way or conflict rules, and each user brings their own client [1]-[6].
- **The code today.**
  - A date-only due (`--due fri`) is stored as 09:00 local time, and nothing records that no time was given: the tasks table has only `due_utc` (a probe on a throwaway database, 2026-12-14; `domain/due/resolve.py`).
  - `cli/__init__.py:21-28` imports every command's cli module at start-up.
  - `storage/failures.py` is at 195/200 lines, `cli/parsers.py` at 196/200, `domain/errors.py` at 180/200.
- **Checked by the spike** (2026-12-14, the user's console and terminal; investigate-google-calendar's design, "Spike results"):
  - `calendar.app.created` is listed as a non-sensitive scope, and the token endpoint grants exactly it.
  - An Internal app refuses a personal Gmail account (`Error 403: org_internal`): only External serves one.
  - In Testing, with the owner as a test user, no unverified-app screen blocks the sign-in, and the paste flow with PKCE and `state` works.
  - A client-chosen event ID inserted twice gives 409 `duplicate`. A deleted event stays, with status `cancelled`, and its ID cannot be inserted again (409 `duplicate`); updating it with status `confirmed` brings it back (200).
  - Listing with `showDeleted=true` and a private extended property finds tq's events, the cancelled ones included.
  - The client secret starts with `GOCSPX-` and the refresh token with `1//`.
  - A project name needs more than four letters, and creating a project asks for billing details for Google's free trial, which the console says does not charge the card.
- **Still unverified:**
  - The 7-day expiry of a Testing client's refresh token: documented [G3], not shown by the console, not observed.
  - Whether the owner can publish the app In production, and what the unverified-app screen then shows them.

## Decision

1. **Direction: a one-way push** of tq's open tasks that have a due time, into one secondary calendar that tq creates, named after the command. tq is the source of truth. An edit made in Google to a tq event is overwritten at the next sync. The connect text and the README say so. `[user: 1a]`
2. **Access: the Calendar REST API v3 over HTTPS, called with `urllib.request`.**
   - JSON bodies.
   - The access token goes in an `Authorization: Bearer` header, never in a URL.
   - Every request has `calendar_timeout_seconds`.
   - Only `storage/google_http.py` imports `urllib.request` or `http.client`.
   - Its opener refuses every redirect (3xx), since urllib would copy the `Authorization` header to the new host, and it keeps the default verified TLS context, never an unverified one or `check_hostname=False` (security review F-05).
   - The production endpoint constants are `https://` URLs; only tests pass `http://127.0.0.1` ones.
3. **Authorization: OAuth 2.0 for installed apps.**
   - PKCE uses S256 and a verifier of 43 to 128 characters. A random `state` is checked.
   - The scope is `calendar.app.created` only.
   - The redirect URI is `http://127.0.0.1:<random port>`. Nothing listens there. The user pastes the address the browser lands on, read with `input()`, never taken from an argument.
   - tq prints the sign-in link and opens no browser.
   - The verifier, state, code and access token live only in memory.
   - The user creates their own Desktop OAuth client, user type External (Internal refuses a personal Gmail account), and sets it In production `[user: 3a]`. The user keeps theirs in Testing for now (their choice during the spike): its refresh token is then expected to end every 7 days, and `sync` refuses with the line that names `tq calendar connect` (rule 7) until the user publishes the app.
4. **The secret: one owner-only JSON file in tq's data folder**, `$XDG_DATA_HOME/tq/google-calendar.json` (ADR-10; refused under `/mnt`).
   - It holds the client ID, the client secret, the refresh token and the calendar ID.
   - JSON, because tq both writes and reads it with the standard library.
   - It is created with `os.open(..., O_CREAT | O_EXCL, 0o600)` and replaced atomically.
   - It is opened with `O_RDONLY | O_NOFOLLOW`, and the owner and mode checks run with `os.fstat` on the open descriptor, so no symlink and no race between a check and the open (security review F-06). It is refused when `st_mode & 0o077` is set or the user does not own it (as ADR-27 Part C).
   - No token, code, verifier, client secret or request body appears in output, errors, tracebacks or logs. Storage raises its errors `from None` and never puts a URL or body in a message.
   - The data folder now holds a secret: the README says not to share the folder whole, as a bug report might (F-06).
   - `disconnect` revokes the token first. When the revocation fails (offline, for example), it keeps the file and exits 1 with one line naming Google's manual revoke page; it deletes the file only after a revocation succeeds. It leaves the calendar in Google and says that the task titles stay there until the user deletes it (F-07).
   - Only the user's own data home is connected: the test data home and throwaway ones are never connected, and agents never run `tq calendar connect`, `sync` or `disconnect` unless the user asks, as for the real database (F-02).
   - A Read and Edit deny rule for `**/google-calendar.json`, and a Bash deny for commands that name the file, come with connect-google-calendar `[user: 6a]` (F-02). They limit those tools only; a command that reads the file some other way is not covered, which is why the rule above keeps agents away from the commands.
5. **What a sync sends.**
   - One event per active task (not done, not in the bin) that has a due time, overdue ones included.
   - The event ID is `"tq" + f"{task_id:05d}"`.
   - The title is the task's title.
   - Start is the due time in UTC; end is start plus `calendar_event_minutes`.
   - A private extended property, `tq_task = <id>`, marks the event as tq's.
   - A date-only task goes as its stored 09:00 timed event, like any other. `[user: 2a]`
   - Nothing else about a task leaves the machine.
6. **How a sync reconciles (stateless).**
   - Each run refreshes the access token once.
   - It lists the calendar's events that carry the property, with `showDeleted=true`.
   - Pure `domain` code compares them with the wanted events:
     - insert the missing;
     - update a wanted one that differs, or that is `cancelled`, back to `confirmed`;
     - delete a tq event that is not `cancelled` and whose task is no longer active or has no due time.
   - Events without tq's property are left alone. `[user: 4a]`
   - A rerun changes nothing. An interrupted run is put right by the next.
   - Lifecycle results: add and dup add an event; reschedule moves it; `--due none`, done and rm remove it; undo and restore bring it back; purge removes nothing more.
7. **When it runs and how it fails.**
   - Only by `tq calendar sync`. Never inside another command, and never on the `watch --once` path.
   - It opens the task database as an ordinary command does, reads only, and never writes to it.
   - Each of these gives one line naming the next step and exit 1, with the task data unchanged:
     - no credentials file;
     - a refused refresh token (`invalid_grant`);
     - a missing calendar (404);
     - no network or a timeout;
     - any other Google error.
8. **Configuration.**
   - `calendar_event_minutes` (30) and `calendar_timeout_seconds` (10) join `src/tq/config.toml` and `Settings` (ADR-22 rule 5).
   - Google's endpoint URLs are code constants of their storage modules (as ADR-14 rule 11 treats the toast's program name). Constructors take them, so tests pass a local fake.
9. **Layers and the prompt path.**
   - `cli/calendar.py` holds the parser, the prompts and the texts (ADR-25), and imports its service modules only inside its handler.
   - `service/calendar_connect.py` and `service/calendar_sync.py` hold the steps. They take their HTTP object and their random source through their constructors.
   - `domain/calendar_events.py` (event IDs, the plan) and `domain/calendar_auth.py` (the authorization URL, reading the pasted address) are pure.
   - `storage/calendar_credentials.py`, `google_http.py`, `google_oauth.py`, `google_calendar.py` and `calendar_failures.py` touch the file and the network.
   - No `Protocol` or ABC: the behaviour tests use a hand-written fake.
10. **Room.**
    - Network and Google failures are a new module, never `storage/failures.py` (RK-18).
    - If registering the command touches `cli/parsers.py`, its split comes first (RK-19).

Out of reach:
- two-way sync (direction c) and reading the user's other calendars (direction b);
- all-day events;
- event length per task;
- reminders on events;
- choosing a calendar;
- several accounts;
- a loopback listener;
- opening the browser automatically;
- sync from cron or inside other commands.

## Options considered

The scores come from the stack evaluation, 1 to 5 (total = sum of score × weight). Weights: need ×5, private ×5, readable ×5, predictable ×4, testable ×4, fast ×3, setup ×3; maximum 145.

| Question | Option | Score | Why not, or why chosen |
|---|---|---|---|
| Access | Keep current: no integration | 125 | Fails B-166, the user's request. It wins only on the drivers as written, which this record amends |
| Access | **REST v3 on urllib** | **118** | Chosen. Standard library only, idempotent through event IDs |
| Access | Google client libraries | 106, fails ADR-01 | Five dependencies, maintenance mode [L1, L2] |
| Access | Secret iCal address | 89 | Read-only (direction b only); one URL exposes the whole calendar [G8] |
| Access | CalDAV | 89 | Still OAuth and a Cloud project [G9], plus XML and iCalendar both ways |
| Direction [user 1a] | **a: one-way push into a tq calendar** | | Chosen: no conflicts, tq stays the source of truth (expert [1]) |
| Direction [user 1a] | b: show calendar events in tq | | A different feature; the iCal address works like a password [8] |
| Direction [user 1a] | c: two-way sync | | Conflict rules and duplicates across machines [3, 6]; against one user, one source |
| Authorization (max 105) | **Loopback redirect, address pasted** | **94** | Chosen. No socket, works in any WSL networking mode |
| Authorization | Loopback listener (`http.server`) | 87 | 60 to 100 more lines; WSL forwarding can fail [W1]; `log_message` would print the code |
| Authorization | Listener with paste as fallback | 86 | Two code paths |
| Authorization | Device flow; out-of-band copy | excluded | No Calendar scope [G2]; removed by Google [G1] |
| Client [user 3a] | **The user's own Desktop client, In production** | | Chosen. Where gcalcli, syncall and org-gcal ended up [2, 4, 6] |
| Client [user 3a] | The user's own client left in Testing | | The refresh token ends every 7 days [G3]; the user's own choice for now, so a weekly `connect` is expected |
| Client | The user's own client, user type Internal | | Refuses a personal Gmail account at sign-in, `org_internal` (the spike) |
| Client [user 3a] | A client shipped with tq | | Needs Google verification; unverified apps are capped at 100 users [11] |
| Scope | **`calendar.app.created`** | | Chosen. Reaches only tq's calendar, even with a leaked token |
| Scope | `calendar.events.owned`, `calendar.events` | | Reach every calendar: too broad for a push |
| Secret (max 70) | **Owner-only file in the data folder** | **65** | Chosen. The fixtures already pin `XDG_DATA_HOME` |
| Secret | Owner-only file under `$XDG_CONFIG_HOME/tq/` | 56 | A new environment read and a second variable the fixtures must pin |
| Secret | A table in `tq.db` | 50 | The database is not 0600 and gets copied into bug reports |
| Secret | Environment variable | 51 | Every child process inherits it (ADR-27) |
| Secret | Windows Credential Manager via PowerShell | 43 | 0.3 s a launch, a second launch site, too clever |
| Sync state | **Stateless reconcile: list tq's events, plan in domain, IDs from task IDs** | | Chosen. No migration, `tq.db` only read, so a sync cannot harm tasks (QS-01) |
| Sync state | A task-to-event mapping table in `tq.db` | | A migration (ADR-06), writes from a sync, and a mapping that drifts when Google changes the events |
| Sync state | Random event IDs, matched by title | | Duplicates after an interrupted run; titles are not unique |
| Calendar ID home | **In the credentials file** | | Chosen. One file holds everything a sync needs, and the calendar ID goes with the token that can reach it |
| Calendar ID home | Found by name in the calendar list | | Unverified under `calendar.app.created`; a renamed calendar is lost |
| Date-only [user 2a] | **Pushed as the stored 09:00 timed event** | | Chosen. tq has no date-only concept |
| Date-only [user 2a] | Not pushed | | Nothing records that no time was given, so tq cannot tell which tasks to skip |
| Date-only [user 2a] | All-day events | | Needs a new stored fact ("no time given"), a migration and domain rules |
| Others' events [user 4a] | **Leave events tq did not create** | | Chosen. Recognized by tq's private property; Todoist does the same [1] |
| Others' events [user 4a] | Delete every event without an open task (expert's suggestion) | | Simpler rule, but deletes what the user typed into that calendar |
| Opening the browser | **Print the link** | | Chosen. Nothing to launch; `webbrowser` is unpredictable under WSL [P2] |
| Opening the browser | `powershell.exe Start-Process` through `desktop.py` | | A later option (about 0.3 s, ADR-14 rule 8) |
| Testing | **An HTTP object passed in (fake) plus a local `http.server` fake for the wrapper** | | Chosen. Offline and deterministic |
| Testing | Monkeypatching urllib; recorded responses | | Coupled to call details; recordings could carry secrets |

Sensitivity and trade-off points:
- **S-1.** QS-06 depends on `cli/calendar.py` importing nothing that loads `urllib.request` or `ssl` at start-up (rule 9; fitness test).
- **S-2.** Privacy depends on the scope's narrowness and on the file mode check (rules 3 and 4).
- **T-1.** Private (QS-17, RK-21) against setup effort: the user's own client and In production cost one-time setup and maybe the unverified screen, in exchange for a token that reaches only tq's calendar. The design leans toward privacy.
- **T-2.** QS-03 against user effort: pasting the address saves 60 to 100 lines and a socket, at the cost of one manual step. The design leans toward readability; the listener is deferred.
- **T-3.** QS-01 against fidelity: a stateless reconcile keeps `tq.db` untouched, at the cost of one listing per sync and of losing edits made in Google (rule 1).

Non-risks:
- **N-1.** WSL networking: every connection is outbound, so NAT or mirrored mode does not matter.
- **N-2.** QS-05: no test reaches Google; the fixtures already pin `XDG_DATA_HOME`, and an autouse fixture refuses any non-loopback connection during the suite (Must change; security review F-08), so the intent is enforced rather than hoped for.

## Consequences

**Easier:**
- One mechanism (JSON over HTTPS) with no dependency.
- Reruns are safe.
- A leaked token exposes only tq's calendar.

**Harder:**
- One-time setup in the Google Cloud console. The README gets a setup section.
- A revoked token, one unused for six months, or one pushed out by the 100-token limit needs `connect` again.
- Edits made in Google to tq's events are lost.
- Task titles leave the machine for the first time.
- Six to eight new modules, about 650 lines (the stack evaluation's estimate).

**Changed with this record** (investigate-google-calendar):
- `docs/architecture/drivers.md`:
  - "any network service" lifted for this one outbound use;
  - the quality attribute "Shows tasks in the user's calendar" (B-166);
  - QS-18: a sync with no network or a refused token exits 1 with one line and leaves the task database unchanged;
  - QS-19: no token, code or client secret appears in any output, error or traceback.
- RK-21 names this record; RK-54, RK-55 and RK-56 are new.
- The secret gates know Google's shapes, from Google's documented public prefixes, never from a real value: `tests/shared/unit/test_no_secrets.py` (`GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`) and the rules `google-oauth-client-secret` and `google-refresh-token` that `scripts/secret_scan.py` adds beside gitleaks' default ones; `.gitignore` holds `client_secret*.json` and `google-calendar.json` (security review F-03).

**Must change with connect-google-calendar** (B-215):
- ADR-22: a consequence line. Two new kinds of external read (the network and the credentials file) happen in storage only, and rule 5's list gains `calendar_event_minutes` and `calendar_timeout_seconds`.
- ADR-10: a consequence line. The data folder also holds `google-calendar.json`.
- `.claude/rules/storage.md` and `.claude/rules/architecture.md`:
  - only `storage/google_http.py` imports `urllib.request` or `http.client`;
  - storage's boundary list gains the new classes.
- RK-21: the credentials file and its checks, once they exist.
- RK-01: the new start-up import check.
- An autouse fixture in the shared test `conftest.py` that refuses any `socket.connect` to a non-loopback address during the suite, with a fitness test showing that it fires (security review F-08).
- Fitness tests in `tests/shared/unit/test_architecture_rules.py`:
  - after `tq watch --once` and `tq list`, none of `urllib.request`, `http.client`, `ssl` or `tq.storage.google_*` / `calendar_*` is loaded;
  - the urllib import is confined to one module;
  - the boundary list.
- Storage and behaviour tests:
  - the file is refused with group or other bits set or another owner;
  - no secret appears in output or a traceback;
  - an offline sync changes nothing;
  - a rerun makes no request beyond the listing;
  - a cancelled event is restored, not inserted again.
- The README: the setup steps, what is sent, that tq overwrites edits, and that the data folder now holds a secret.
- The user's choice (a settings change, answer 6a): the deny rules of rule 4.
- 2026-12-14 (connect-google-calendar, ADR-49): rule 3's redirect bullet ("Nothing listens there") is replaced by a one-request loopback listener raced against the pasted address; rule 4's first bullet (the file's contents), its `disconnect` bullet (the file is rewritten without the token, not deleted) and its deny bullet (anchored patterns) are amended; rule 9's module lists are amended; rule 2's access mechanism (`http.client`, not `urllib.request`) is amended; Out of reach's "a loopback listener", T-2, N-1 and the Deferred row for B-223 are amended. ADR-49 states the new wording; the other rules stand.

**The spike** (investigate-google-calendar, design D2; the user's console and terminal, a throwaway script in the session scratchpad, never committed, results from an allow-list only):

its facts are under Context, "Checked by the spike"; it confirmed the stateless reconcile of rules 5 and 6 (a deleted ID stays taken and is brought back by an update) and left two points unverified (Context, "Still unverified"). connect-google-calendar is re-estimated on them.

**Deferred:**

| Item | Trigger |
|---|---|
| "Personal mode" route [G5] | The unverified screen blocks the owner |
| All-day events | The user asks for them (B-221) |
| Direction b | The user wants their meetings shown in tq (B-222) |
| A smoother connect (listener, opening the browser) | The paste step proves confusing, or the user asks (B-223) |

- 2026-12-14: the calendar commands are traced like every command when `TQ_TRACE` asks (ADR-48): their crashes and refusals reach the trace from their first day, so a message or frame there must hold no token, code or secret (QS-19's measure scans the trace too; RK-57). HTTP detail lines are deferred to sync-google-calendar (B-224) (add-agent-logging).
