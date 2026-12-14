# Security review: investigate-google-calendar, 2026-12-14

- run: `[investigate-google-calendar] security review`, security-architect, opus / medium
- mode: focused
- history scan: not run

## Report

## Scope

Focused review of investigate-google-calendar. I read the proposal, the design (D2 the spike, D3 what the change writes), the ADR-47 draft and its diagrams in `research/architect-report.md`, the open questions in `research/stack-report.md`, and RK-54 to RK-56 in `docs/architecture/risks.md`. I checked them against the deny rule in `.claude/settings.json`, the shapes in `tests/shared/unit/test_no_secrets.py` and the gitleaks config in `scripts/secret_scan.py`. This report includes the result of probe P1.

Verdict: no blocker. The decision is sound on the points that matter most:
- the scope is `calendar.app.created` only;
- PKCE with a checked `state`;
- the token goes in a Bearer header, never in a URL;
- the file is 0600 and checked for owner and mode, and refused under `/mnt`;
- errors are raised `from None`, with no URL or body in them;
- recorded HTTP responses were rejected because they could carry secrets;
- `tq.db` is only read.

There are three major gaps:
1. The spike's plan to run interactive steps with `!` would put secret-bearing text into the kept transcript. The coordinator reports that D2 now follows F-01's proposal; I have not re-read it.
2. The deny rule the user chose covers one exact path and the Read and Edit tools only, while the ADR invites a second credentials file in the test data home.
3. P1 confirms that no gate catches a Google refresh token, and the client secret is caught only by luck of context.

The rest is hardening for B-215 to take into ADR-47's rules.

## Threat model

- **Flow 1, the spike (this change).** The user types the client ID and secret into a scratchpad file. A script exchanges a code for a refresh token and access token and stores the refresh token in a scratchpad file. It calls the Calendar API, then revokes the token. Boundaries crossed: the user's terminal, the agent session (its transcript is kept; the Lead can Read any file the user owns), and the network to Google. STRIDE: the main question is information disclosure through stdout, tracebacks, `!` output or a Read by an agent.
- **Flow 2, `tq calendar connect` (B-215).**
  - The sign-in link goes out to the Windows browser.
  - The redirect address (holding the code) is pasted back through `input()`.
  - The code and the PKCE verifier go to `oauth2.googleapis.com`.
  - The refresh token, client secret and calendar ID are written to `$XDG_DATA_HOME/tq/google-calendar.json`.
  - Threats: a forged code (handled by PKCE and `state`), a weak file mode or owner (handled), a symlink or a race between the check and the open (open), and the file being copied along with the data folder (open).
- **Flow 3, `tq calendar sync` (B-215).** It reads `tq.db` (read only) and the credentials file, refreshes the token, lists events, then inserts, updates and deletes events. Threats:
  - tampering or loss of the Bearer token on a redirect (urllib copies the header to the new host);
  - disclosure in error text (handled by QS-19);
  - a test reaching the real network (not enforced).
- **Personal data (LINDDUN).** The title and due time of every open task that has a due time go to Google, a third party. This is data disclosure that the user accepted (answer 1a), with a notice at connect. After `disconnect`, the titles stay in Google (unawareness, if the text is unclear).
- **Agents.** Agents run `tq` with `XDG_DATA_HOME` set to the test home or a throwaway folder. A credentials file in the test home lies outside the deny rule. A Bash `cat` or `python -c` is never covered by a Read deny.

## Findings

### F-01 CWE-532 | major | confidence medium
- where: openspec/changes/investigate-google-calendar/design.md:96 and :92 (as reviewed)
- evidence: "Steps that need the user's typing are run by the user with the `!` prefix." / "The script never prints a token, code, verifier or client secret."
- why: A command run with `!` adds its output to the session, so it lands in the kept transcript. Hypothesis, left untested because P2 no longer decides anything: it also has no interactive stdin, so `input()` would hit EOF. That would push the user to pass the pasted redirect address or the client secret as an argument, which ends up in the transcript and in shell history. Beyond that, the rule says what not to print but not what the script may print. For a throwaway script the usual debugging moves leak secrets:
  - printing a response body (the token endpoint's body *is* the tokens);
  - an unhandled exception that shows the request;
  - `http.client` debug output.

  Two more gaps: nothing stops the Lead from Reading the 0600 scratchpad files, and the client ID/secret file is never said to be deleted (only the refresh-token file is, at :95).
- proposal: Rewrite D2's safety rules:
  1. The user runs every step that reads input or touches the credential files in their own WSL terminal, outside Claude Code, never with `!`.
  2. The script writes its results to a file in the scratchpad, as an allow-list of HTTP status codes and the `error` / `error.errors[].reason` fields of Calendar responses. It never prints or writes a response body from `oauth2.googleapis.com`, and it catches every exception at the top and prints only the exception's class name.
  3. The Lead reads only that results file, and never Reads, cats or greps the credential files.
  4. Both credential files are created under `umask 077` and deleted at the end; the client ID and secret stay in the Cloud console for B-215.
  5. G2 states that revocation answered 200.

  The coordinator reports that D2 now follows this proposal; I have not re-read it.

### F-02 LLM02 | major | confidence high
- where: openspec/changes/investigate-google-calendar/design.md:40-42; research/architect-report.md:438
- evidence: "a Read and Edit deny rule for `~/.local/share/tq/google-calendar.json`, like the one for `notifier.toml`" / "One file per data home, so a test home and the real home each get their own calendar"
- why: ADR-47 places the credentials file in whatever `$XDG_DATA_HOME` is set, and names "a test home and the real home each get their own calendar" as a benefit. The test home (`~/.local/share/tq-test/tq/`) is the folder agents run `tq` against every day. Once the user connects it, a live refresh token sits at a path the planned rule does not cover. Any agent that Reads, greps or cats that folder while debugging would pull the token into a transcript. A Read deny also never covers Bash (`cat`, `uv run python -c`).
- proposal: In ADR-47 rule 4 and B-215's deny-rule item, use a glob rather than one path: `Read(**/google-calendar.json)` and `Edit(**/google-calendar.json)`, plus a Bash deny for commands that name `google-calendar.json`. Have the ADR say plainly that the deny rule limits the Read and Edit tools only, and that agents never run `tq calendar connect|sync|disconnect` without the user's request. Either remove "the test home gets its own calendar" from the reasons for the choice, or add a rule that the test data home is never connected.

### F-03 CWE-798 | major | confidence high
- where: scripts/secret_scan.py:108; tests/shared/unit/test_no_secrets.py:22
- evidence: "config.write_text(\"[extend]\\nuseDefault = true\\n\", encoding=\"utf-8\")" / "SECRET_SHAPES = (TOKEN_SHAPE, GITHUB_TOKEN, API_KEY, AWS_KEY, PRIVATE_KEY, HEALTHCHECK_URL)"
- why: This change starts the period in which real Google secrets exist on the machine: the client secret is created at the console step and stays for B-215. The repository is public. P1 shows that the gate's gitleaks run, on default rules only, has no Google-specific rule:
  - **The refresh token** (`1//0` followed by 99 characters) is not caught at all: "no leaks in 1 files", exit 0.
  - **The client secret** (`GOCSPX-` followed by 28 characters) is caught only by `generic-api-key`, because the line was a `client_secret =` assignment. A bare value is untested: one pasted into prose, a table cell or a log line has no keyword next to it and may pass.

  `test_no_secrets.py` has no Google shape either, and `.gitignore` has no entry for the console's downloaded `client_secret_<id>.json` or for `google-calendar.json`. So a refresh token committed anywhere passes both gates. That covers a spike result pasted into `design.md`, a credentials file copied into a fixture, or a debug line.
- proposal: Before the spike, not with B-215:
  1. Add two shapes to `test_no_secrets.py`: `GOOGLE_CLIENT_SECRET = re.compile(r"GOCSPX-[A-Za-z0-9_-]{20,}")` and `GOOGLE_REFRESH_TOKEN = re.compile(r"\b1//0[A-Za-z0-9_-]{40,}")`.
  2. Add the same two as `[[rules]]` in the config that `scripts/secret_scan.py` writes, keeping `useDefault = true`.
  3. Add `client_secret*.json` and `google-calendar.json` to `.gitignore`.
  4. Rerun P1 with the bare values as well, which should now be caught.

  The proposal says no configuration or test files change, so this needs the Lead's scope call or a light-lane fix that lands first. Then drop the matching "secret-scan shapes" item from B-215 and record in ADR-47 that the shapes came from public documented prefixes, not from the spike's values (see F-04).

### F-04 CWE-532 | minor | confidence high
- where: openspec/changes/investigate-google-calendar/design.md:98-100
- evidence: "the first characters (the fixed prefix only) of the client secret and the refresh token, for B-215's secret-scan shapes."
- why: To read "the first characters", someone has to see the secret, or the script has to print part of it, which contradicts :92. "First characters" also gives no limit on how many characters go into a public `design.md`. After P1 and F-03 the shapes no longer need the spike at all.
- proposal: Record only Google's documented public prefixes. The script checks `secret.startswith("GOCSPX-")` and `token.startswith("1//")` and writes `true` or `false`, plus the lengths, to the results file, so the F-03 regexes are confirmed against the real values without printing any of them. No character of a real value is ever printed or committed.

### F-05 CWE-522 | minor | confidence medium
- where: research/architect-report.md:337-341 (ADR-47 rule 2)
- evidence: "The access token goes in an `Authorization: Bearer` header, never in a URL."
- why: `urllib.request`'s default `HTTPRedirectHandler` copies the request's headers to the redirect target, `Authorization` included, even when the target is another host. Google does not redirect these endpoints in normal use, so this is defense in depth. The rule also lets constructors take base URLs (rule 8) without requiring `https`.
- proposal: Add to ADR-47 rule 2:
  - `google_http.py` builds its opener with a redirect handler that refuses any 3xx;
  - it keeps the default verified TLS context (never `ssl._create_unverified_context` or `check_hostname=False`);
  - the production constants are `https://` URLs, and only tests pass `http://127.0.0.1` ones.

### F-06 ASVS V12 | minor | confidence medium
- where: research/architect-report.md:349-353 (ADR-47 rule 4)
- evidence: "It is refused when `st_mode & 0o077` is set or the user does not own it (as ADR-27 Part C)."
- why: A check by path followed by an open by path leaves a race window (CWE-367) and follows a symlink. Also, the file sits in the data folder that users zip or copy to share `tq.db`; the options table itself says the database "gets copied into bug reports". The token would go along.
- proposal: Open with `O_RDONLY | O_NOFOLLOW` and apply the owner and mode checks with `os.fstat` on the open descriptor. In ADR-47, and in the README setup section B-215 writes, warn that the data folder now holds a secret and must not be shared whole.

### F-07 LINDDUN: unawareness | minor | confidence medium
- where: research/architect-report.md:355 (ADR-47 rule 4)
- evidence: "`disconnect` revokes the token and deletes the file. It leaves the calendar in Google and says so."
- why: The rule does not say what happens when revocation fails, for example offline. If the file is deleted anyway, a live token stays valid at Google for up to six months with no local trace. Leaving the calendar also leaves every pushed task title in Google.
- proposal: Spell out the order in rule 4: revoke first. On failure, keep the file, exit 1 with one line naming the manual revoke page, and delete only after revocation succeeds. The `disconnect` text tells the user that the titles stay in the "tq" calendar until they delete it in Google.

### F-08 NIST SSDF PW.8 | minor | confidence medium
- where: research/architect-report.md:459 (ADR-47 N-2)
- evidence: "N-2. QS-05: no test reaches Google; the fixtures already pin `XDG_DATA_HOME`."
- why: "No test reaches Google" is a design intent that nothing enforces. A test that forgets to inject the fake HTTP object, run on a machine where a real credentials file exists in the pinned home, would make real requests.
- proposal: Add to ADR-47's "Must change" an autouse fixture in the shared test `conftest.py` that refuses any `socket.connect` to a non-loopback address during the suite, with a fitness test showing that it fires.

## Probes proposed

- **P1: do gitleaks' default rules catch Google's secret shapes?** Run by the coordinator's agent, with fake random values, each shape in its own throwaway repository.
  - Client secret line: caught, rule `generic-api-key`, exit 1. It matched on the `client_secret =` keyword; the bare value was not tested.
  - Refresh token line: not caught, exit 0.

  This confirms F-03 and raises its confidence to high.
- **P1b (new, after F-03's fix):** the same setup as P1, with three files: the bare `GOCSPX-…` value alone on a line, the bare `1//0…` value alone on a line, and a JSON file shaped like the console's download (`{"installed": {"client_secret": "<fake>"}}`). Run `uv run python scripts/secret_scan.py --root "$P"` and `uv run pytest tests/shared/unit/test_no_secrets.py` against them. Each file should give a finding; one that passes shows the new rules are too narrow.
- **P2: does `!` give a script interactive stdin?** Not run. It needs the user's own prompt, and D2 reportedly no longer uses `!` steps, so its answer decides nothing. Dropped.

## Not covered

- B-215's code, which does not exist yet. Every check of ADR-47's rules in real code waits for that change's own security review (RK-54 names its PROPOSE).
- Google's own controls: the scope's sensitivity class, the unverified-app screen, the token lifetime. The spike settles these, and none is a tq weakness.
- `research/expert-report.md`, beyond what the draft cites from it.
- The revised D2 that the coordinator reports; I have not re-read it.
- The prompt-hook timing (RK-01), which is outside the security lane.

## Seen in passing

- solution architect: rule 4's "refused under `/mnt`" needs the same path resolution as ADR-27 Part C, or a symlinked data folder slips past it.
- UX reviewer: the expected "This site can't be reached" page also needs the line "copy the whole address, it is used once".

Widened to:
- .gitignore: whether the repository already ignores a downloaded client JSON or a credentials file (F-03).

## Work record
- backlog: B-166
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 minor, F-05 minor, F-06 minor, F-07 minor, F-08 minor
## Decisions

F-01: accepted, fixed in investigate-google-calendar
F-02: accepted, fixed in investigate-google-calendar
F-03: accepted, fixed in investigate-google-calendar
F-04: accepted, fixed in investigate-google-calendar
F-05: accepted, fixed in investigate-google-calendar
F-06: accepted, fixed in investigate-google-calendar
F-07: accepted, fixed in investigate-google-calendar
F-08: accepted, fixed in investigate-google-calendar
