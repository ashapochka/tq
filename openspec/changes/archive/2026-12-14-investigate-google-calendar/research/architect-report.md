Mode: decide. Scope: investigate-google-calendar (B-166), how tq connects to Google Calendar and how that works end to end. Draft: ADR-47. Method skills read: architecture-design, architecture-evaluation.

# Does it need anything hosted in Google Cloud?

**No.** Nothing is deployed, hosted or run in Google Cloud, and it costs nothing. Here is what lives where:

- **On your machine, in WSL.** tq does all the work. It is still one Python program on the standard library. It gains one command group, `tq calendar connect | sync | disconnect`, and one new file in its data folder, `~/.local/share/tq/google-calendar.json`. Only you can read that file (mode 0600). It holds three things:
  - your app's client ID and client secret (both explained below);
  - a long-lived **refresh token**. This is Google's "this user allowed tq" pass. tq trades it at each sync for a short-lived **access token**, which works for about an hour and is never written to disk;
  - the ID of the calendar tq created.

  `tq.db` stays as it is: no new table and no new column.
- **In your Windows browser.** You use it once, during `connect`. tq prints a Google sign-in link and you open it. You sign in to Google and click "Allow". Google then sends the browser to an address like `http://127.0.0.1:53817/?code=...&state=...`. Nothing listens at that address, so the browser shows "This site can't be reached". That is expected. What matters is the address itself, which holds a one-time **authorization code**. You copy it from the address bar and paste it into tq. The code works once, expires within minutes, and is useless without a secret tq kept in memory (PKCE, below). So it does little harm in your browser history.
- **In Google's services**, all run by Google:
  - **The sign-in service** (`accounts.google.com`, and `oauth2.googleapis.com` for tokens) shows the consent page and hands out the tokens.
  - **The Calendar API** (`www.googleapis.com/calendar/v3`) is the web address tq calls over HTTPS to create its calendar and to add, move and remove events.

  tq only calls these. It runs nothing there.
- **A "Google Cloud project".** It is a free registration entry in Google's web console, a bit like a folder with your name on it. It records three things:
  - that the Calendar API is switched on for your app;
  - the consent screen: the app name and support email Google shows on the "Allow" page;
  - your OAuth client (next point).

  It has no server, virtual machine, storage or running code. Calling the Calendar API is free of charge. The usage limits are far above what one person's sync uses. Expected but not verified from today's sources: the spike checks that no billing account is asked for.
- **A "Desktop OAuth client".** It is an entry in that project, an ID card for "the program tq on my computer". Google gives you two strings, a client ID and a client secret. For desktop programs Google itself says the secret cannot stay secret and is "obviously not treated as a secret". tq still keeps it in the owner-only file, because this repository is public. It is not a program, a server or a running service. It is called "Desktop" because the program runs on your desktop, and so it must use the 127.0.0.1 redirect above.
- **Why you make your own client instead of tq shipping one.** A shared client would need Google's app review. Tools that skipped it hit a cap of 100 users (gcalcli, syncall and org-gcal all ended up asking users to bring their own client).
- **Two setup traps:**
  - A client left in **Testing** gets refresh tokens that expire after 7 days, so you would reconnect every week. That is why the draft says to set it **In production**.
  - In production, Google may show a "Google hasn't verified this app" screen on your own sign-in. You pass it with Advanced, then "Go to tq". Whether it appears depends on whether `calendar.app.created` counts as a "sensitive" scope, which the research could not confirm. One forum report says "Publish app" stayed greyed out for a single-owner desktop tool. The spike settles both.

**What leaves your machine:** the title and due time of each open task that has a due time, as an event in a calendar named "tq". Nothing else does. With the scope `calendar.app.created`, tq, and anyone who stole its token, can see and change only calendars tq created. Your other calendars stay out of reach.

# 1. Context and container view (C4 levels 1 and 2)

```
                               +------------+
                               |  The user  |
                               +-----+------+
         (a) types `tq calendar ...` |  (b) opens the sign-in link, clicks Allow,
             pastes the address      |      copies the address the browser lands on
                                     v
+============================ the user's Windows PC ============================================+
|                                                                                              |
|  WSL (Linux)                                             Windows                             |
|  +--------------------------------------------------+    +--------------------------------+  |
|  | tq  (Python, standard library only)              |    | Web browser                    |  |
|  |                                                  |    |  1. opens the sign-in link     |  |
|  |  cli/calendar.py      prints link, reads paste   |    |  2. lands on                   |  |
|  |  service/calendar*.py the steps of connect/sync  |    |   http://127.0.0.1:PORT/?code= |  |
|  |  domain/calendar*.py  event IDs, sync plan, PKCE |    |   (nothing listens there; the  |  |
|  |  storage/                                        |    |    address is the point)       |  |
|  |    calendar_credentials.py -- token file I/O     |    +---------------+----------------+  |
|  |    google_http.py, google_oauth.py,              |                    |                   |
|  |    google_calendar.py ------ HTTPS calls         |                    |                   |
|  |    task_store.py etc. ------ tq.db (read only)   |                    |                   |
|  +-----+-----------------+------------------+-------+                    |                   |
|        |                 |                  |                            |                   |
|        v                 v                  |                            |                   |
|  ~/.local/share/tq/  ~/.local/share/tq/     |                            |                   |
|  tq.db               google-calendar.json   |                            |                   |
|  (tasks, unchanged)  0600: client ID+secret,|                            |                   |
|                      refresh token, cal. ID |                            |                   |
+=============================================|============================|===================+
                                              | HTTPS, outbound only       | HTTPS
                       (c) code + PKCE verifier -> tokens                  | (d) sign-in, consent;
                       (e) refresh token -> access token (1 h)             |     redirect carries
                       (f) Bearer access token + events (title, due time)  |     the code
                                              v                            v
+=================================== Google (run by Google) ===================================+
|  +---------------------------+   +-----------------------------+   +-----------------------+ |
|  | Sign-in service           |   | Calendar API v3             |   | Cloud project (a      | |
|  | accounts.google.com       |   | www.googleapis.com/         |   | registration, nothing | |
|  | oauth2.googleapis.com     |   |   calendar/v3               |   | runs): Calendar API   | |
|  | consent page, codes,      |   | the "tq" calendar and its   |   | on, consent screen,   | |
|  | refresh and access tokens |   | events                      |   | your Desktop client   | |
|  +-------------+-------------+   +-----------------------------+   +-----------+-----------+ |
|                |  checks client ID, redirect form and scope against  <---------+             |
+================|=============================================================================+
                 |
           (Your Google Calendar app on phone or web shows the "tq" calendar like any other.)
```

Legend of flows: (a) commands and the pasted address; (b) clicks in the browser; (c) the one-time exchange of the authorization code for a refresh token; (e) one refresh per sync; (f) the events. Every connection starts from your machine. Nothing connects into it, so WSL's networking mode does not matter.

# 2. Sequence diagrams

## 2a. One-time setup in the Google Cloud console (you, in the browser, about 10 to 15 minutes)

```
 User                         Browser                         Google Cloud console
  |  sign in to console.cloud.google.com with your Google account   |
  |---------------------------->|-------------------------------->|
  |  1. Create project "tq" (free; no server is created)            |
  |---------------------------->|-------------------------------->| project = a record
  |  2. APIs & Services > Library > "Google Calendar API" > Enable  |
  |---------------------------->|-------------------------------->| API switched on
  |  3. OAuth consent screen: External, app name, your email;       |
  |     Data Access: add scope .../auth/calendar.app.created        |
  |     (note the category it is shown in: sensitive or not)        |
  |---------------------------->|-------------------------------->|
  |  4. Clients > Create > type "Desktop app" > name "tq"           |
  |---------------------------->|-------------------------------->|
  |  <-- client ID + client secret (or a downloadable JSON file) ---|
  |  5. Audience > Publish app > "In production"   [PENDING P3]     |
  |     (Testing would end the refresh token every 7 days)          |
  |---------------------------->|-------------------------------->|
  |  keep the ID and secret for `tq calendar connect`               |
```

## 2b. `tq calendar connect`: loopback redirect with PKCE, with the address pasted

```
 User              Browser (Windows)        tq (WSL)                       Google sign-in
  | tq calendar connect                        |                                  |
  |------------------------------------------->|                                  |
  |  asks for client ID and secret (not echoed)|                                  |
  |<------------------------------------------>|                                  |
  |               makes in memory: verifier V (random, 43-128 chars),             |
  |               challenge C = base64url(SHA-256(V)), state S (random),          |
  |               PORT (random number; nothing will listen on it)                 |
  |  prints: "Task titles and due times will be sent to Google." + the link       |
  |<-------------------------------------------|                                  |
  | opens link ------->| GET /o/oauth2/v2/auth?client_id&response_type=code       |
  |                    |   &redirect_uri=http://127.0.0.1:PORT                    |
  |                    |   &scope=calendar.app.created&code_challenge=C           |
  |                    |   &code_challenge_method=S256&state=S ------------------>|
  |  signs in, (maybe passes "unverified app"), clicks Allow  <------------------>|
  |                    |<-- 302 to http://127.0.0.1:PORT/?code=K&state=S ---------|
  |                    | "This site can't be reached" (expected)                  |
  | copies the address from the address bar                                       |
  | pastes it -------------------------------->| reads it with input(), not argv  |
  |                    |                       | checks state == S, takes code K  |
  |                    |                       | POST oauth2.googleapis.com/token |
  |                    |                       |  code=K, code_verifier=V,        |
  |                    |                       |  client_id, client_secret,       |
  |                    |                       |  redirect_uri ------------------>|
  |                    |                       |<-- refresh token R, access token |
  |                    |                       |     (scope checked)              |
  |                    |                       | POST calendar/v3/calendars       |
  |                    |                       |  {summary: "tq"} --> Calendar API|
  |                    |                       |<-- calendar ID                   |
  |                    |                       | writes google-calendar.json      |
  |                    |                       |  (O_EXCL, 0600, atomic replace): |
  |                    |                       |  client ID+secret, R, cal. ID    |
  |  "Connected. Run `tq calendar sync` to send your tasks."                      |
  |<-------------------------------------------|  V, S, K and the access token    |
  |                                            |  are dropped when tq exits       |
```

The draft creates the calendar at connect, so `sync` never has to decide whether to create one. The brief allowed "on first sync". Either is a one-line change. I chose connect because `sync` stays a pure reconcile and a missing calendar is always an error there (rule 7).

## 2c. `tq calendar sync`: refresh, reconcile, push

```
 tq (WSL)                       tq.db + token file        Google token endpoint     Calendar API
  | read google-calendar.json ------>|                          |                        |
  |  (refused if group/other bits    |                          |                        |
  |   set or not owned by the user)  |                          |                        |
  | read open tasks with a due time  |                          |                        |
  |  (read only; a date-only due     |                          |                        |
  |   is already 09:00) [PENDING P2] |                          |                        |
  | POST /token grant_type=refresh_token, R, client ID+secret ->|                        |
  |<---------------------------------------- access token A ----|                        |
  |   (invalid_grant -> "Google no longer accepts tq's sign-in; |                        |
  |    run `tq calendar connect` again", exit 1)                |                        |
  | GET calendars/{cal}/events?showDeleted=true&privateExtendedProperty=tq_task (pages) ->|
  |<----------------------------------------------- tq's events (incl. cancelled ones) --|
  |   (404 -> "tq's calendar is gone; run connect", exit 1)                              |
  | domain: plan = compare wanted (one per task) with existing (one per tq ID):          |
  |   task, no event          -> insert  id "tq00042"                                    |
  |   task, cancelled event   -> update  status confirmed  (ID stays taken, hypothesis)  |
  |   task, event differs     -> update  title / start / end                             |
  |   tq event, no open task  -> delete                                                  |
  |   event not made by tq    -> leave alone                       [PENDING P4]          |
  | for each step: POST / PUT / DELETE with "Authorization: Bearer A", timeout --------->|
  |<----------------------------------------------------------------- 200/204 or error --|
  | prints "3 added, 1 moved, 2 removed" (or "Up to date"); tq.db never written          |
```

Event IDs come from task IDs: `"tq" + f"{task_id:05d}"`, for example task 42 becomes `tq00042`. Only the characters a to v and 0 to 9 appear, at least 5 of them, so the ID is valid base32hex. A rerun therefore finds the same events and never duplicates them. An interrupted sync is put right by the next run. Start and end are sent in UTC (`...Z`), and Google shows them in your calendar's time zone.

# 3. Module view: where the new code sits (ADR-04, ADR-22)

```
src/tq/
  cli/
    __init__.py            + "calendar": calendar_command in _COMMANDS (imported at every start!)
    calendar.py      NEW   parser (connect|sync|disconnect), prompts, the pasted address, texts
                           (ADR-25); imports service.calendar* ONLY inside the handler
  service/
    calendar_connect.py NEW connect/disconnect steps: makes V, S, PORT (random source injected),
                           exchanges the code, creates the calendar, writes the credentials
    calendar_sync.py NEW  sync steps: credentials -> refresh -> list -> plan -> apply -> counts;
                           takes its HTTP object through its constructor (WindowsToast pattern)
  domain/
    calendar_events.py NEW pure: event_id(task_id), wanted events from tasks (title, start,
                           end = start + calendar_event_minutes), plan(wanted, existing)
    calendar_auth.py NEW  pure: authorization URL from (client, C, S, PORT); parse the pasted
                           address -> code, or a refusal (state mismatch, error=access_denied)
    calendar_errors.py? -> input refusals go in domain/errors.py ONLY if it has room (180/200);
                           otherwise this new module (RK-19)
  storage/
    calendar_credentials.py NEW CredentialsFile: read/write the owner-only JSON file in the data
                           folder (paths.data_directory, ADR-10); refuses st_mode & 0o077 or
                           another owner (as ADR-27 Part C)
    google_http.py   NEW   JsonHttp: one HTTPS JSON request with urllib.request, a timeout,
                           Bearer header; maps HTTPError/URLError/timeout/ssl to TqError
                           subclasses, never carrying the URL, the body or a token (raise from None)
    google_oauth.py  NEW   exchange_code(), refresh(), revoke() against oauth2.googleapis.com
    google_calendar.py NEW GoogleCalendar: create_calendar(), list_events(), insert(), update(),
                           delete() against calendar/v3; base URLs are code constants, passed in
                           by tests
    calendar_failures.py NEW the network and Google failure family (NOT failures.py, 195/200,
                           RK-18): offline, refused sign-in, calendar gone, Google error
  config.toml        + calendar_event_minutes, calendar_timeout_seconds (ADR-22 rule 5 grows)

Imports (arrows point inward only; nothing new crosses a layer):
  cli/calendar ------> service/calendar_* ------> storage/google_*, calendar_credentials
       |                     |                          |
       +--> domain <---------+--------------------------+   (calendar_events, calendar_auth)

Off the prompt-hook path (tq watch --once, QS-06):
  run -> cli/__init__ -> cli/calendar (parser + texts only, cheap)
                         X  service/calendar_*  X  storage/google_*  X  urllib.request,
                            http.client, ssl, json   <- loaded only when `tq calendar` runs
  Fitness test: after `tq watch --once` and after `tq list`, none of urllib.request,
  http.client, ssl or tq.storage.google_* is in sys.modules.
```

---

# Findings

I drafted the record from the stack evaluator's proposal and the expert's consult. Both are sound on access, authorization, secret storage, WSL handling and testing. I adopt them. The proposal leaves three structural matters open, and the draft decides them:

- how a sync knows which events are tq's (the sync state);
- where the calendar ID lives;
- how the new code stays off the prompt-hook path, which tq's eager command table makes a real risk.

No accepted decision is contradicted. ADR-22 and the drivers need consequence lines, listed in the draft.

### F-01 fitness-gap | major | confidence high
- where: src/tq/cli/__init__.py:21-28
- evidence: "from tq.cli.watch import watch_command"
- why: The command table imports every command's cli module when tq starts, `watch --once` included. If `cli/calendar.py`, or a service module it imports at the top, reaches `storage/google_http.py`, then `urllib.request`, `http.client` and `ssl` load at every shell prompt. That costs milliseconds against QS-06 (RK-01's trigger is 45 ms; the last rounds were 42.4 to 44.3 ms). It also puts network code on a path that must never wait for the network.
- proposal: Fitness test in `tests/shared/unit/test_architecture_rules.py`, next to ADR-14's subprocess check. After an in-process `tq watch --once` and `tq list`, assert that `urllib.request`, `http.client`, `ssl` and every `tq.storage.google_*` and `tq.storage.calendar_*` module are absent from `sys.modules`. Code rule: `cli/calendar.py` imports its service modules inside the handler, as `service/reminders.py:51-53` does for the toast. ADR-47 rule 9.
- cites: proposes a new decision (ADR-47 rule 9); ADR-14 rule 8 is the precedent

### F-02 undocumented-decision | major | confidence high
- where: research/stack-report.md:109-112
- evidence: "Sync is an explicit command only, such as `tq calendar sync`."
- why: The proposal does not say how a sync tells which events in the calendar are tq's, where the calendar ID is kept, or what happens to an event ID after its event is deleted. Without a rule, B-215 picks one during BUILD. The likely picks are a mapping table in `tq.db`, which brings a migration (ADR-06), writes from a sync, and a sync that can now damage task data (QS-01); or deleting by title. One known risk is a hypothesis to verify: Google keeps a deleted event as `cancelled`, so inserting its ID again (after `undo` or `restore`) fails with 409.
- proposal: ADR-47 rules 5 to 7 settle it. A stateless reconcile: list tq's events with `showDeleted=true` and a private extended property, build the plan in pure `domain`, and update a cancelled event back to `confirmed` instead of inserting it again. The calendar ID goes in the credentials file. A sync only reads `tq.db`. The spike checks the 409 behaviour.
- cites: proposes a new decision (ADR-47)

### F-03 cohesion-coupling | minor | confidence high
- where: src/tq/storage/failures.py (195/200), src/tq/cli/parsers.py (196/200), src/tq/domain/errors.py (180/200)
- evidence: "storage/failures.py 195/200" (architecture candidates); RK-18: "split `storage/failures.py` by job ... before the next change that adds a storage failure message"
- why: B-215 adds a whole failure family (offline, refused sign-in, calendar gone, Google error), a new top-level command and new input refusals (a pasted address that does not parse, a state that does not match). Each lands in a module at its limit. RK-18 and RK-19 then fire during BUILD.
- proposal: ADR-47 rule 10. The network failures go in a new `storage/calendar_failures.py`, not `failures.py`. The calendar parser and texts go in `cli/calendar.py` (ADR-25). connect-google-calendar's design checks whether registering the command touches `cli/parsers.py`, and plans that split first if it does. Pasted-address refusals go in a new domain module unless `domain/errors.py` has room.
- cites: RK-18, RK-19, ADR-25, ADR-04

### F-04 fitness-gap | minor | confidence high
- where: .claude/rules/storage.md:57-60
- evidence: "`test_the_service_reaches_storage_only_through_its_boundary` holds the list"
- why: The new storage classes (`CredentialsFile`, `GoogleCalendar`, the OAuth calls, the failure classes) must join storage's boundary list, or the existing boundary test fails or gets loosened. ADR-22 rule 1 lists the storage classes that read external data. The network and the credentials file are two new kinds of external read, and the rule says such a read is a decision.
- proposal: ADR-47 adds a consequence line to ADR-22 rule 1 for the two new reads. The boundary test's list grows by the named classes. A new fitness test asserts that only `storage/google_http.py` imports `urllib.request` or `http.client`, the same pattern as `subprocess` in `desktop.py`.
- cites: ADR-22 rule 1, ADR-14 rule 8 (pattern)

### F-05 undocumented-decision | minor | confidence medium
- where: docs/architecture/decisions/22-surroundings-through-storage.md:60-64
- evidence: "the tuning values: the busy timeout, the default due time and the most IDs per command."
- why: The event length and the HTTP timeout are tuning values. Under `.claude/rules/architecture.md`, adding them to `config.toml` or keeping them as constants is a decision. Google's base URLs are details of the channel, like the toast's program name (ADR-14 rule 11).
- proposal: ADR-47 rule 8. `calendar_event_minutes` (30) and `calendar_timeout_seconds` (10) join `config.toml` and `Settings`. The base URLs are code constants in their storage modules, and tests pass their own through the constructor. ADR-22 gets a consequence line, as ADR-14 rule 11 did.
- cites: ADR-22 rule 5, ADR-14 rule 11

The stack report's F-01 (the drivers argue against any integration, so the need must be recorded and "any network service" lifted) is adopted in the draft's Must change. I do not raise it again.

---

# Proposed ADR-47

```
# ADR-47 Google Calendar: a one-way push into a calendar tq creates, through the Calendar REST API on urllib, authorized by OAuth for installed apps with PKCE and a pasted redirect address, the refresh token in an owner-only file in tq's data folder
- status: proposed
- date: 2026-12-14
- origin: investigate-google-calendar
```

## Context

- **The question.** How does tq put the user's tasks into their Google Calendar, and what is the end-to-end architecture? The user asked on 2026-12-08 (B-166) and gave it priority at the grooming of 2026-12-13. It is tq's first network access and its first secret. B-215 (connect-google-calendar) builds on this record.
- **The user's choices still open** (B-166). Each is drafted for the option the research recommends and marked `[PENDING P1-P4]`:
  - P1, the direction;
  - P2, date-only tasks;
  - P3, the OAuth client;
  - P4, events the user adds to tq's calendar.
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
- **Facts.** Sources are the stack evaluation's [G1]-[G9], [L1]-[L2], [M1]-[M2], [P1]-[P3] and the expert's [1]-[13], all accessed 2026-12-14.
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
- **Hypotheses (not verified):**
  - `calendar.app.created` is not a sensitive scope.
  - An owner can pass the unverified-app screen of an In production client.
  - A deleted event stays as `cancelled` and its ID cannot be inserted again (409).
  - Enabling the Calendar API asks for no billing account.

## Decision

1. **Direction: a one-way push** of tq's open tasks that have a due time, into one secondary calendar that tq creates, named after the command. tq is the source of truth. An edit made in Google to a tq event is overwritten at the next sync. The connect text and the README say so. `[PENDING P1]`
2. **Access: the Calendar REST API v3 over HTTPS, called with `urllib.request`.**
   - JSON bodies.
   - The access token goes in an `Authorization: Bearer` header, never in a URL.
   - Every request has `calendar_timeout_seconds`.
   - Only `storage/google_http.py` imports `urllib.request` or `http.client`.
3. **Authorization: OAuth 2.0 for installed apps.**
   - PKCE uses S256 and a verifier of 43 to 128 characters. A random `state` is checked.
   - The scope is `calendar.app.created` only.
   - The redirect URI is `http://127.0.0.1:<random port>`. Nothing listens there. The user pastes the address the browser lands on, read with `input()`, never taken from an argument.
   - tq prints the sign-in link and opens no browser.
   - The verifier, state, code and access token live only in memory.
   - The user creates their own Desktop OAuth client and sets it In production. `[PENDING P3]`
4. **The secret: one owner-only JSON file in tq's data folder**, `$XDG_DATA_HOME/tq/google-calendar.json` (ADR-10; refused under `/mnt`).
   - It holds the client ID, the client secret, the refresh token and the calendar ID.
   - JSON, because tq both writes and reads it with the standard library.
   - It is created with `os.open(..., O_CREAT | O_EXCL, 0o600)` and replaced atomically.
   - It is refused when `st_mode & 0o077` is set or the user does not own it (as ADR-27 Part C).
   - No token, code, verifier, client secret or request body appears in output, errors, tracebacks or logs. Storage raises its errors `from None` and never puts a URL or body in a message.
   - `disconnect` revokes the token and deletes the file. It leaves the calendar in Google and says so.
5. **What a sync sends.**
   - One event per active task (not done, not in the bin) that has a due time, overdue ones included.
   - The event ID is `"tq" + f"{task_id:05d}"`.
   - The title is the task's title.
   - Start is the due time in UTC; end is start plus `calendar_event_minutes`.
   - A private extended property, `tq_task = <id>`, marks the event as tq's.
   - A date-only task goes as its stored 09:00 timed event, like any other. `[PENDING P2]`
   - Nothing else about a task leaves the machine.
6. **How a sync reconciles (stateless).**
   - Each run refreshes the access token once.
   - It lists the calendar's events that carry the property, with `showDeleted=true`.
   - Pure `domain` code compares them with the wanted events:
     - insert the missing;
     - update one that differs, or one that is `cancelled`, back to `confirmed`;
     - delete a tq event whose task is no longer active or has no due time.
   - Events without tq's property are left alone. `[PENDING P4]`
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
- two-way sync and reading the user's other calendars (direction b);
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
| Direction [P1] | **a: one-way push into a tq calendar** | | Chosen: no conflicts, tq stays the source of truth (expert [1]) |
| Direction [P1] | b: show calendar events in tq | | A different feature; the iCal address works like a password [8] |
| Direction [P1] | c: two-way sync | | Conflict rules and duplicates across machines [3, 6]; against one user, one source |
| Authorization (max 105) | **Loopback redirect, address pasted** | **94** | Chosen. No socket, works in any WSL networking mode |
| Authorization | Loopback listener (`http.server`) | 87 | 60 to 100 more lines; WSL forwarding can fail [W1]; `log_message` would print the code |
| Authorization | Listener with paste as fallback | 86 | Two code paths |
| Authorization | Device flow; out-of-band copy | excluded | No Calendar scope [G2]; removed by Google [G1] |
| Client [P3] | **The user's own Desktop client, In production** | | Chosen. Where gcalcli, syncall and org-gcal ended up [2, 4, 6] |
| Client [P3] | The user's own client left in Testing | | The refresh token ends every 7 days [G3] |
| Client [P3] | A client shipped with tq | | Needs Google verification; unverified apps are capped at 100 users [11] |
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
| Calendar ID home | **In the credentials file** | | Chosen. One file per data home, so a test home and the real home each get their own calendar |
| Calendar ID home | Found by name in the calendar list | | Unverified under `calendar.app.created`; a renamed calendar is lost |
| Date-only [P2] | **Pushed as the stored 09:00 timed event** | | Chosen. tq has no date-only concept |
| Date-only [P2] | Not pushed | | Nothing records that no time was given, so tq cannot tell which tasks to skip |
| Date-only [P2] | All-day events | | Needs a new stored fact ("no time given"), a migration and domain rules |
| Others' events [P4] | **Leave events tq did not create** | | Chosen. Recognized by tq's private property; Todoist does the same [1] |
| Others' events [P4] | Delete every event without an open task (expert's suggestion) | | Simpler rule, but deletes what the user typed into that calendar |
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
- **N-2.** QS-05: no test reaches Google; the fixtures already pin `XDG_DATA_HOME`.

## Consequences

**Easier:**
- One mechanism (JSON over HTTPS) with no dependency.
- Reruns are safe.
- A leaked token exposes only tq's calendar.
- The test data home and the real one never share a calendar.

**Harder:**
- One-time setup in the Google Cloud console. The README gets a setup section.
- A revoked token, one unused for six months, or one pushed out by the 100-token limit needs `connect` again.
- Edits made in Google to tq's events are lost.
- Task titles leave the machine for the first time.
- Six to eight new modules, about 650 lines (the stack evaluation's estimate).

**Must change with this record:**
- `docs/architecture/drivers.md`:
  - lift "any network service" for this one outbound use;
  - add the quality attribute "Shows tasks in the user's calendar" (B-166);
  - add QS-18: a sync with no network or a refused token exits 1 with one line and leaves the task database unchanged;
  - add QS-19: no token, code or client secret appears in any output, error or traceback.
- ADR-22: a consequence line. Two new kinds of external read (the network and the credentials file) happen in storage only, and rule 5's list gains `calendar_event_minutes` and `calendar_timeout_seconds`.
- ADR-10: a consequence line. The data folder also holds `google-calendar.json`.
- `.claude/rules/storage.md` and `.claude/rules/architecture.md`:
  - only `storage/google_http.py` imports `urllib.request` or `http.client`;
  - storage's boundary list gains the new classes.
- RK-21: names the credentials file and its checks.
- RK-01: the new start-up import check.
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
- `test_no_secrets.py`: Google client-secret and refresh-token shapes, read off the spike's real values.
- The README: the setup steps, what is sent, and that tq overwrites edits.
- The user's choice (a settings change): a Read and Edit deny rule for the credentials file, like the one for `notifier.toml`.

**Spike first** (about 45 minutes, on the user's machine, a throwaway script in the scratchpad, never committed):
1. Create the project and the Desktop client, and note any billing prompt.
2. Read the category of `calendar.app.created`.
3. Set the client In production, and note the unverified screen and how the owner passes it.
4. Run the paste flow.
5. Create a calendar, insert an event with a chosen ID twice, delete it, insert it again (expecting 409), update it to `confirmed`, refresh the token, then revoke it.
6. Check that `tq watch --once` timing is unchanged.

**Deferred:**

| Item | Trigger |
|---|---|
| Loopback listener | The UX review or the spike finds the paste step confusing |
| Opening the browser | The user asks |
| "Personal mode" route [G5] | The unverified screen blocks the owner |
| All-day events | The user asks for them (P2 answered "all-day") |
| Direction b | The user wants their meetings shown in tq |

## Register review (proposed entries)

The draft touches these open entries:
- RK-01: a new import path, kept off by rule 9.
- RK-18 and RK-19: rule 10.
- RK-21: a new secret, a second file.
- RK-41: a new data file in the data folder, not the repository.

New risks:

- **RK-54 The Google refresh token leaks.**
  - status: open; likelihood: low; impact: medium; since: 2026-12-14, investigate-google-calendar.
  - statement: If the credentials file's refresh token and client secret reach the repository, a transcript or a log, then whoever holds them can read, change and delete the events in tq's calendar until the user revokes access, against "private by default" for the user.
  - mitigation: reduce: the scope `calendar.app.created` limits it to tq's calendar; the file is 0600 with owner and mode checks; no secret appears in output (QS-19); gitleaks and `test_no_secrets.py` shapes; a deny rule if the user chooses one; `disconnect` revokes.
  - owner: Lead.
  - review: connect-google-calendar's PROPOSE, and when the file's home or format changes.
  - links: ADR-47, ADR-46, B-215.
- **RK-55 Google's client rules force a weekly reconnect or block the owner.**
  - status: open; likelihood: medium; impact: medium; since: 2026-12-14, investigate-google-calendar.
  - statement: If Google keeps a single-owner desktop client in Testing, or blocks the owner at the unverified screen, then the refresh token ends every 7 days and `tq calendar sync` refuses weekly, for the user who relies on the calendar view.
  - mitigation: reduce: the spike checks publishing and the screen first; the "Personal mode" route [G5] is the named fallback; the refusal names `tq calendar connect`.
  - owner: solution architect.
  - review: at the spike, and when Google changes its OAuth policy for unverified apps.
  - links: ADR-47, B-215.
- **RK-56 tq's push overwrites or removes what the user did in Google.**
  - status: open; likelihood: medium; impact: low; since: 2026-12-14, investigate-google-calendar.
  - statement: If the user moves, edits or deletes a tq event in Google, then the next sync puts it back as tq has it, against "predictable behaviour" for the user, who may expect the change to stick.
  - mitigation: transfer: the connect text and the README say tq wins (rule 1); events not made by tq are left alone (rule 6, P4).
  - owner: solution architect.
  - review: the first report of a lost calendar edit, or a request for two-way sync.
  - links: ADR-47, QS-04.

# Seen in passing
- subject-matter-expert / Lead: B-215's estimate text still lists "edit" and "purge" as carried to the event. tq has no title edit, and undo and restore are missing (the expert report's correction). That is backlog wording for the Lead.
- UX reviewer: the "This site can't be reached" page is the success path of the paste flow. The connect text has to say so up front, or users will think it failed.

Widened to:
- src/tq/cli/__init__.py: whether every command module loads at start-up (F-01).
- src/tq/service/reminders.py: the lazy-import precedent for the toast (F-01).
- .claude/rules/storage.md: storage's boundary list and the external-read rule (F-04).
- README.md, the Architecture section: to place the new modules.

Files cited: docs/architecture/drivers.md, docs/architecture/risks.md, docs/architecture/decisions/22-surroundings-through-storage.md, docs/architecture/decisions/14-due-task-reminders.md, docs/architecture/decisions/27-notification-channel.md, research/stack-report.md, research/expert-report.md

## Work record
- backlog: B-166
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor, F-05 minor