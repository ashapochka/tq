Proposed decision record for B-166, the question of how tq should connect to Google Calendar. Nothing in the files was changed; the main session writes the record if the user accepts it. Your prompt does not favour an answer. B-166 and B-215 assume direction a under `calendar.app.created`, so I also gave direction b (read-only through the iCal address) a fair evaluation.

One plain finding first. On the drivers as they are written, **no integration beats keeping the current choice**: doing nothing scores 125 of 145 and the best integration scores 118. The only reason to integrate is the user's request in B-166, and no driver records that need yet. So the record has to add that need and lift the "any network service" line in Out of scope (F-01).

---

# ADR-47 Google Calendar through its REST API on urllib, authorized by OAuth for installed apps with PKCE, the refresh token in an owner-only file in tq's data folder
- status: proposed
- date: 2026-12-14
- origin: initial exploration

## Context

**The question.** How does a command-line program limited to the standard library, running under WSL, reach its user's Google Calendar? It has five parts: the access method, authorization, where the secrets live, the WSL details, and how to test it. B-166 asks for it now: the user asked on 2026-12-08 and gave it priority at the grooming of 2026-12-13. It would be tq's first network access and its first secret. B-215, the first feature slice, waits for this record.

**Drivers that matter** (`docs/architecture/drivers.md`):
- Constraints:
  - Runtime is the standard library only (ADR-01). This is pass or fail.
  - Python 3.13 or newer.
  - WSL, one user, one machine.
  - Modules of 200 lines or less.
- Out of scope today: "any network service" (drivers.md, line 258). This record must lift it.
- Private by default (RK-21, RK-41). QS-17 runs gitleaks over the files a commit could carry (ADR-46).
- Readable for the reviewer (QS-03).
- Predictable behaviour (QS-04).
- Testable without the machine (QS-05).
- Fast start: `tq watch --once` takes about 38 to 44 ms (QS-06), and nothing on that path may wait for the network.

**Decisions that bind this one:**
- ADR-01: no runtime dependency.
- ADR-22: only `tq.storage` reads the surroundings, and a new kind of external read is a decision.
- ADR-14 rule 8: only `storage/desktop.py` starts a program.
- ADR-27 Part C: the precedent for a secret in an owner-only file, refused when `st_mode & 0o077` or the owner is wrong, as `scripts/team/notify_lib/settings.py:96-98` does.
- ADR-46: the secret scan gate.

**Weights.** These are my judgments, 1 to 5, and each score is also 1 to 5:

| Driver | Weight |
|---|---|
| Meets the user's need (B-166) | 5 |
| Private | 5 |
| Readable | 5 |
| Predictable | 4 |
| Testable | 4 |
| Fast start | 3 |
| User setup effort | 3 |

The maximum is 145. ADR-01 is a pass-or-fail column, not a weight.

**Facts.** Sources are listed at the end, all accessed 2026-12-14.

- **Device flow is out.** Google's device authorization flow allows only `email`, `openid`, `profile`, `drive.appdata`, `drive.file`, `youtube` and `youtube.readonly`. No Calendar scope is allowed [G2].
- **Desktop redirects:**
  - Loopback (`http://127.0.0.1:port`, a random port) is the recommended method.
  - Custom URI schemes are "no longer supported".
  - Manual copy and paste (out-of-band) is "no longer supported" [G1].
- **PKCE:** "Always use PKCE". S256 is recommended, and the verifier is 43 to 128 characters [G1].
- **Client secret:**
  - "Desktop apps are public clients and cannot keep secrets confidential", and `client_secret` is optional in the token exchange [G1].
  - Elsewhere Google says that for installed apps "the client secret is obviously not treated as a secret" [G3].
- **Refresh tokens:**
  - A client with an external user type in the "Testing" status gets refresh tokens "expiring in 7 days".
  - A token stops working after six months unused, or when the user revokes it.
  - Each Google Account can hold at most 100 refresh tokens per client; the oldest is invalidated without warning [G3].
- **Unverified apps:**
  - An app that asks for sensitive scopes without verification shows an "unverified app" screen and is capped at 100 new users.
  - Test builds are exempt.
  - The page also names a "Personal mode onboarding page", which restricts an app to its owner's account [G5]. I could not find its details.
- **Scopes:**
  - `calendar.app.created`: "make secondary Google calendars, and see, create, change, and delete events on them" [G4]. It authorizes `calendars.insert` [G6] and `events.insert` [G7].
  - The broader scopes are:
    - `calendar.events.owned`: events on every calendar the user owns.
    - `calendar.events`: events on all calendars.
    - `calendar.readonly`: reads every accessible calendar [G4].
  - The narrowest read scope for direction b is `calendar.events.owned.readonly` [G4].
- **Client-supplied event IDs:** base32hex (a to v, 0 to 9), 5 to 1024 characters, unique per calendar. Google "cannot guarantee that ID collisions will be detected at event creation time" [G7].
- **Secret iCal address:**
  - It is read-only. "Do not share the secret address". It can be reset.
  - A work or school admin may block sharing [G8].
- **CalDAV:**
  - Google's CalDAV needs OAuth 2.0 and a Cloud project with the CalDAV API enabled; basic auth gets a 401.
  - It has no `VTODO` support and no `MKCALENDAR` [G9].
- **google-api-python-client:**
  - It "is in maintenance mode", Apache-2.0 [L1].
  - Version 2.204.1 requires httplib2, google-auth, google-auth-httplib2, google-api-core and uritemplate [L2].
- **WSL in NAT mode (the default):**
  - `localhostForwarding` defaults to true: "ports bound to wildcard or localhost in the WSL 2 VM should be connectable from the host via localhost:port" (page updated 2026-10-16) [M2].
  - A Windows browser reaches a Linux app at `localhost` [M1].
  - Mirrored mode needs Windows 11 22H2 or later, and there `127.0.0.1` works both ways [M1, M2].
  - User reports say forwarding fails in some setups, such as corporate networks and VPNs [W1]. These are weak sources.
- **Python's `webbrowser` module:**
  - It has no WSL handling and never probes `wslview`.
  - On Linux it tries `xdg-open` and the other graphical browsers only when `DISPLAY` or `WAYLAND_DISPLAY` is set, and console browsers when `TERM` is set.
  - A console browser blocks the caller [P1, P2].
- **`http.server`:**
  - `BaseHTTPRequestHandler.log_message` writes every request line to `sys.stderr` by default. For the redirect, that line holds the authorization code.
  - The page warns it is "not recommended for production".
  - `handle_request()` serves one request, with `timeout` taken from `socketserver` [P3].

**Hypotheses (not verified):**
- `calendar.app.created` is a non-sensitive scope.
- `localhostForwarding` works on this machine.
- Reading Google's own secret iCal address returns current data. The 12 to 24 hour delays reported online are for Google subscribing to outside feeds, not the reverse.

## Decision

The decision has five parts, one per part of the question.

1. **Calendar access: the Calendar REST API v3, called with `urllib.request`.**
   - Requests are JSON over HTTPS, with the token in an `Authorization: Bearer` header and never in the URL. Every request has a timeout.
   - The calls live in `tq.storage`, in new modules (ADR-22).
   - Sync is an explicit command only, such as `tq calendar sync`. It never runs inside `add`, `done` or any other command, and never on the `watch --once` path. Offline, it refuses with one line and a non-zero exit, and leaves the task data unchanged.
   - Confidence: **high**, given that the user wants the integration.
2. **Authorization: OAuth 2.0 for installed apps with PKCE (S256) and a `state` check, written with `secrets`, `hashlib`, `base64` and `urllib.parse`.**
   - The redirect URI is `http://127.0.0.1:<random port>`.
   - The user pastes the address the browser lands on, read with `input()`, never as an argument. A browser left on Google's error page shows that address.
   - The code is single-use and useless without the PKCE verifier, which never leaves the process.
   - A loopback listener with `http.server` is a later option, not the first slice.
   - The scope is `calendar.app.created` for direction a. The same scope still lets tq read changes the user makes in tq's own calendar.
   - Direction b would use `calendar.events.owned.readonly`.
   - The user creates their own Desktop OAuth client and sets it **In production**, because Testing ends the refresh token after 7 days.
   - Confidence: **medium**.
3. **Storage: one owner-only file in tq's data folder** (`$XDG_DATA_HOME/tq/`, ADR-10), next to `tq.db` but not inside it.
   - It holds the client ID, the client secret (the user's own; Google does not treat it as secret, but this repository is public) and the refresh token.
   - Access tokens stay in memory, one per sync run.
   - The file is created with `os.open(..., O_CREAT | O_EXCL, 0o600)` and replaced atomically. It is refused when `st_mode & 0o077` is set or the owner is not the user, as ADR-27 does.
   - No token, code, verifier or client secret appears in output, errors, tracebacks, logs or the repository. The `http.server` handler, if one is ever added, overrides `log_message`.
   - Confidence: **medium-high**.
4. **WSL:**
   - tq prints the authorization URL and opens no browser in the first slice. That avoids a second program launch (ADR-14 rule 8) and avoids `webbrowser`, whose result depends on `DISPLAY`, `xdg-open` and console browsers.
   - The paste flow needs no networking into WSL, so neither NAT nor mirrored mode matters.
   - A later "open it for me" step goes through `storage/desktop.py` with PowerShell's `Start-Process` (about 0.3 s, ADR-14).
   - Confidence: **medium**.
5. **Testing:**
   - The service takes an HTTP object through its constructor, as `WindowsToast` takes `Environment`. Behaviour tests pass a hand-written fake with no `Protocol` base, because a base class is a decision under `.claude/rules/architecture.md`.
   - The urllib wrapper's own tests run against an `http.server` fake on `127.0.0.1:0` in a thread.
   - No test reaches Google.
   - The base URLs are passed in. If they go into `config.toml`, that is a decision to raise, because the file's value list is fixed by ADR-22 rule 5.
   - Confidence: **high**.

**Out of reach:** the direction (a, b or c), date-only tasks, recurrence, and reminders on events. These are the user's choices at investigate-google-calendar.

**What would change this recommendation:**
- The user picks direction b only, read-only, and accepts a bearer URL that exposes the whole calendar. Then the secret iCal address wins on setup, at the cost of an RFC 5545 parser with recurrence expansion.
- The spike shows the listener reaches WSL reliably, and the UX reviewer finds the paste step confusing. Then the listener becomes primary, with paste as the fallback.
- The spike finds `calendar.app.created` sensitive and the unverified screen cannot be passed for the owner's own account. Then the Personal mode route [G5] or the Testing status with weekly reconnection is weighed.
- The user lifts ADR-01. Then the client libraries are weighed again; they still lose on readability and testability.
- The user wants the secret under `~/.config` or in the Windows Credential Manager.

## Options considered

### Part 1: calendar access (scores 1 to 5; total = sum of score × weight; maximum 145)

| Option | ADR-01 | Need ×5 | Private ×5 | Readable ×5 | Predictable ×4 | Testable ×4 | Fast ×3 | Setup ×3 | Total | Why not / sources |
|---|---|---|---|---|---|---|---|---|---|---|
| Keep current (no integration) | pass | 1 | 5 | 5 | 5 | 5 | 5 | 5 | 5+25+25+20+20+15+15 = **125** | Does not meet B-166, the user's request. It wins on every written driver (F-01) |
| **REST v3 on urllib** | pass | 5 | 4 | 4 | 4 | 4 | 5 | 2 | 25+20+20+16+16+15+6 = **118** | Recommended. Serves a, b and c; idempotent reruns with client IDs [G7]; needs the user's own Cloud client |
| Google client libraries | **fail** | 5 | 4 | 3 | 4 | 3 | 4 | 2 | 25+20+15+16+12+12+6 = 106 | Five direct dependencies [L2], maintenance mode [L1]; discovery-built API objects are hard to type under strict mypy (my judgment) |
| Secret iCal address | pass | 2 | 3 | 2 | 2 | 4 | 5 | 5 | 10+15+10+8+16+15+15 = 89 | Read-only (b only) [G8]; the URL exposes the whole calendar and cannot be scoped; RRULE and VTIMEZONE expansion by hand; freshness unverified |
| CalDAV | pass | 4 | 4 | 2 | 3 | 3 | 5 | 2 | 20+20+10+12+12+15+6 = 89 | Still needs OAuth and a Cloud project [G9], plus WebDAV XML and iCalendar both ways; no VTODO [G9] |

### Part 2: authorization (all on the standard library unless noted; maximum 105)

| Option | Readable ×5 | Private ×5 | Works under WSL ×4 | Testable ×4 | User effort ×3 | Total | Why not |
|---|---|---|---|---|---|---|---|
| **Loopback redirect, paste the address the browser lands on** | 5 | 4 | 5 | 5 | 3 | 25+20+20+20+9 = **94** | Recommended. About 40 lines (my estimate); no socket; the code appears once in the terminal but is useless without the verifier |
| Loopback listener (`http.server`, one request) | 3 | 5 | 4 | 4 | 5 | 15+25+16+16+15 = 87 | Most fluid, but about 80 to 100 more lines; relies on `localhostForwarding` [M2], which reports say can fail [W1]; must silence `log_message` [P3] |
| Listener with paste as fallback | 2 | 5 | 5 | 4 | 5 | 10+25+20+16+15 = 86 | Both code paths; worth it only if the spike shows the paste confuses |
| Device authorization flow | n/a | | | | | excluded | No Calendar scope allowed [G2] |
| Out-of-band manual copy | n/a | | | | | excluded | Removed by Google [G1] |
| google-auth-oauthlib | fails ADR-01 | | | | | excluded | Its local server opens the browser through `webbrowser`, which does not handle WSL [P2] |

**Scope:**

| Scope | What it reaches | Use |
|---|---|---|
| `calendar.app.created` | Only calendars tq creates | Direction a, recommended |
| `calendar.events.owned` | Every calendar the user owns | Too broad for a |
| `calendar.events` | Every calendar | Too broad for a |
| `calendar.readonly` | Reads everything | Broader than b needs; `calendar.events.owned.readonly` is narrower |

**Publishing status:**
- Testing gives a refresh token that lasts 7 days [G3], which an unattended sync cannot live with.
- In production keeps the token, subject to the six-month and revocation rules [G3]. An unverified screen appears only with sensitive scopes [G5].

### Part 3: secret storage (maximum 70)

| Option | Private ×5 | Readable ×5 | Testable ×4 | Total | Why not |
|---|---|---|---|---|---|
| **Owner-only file in tq's data folder** | 4 | 5 | 5 | 20+25+20 = **65** | Recommended. The test fixtures already pin `XDG_DATA_HOME`; same checks as ADR-27. A backup of the data folder carries the token |
| Owner-only file under `$XDG_CONFIG_HOME/tq/` | 4 | 4 | 4 | 20+20+16 = 56 | A new environment read and a second variable for the fixtures to pin; a missed pin reads the real file |
| A table in `tq.db` | 2 | 4 | 5 | 10+20+20 = 50 | The database is not necessarily 0600 and gets copied into bug reports |
| Environment variable | 2 | 5 | 4 | 10+25+16 = 51 | Every child process inherits it, as ADR-27 found |
| Windows Credential Manager through `powershell.exe` | 5 | 2 | 2 | 25+10+8 = 43 | About 0.3 s a launch, a second program-launch site, too clever for the reviewer |
| `keyring` package or Secret Service | fails ADR-01, or needs D-Bus, usually missing under WSL (not verified, as in ADR-27) | | | excluded | |

### Part 4: opening the browser from WSL

| Option | Assessment |
|---|---|
| **Print the URL** | Recommended. Nothing to launch; works in every networking mode |
| `powershell.exe Start-Process` through `desktop.py` | Later option: reliable, about 0.3 s, keeps ADR-14 rule 8 |
| `explorer.exe URL` | Exit status is not reliable (not verified here); a second launch site |
| `webbrowser` module | Unpredictable under WSL: no WSL handling, depends on `DISPLAY`, `xdg-open` and console browsers, which block [P2] |
| `wslview` | An extra package; its GitHub organisation is moving its repositories (date not shown) [W2] |

### Part 5: testing

| Option | Assessment |
|---|---|
| **Injected HTTP object (fake in behaviour tests) plus a local `http.server` fake for the wrapper** | Recommended. Offline, deterministic, follows the `WindowsToast` pattern |
| Monkeypatching `urllib` | Couples the tests to call details; harder for the reviewer |
| Recorded real responses | Needs a real account once; the files could carry secrets into the repository |

**Code size estimate (my judgment, not measured):**

| Part | Lines |
|---|---|
| PKCE and paste flow, token exchange and refresh | about 120 |
| Token file | about 70 |
| urllib wrapper | about 80 |
| Calendar calls and error mapping | about 150 |
| Sync service | about 150 |
| Command-line code | about 100 |
| **Total** | **about 650**, in five or six modules, each under 200 |

A listener adds about 60 to 80 lines. The client libraries would save perhaps 120 lines of OAuth and HTTP code, but not the sync logic.

## Consequences

**Easier:**
- One familiar mechanism (JSON over HTTPS) with no new dependency.
- Reruns stay idempotent through event IDs derived from task IDs (base32hex, at least 5 characters [G7]).
- Direction c stays open under the same scope, limited to tq's own calendar.

**Harder:**
- The user creates a Google Cloud project and a Desktop client and sets it In production. The README needs a setup section.
- A revoked token or one unused for six months needs a reconnect, which must be refused with a clear message.
- Network failures become a new error family in storage, with `TqError` subclasses and no `OSError` (`.claude/rules/storage.md`).

**Must change with this record:**
- drivers.md:
  - Lift "any network service" for this one outbound use.
  - Add the need, as a quality attribute or constraint line.
  - Add a scenario: a sync offline refuses and changes nothing.
- ADR-22: a consequence line for the two new kinds of external read, the network and the secret file, in storage only.
- RK-21: names the token file and its checks.
- `test_no_secrets.py`: shapes for Google's client secret and refresh token. Read the prefixes off the spike's real values; do not guess them.
- A fitness test: after `tq watch --once`, `urllib.request`, `http.client` and `ssl` are not in `sys.modules`. Importing them would slow every prompt, and the network must never be on that path.
- Tests: the token file is refused with group or other bits set, or another owner; no secret appears in any output or traceback; a sync with no network leaves the database unchanged.
- The agents can read home files. A deny rule for the token file, like the one for `notifier.toml`, is a settings change and the user's choice.

**Spike first** (about 45 minutes, on the user's machine, with a throwaway script in the scratchpad that is never committed):
1. Create the project and the Desktop client.
2. On the consent screen's Data Access page, read the category of `calendar.app.created`.
3. Set the client In production and note whether an unverified screen appears and how the owner passes it.
4. Run the paste flow, then a one-request listener on `127.0.0.1:<random>`, and see whether the Windows browser reaches it in the user's networking mode.
5. Exchange the code, create a secondary calendar, insert an event with a client ID twice and note the second answer, refresh the token, then revoke it.
6. Check that `tq watch --once` timing is unchanged.

**Deferred:**

| Item | Trigger |
|---|---|
| The listener | The spike or UX review finds the paste step confusing |
| Opening the browser automatically | The user asks |
| The Personal mode route | The unverified screen blocks the owner |

**Not verified:**
- The sensitivity class of `calendar.app.created`.
- How the owner passes an unverified screen, and what "Personal mode" involves [G5].
- Whether `localhostForwarding` works on this machine; the documentation says yes [M2], reports say not always [W1].
- How fresh Google's own secret iCal address is.
- What a duplicate event ID returns [G7].
- `explorer.exe`'s exit status.
- `wslu`'s maintenance status.
- Whether gitleaks' default rules know Google's client-secret and refresh-token shapes.

## Sources

All accessed 2026-12-14. Google and python.org pages show no date unless noted.

- [G1] OAuth 2.0 for iOS and desktop apps, https://developers.google.com/identity/protocols/oauth2/native-app
- [G2] OAuth 2.0 for TV and limited-input devices, https://developers.google.com/identity/protocols/oauth2/limited-input-device
- [G3] Using OAuth 2.0 to access Google APIs (refresh token expiration), https://developers.google.com/identity/protocols/oauth2
- [G4] Calendar API scopes, https://developers.google.com/workspace/calendar/api/auth
- [G5] Unverified apps, https://support.google.com/cloud/answer/7454865
- [G6] calendars.insert, https://developers.google.com/workspace/calendar/api/v3/reference/calendars/insert
- [G7] events.insert, https://developers.google.com/workspace/calendar/api/v3/reference/events/insert
- [G8] Sync your calendar with computer programs (secret iCal address), https://support.google.com/calendar/answer/37648
- [G9] CalDAV API developer's guide, https://developers.google.com/workspace/calendar/caldav/v2/guide
- [L1] google-api-python-client README, https://github.com/googleapis/google-api-python-client
- [L2] PyPI metadata, google-api-python-client 2.204.1, https://pypi.org/pypi/google-api-python-client/json
- [M1] Accessing network applications with WSL, https://learn.microsoft.com/en-us/windows/wsl/networking (updated 2026-06-02)
- [M2] Advanced settings configuration in WSL, https://learn.microsoft.com/en-us/windows/wsl/wsl-config (updated 2026-10-16)
- [P1] webbrowser, Python 3.13, https://docs.python.org/3.13/library/webbrowser.html
- [P2] CPython 3.13 `Lib/webbrowser.py`, https://raw.githubusercontent.com/python/cpython/3.13/Lib/webbrowser.py
- [P3] http.server, Python 3.13, https://docs.python.org/3.13/library/http.server.html
- [W1] User reports of WSL2 OAuth loopback failures (weak), https://claudeissues.com/issue/35740-mcp-oauth-callback-uses-random-port-breaks-in-wsl2-environments and https://forum.figma.com/report-a-problem-6/mcp-server-claude-code-and-wsl-42517
- [W2] wslu, https://github.com/wslutilities/wslu and the Ubuntu manual page https://manpages.ubuntu.com/manpages/noble/man1/wslview.1.html

## Findings

- **F-01 major.** On the drivers as written, keeping the current choice scores 125 of 145 against 118 for the best integration. Every integration costs privacy, readability and setup, and only the user's request (B-166) pays for it. The decision needs drivers.md to record that need and to lift "any network service" from Out of scope. Otherwise the record argues against its own drivers.
- **F-02 minor.** Two things are unverified and decide the user's setup: the sensitivity class of `calendar.app.created` and the owner's path past an unverified screen with In production. The spike settles them before connect-google-calendar is estimated again.

## Files read

- docs/team/profile.md
- docs/architecture/drivers.md
- .claude/rules/adr.md
- docs/architecture/decisions/01-python-stdlib-only.md
- docs/architecture/decisions/22-surroundings-through-storage.md
- docs/architecture/decisions/27-notification-channel.md
- docs/architecture/decisions/46-secret-scan-with-gitleaks.md
- src/tq/storage/desktop.py
- BACKLOG.md (B-166, B-215)
- PLAN.md

The next free decision number is 47: the index in docs/architecture/README.md ends at ADR-46.

## Work record
- backlog: B-166
- tasks: none
- findings: F-01 major, F-02 minor