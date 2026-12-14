# Acceptance: connect-google-calendar

## Outcome

You can now connect tq to Google Calendar, and disconnect it, from your WSL terminal.

- `tq calendar connect --client-file PATH` reads the Desktop OAuth client you downloaded from
  the Google Cloud console and keeps the client in tq's data folder. It prints a sign-in link
  and waits up to 5 minutes. Then it creates a calendar named "tq" and saves the sign-in to an
  owner-only file. The browser's redirect reaches tq on 127.0.0.1. If the browser shows an
  error page instead, you paste the address from its address bar.
- `tq calendar connect` with no option signs in again with the stored client.
- `tq calendar disconnect` ends the sign-in at Google and deletes the saved sign-in. tq keeps
  the client, and the calendar stays in Google.
- Each failure says what happened, that tq is not connected, and what to do next. Nothing is
  saved on a refusal.
- No task is sent yet: sync-google-calendar (B-224) does that.
- The agents' settings now refuse to read or edit the sign-in file or a downloaded client
  file. CLAUDE.md and the profile say agents never read, print or copy them.

To try it with your own account: follow the README's "Google Calendar" section, then run
`tq calendar connect --client-file <path>` in your own terminal. Agents never run it on your
data.

## Demo

Recorded 2026-12-14T15:56Z on a throwaway data home with a fake Desktop client. No sign-in
completes and no request reaches Google, so the success path is not shown; its texts are in
the delta spec's scenarios, which the behavior tests run against a fake Google.

```
$ tq calendar --help
usage: tq calendar <connect|disconnect> [options]

Connect a Google calendar for your tasks, or disconnect it.

options:
  -h, --help  show this help message and exit

  connect [--client-file PATH]  sign in to Google and create the calendar "tq"
  disconnect                    end the sign-in; tq keeps the client
[exit 0]

$ tq calendar disconnect
tq is not connected to Google Calendar; nothing to do.
[exit 0]

$ tq calendar connect
tq: tq has no Google client yet. Give the client file you downloaded from the Google Cloud console: tq calendar connect --client-file <path>.
[exit 1]

$ tq calendar connect --client-file /etc/hostname
tq: The client file is not a Google OAuth client file. Download the client's JSON from the Google Cloud console.
[exit 1]

$ printf "http://127.0.0.1:1/?state=wrong&code=x\n" | tq calendar connect --client-file fake-desktop.json   # a pasted address from another sign-in
tq will later send the titles and due times of your open tasks to a Google calendar named "tq"; edits made there will be overwritten.
Open this link in your browser and sign in:
https://accounts.google.com/o/oauth2/v2/auth?client_id=123456789012-abcdefghijklmnopqrstuvwxyz012345.apps.googleusercontent.com&redirect_uri=http%3A%2F%2F127.0.0.1%3A<port>&response_type=code&scope=https%3A%2F%2Fwww.googleapis.com%2Fauth%2Fcalendar.app.created&state=<random>&code_challenge=<random>&code_challenge_method=S256
Waiting for the sign-in (up to 5 minutes). If the browser then shows an error page, paste the address from its address bar here: 
tq: That address comes from another sign-in, so tq is not connected. Run tq calendar connect again and paste the address of this sign-in.
[exit 1]

$ ls -A <data home>/tq
[exit 0, no file: a refused connect saved nothing]
```

Every command ran as `XDG_DATA_HOME=<a fresh temporary folder> tq ...`. The random `state`,
challenge and port are masked.

## Gates
Last full gate run, 8 of 8 passed (logs /tmp/gates-29d37dlh; the `fixes` run /tmp/flow-3lt84x37, 7 of 7 steps):

- uv sync: Checked 70 packages
- ruff check: All checks passed!
- ruff format --check: 1288 files already formatted
- mypy: Success: no issues found in 205 source files
- secret scan: no leaks in 1444 files
- pytest --cov: 7547 passed in 57.75s; TOTAL 9992 statements, 0 missed, 2578 branches, 0 partial, 100%
- traceability: Traceability OK: every checked spec scenario has a Gherkin scenario.
- openspec validate: Totals: 17 passed, 0 failed (17 items)

QA pack (`fixes` run): 274 scenarios: 274 passed, 0 known, 0 failed, 0 fixed? in 268 s (every scenario outside the slow set; slow set run: QA-153, QA-127, as a change selects real-clock). Defects: 0 open, 0 blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| ux-reviewer (2 runs) | opus / medium | 9 (2 major, 7 minor) | 6 | 0 | 3 (E1, E2, E3) | 0 |
| solution-architect review (2 runs) | opus / medium | 7 (4 major, 3 minor) | 5 | 1 (B-233) | 1 (6a) | 0 |
| prompt-auditor (2 runs) | opus / high | 8 (2 major, 6 minor) | 7 | 0 | 1 (E5) | 0 |
| code-reviewer (2 runs) | opus / high | 16 (2 major, 14 minor) | 15 | 0 | 1 (E1, shared with UX F-01) | 0 (one observation dismissed, below) |
| subject-matter-expert (spec pass at PROPOSE, demo) | opus / medium | 11 (2 major, 9 minor); the demo's 3 (all minor) | demo: 0; PROPOSE: settled before G1 | demo: 1 (B-235) | demo: 1 | demo: 1 (repeats B-223) |
| security-architect | opus / medium | PROPOSE record: 6 (1 major, 5 minor); work table: 14 (4 major, 10 minor) over 2 runs | 6 | 0 | 0 | 0 |
| spec-reviewer | opus / medium | 13 (5 major, 8 minor) | 13 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects (R-85: 274/274); D-14 verified (B-230) | 0 | observations to B-234 | 0 | 0 |

Notes on the table: the solution-architect has 3 runs in the work table; the 2 review runs are shown, and the 7 findings are the work table's total. The security-architect's second run (the 8 findings the work table counts beyond the PROPOSE record's 6) and the subject-matter-expert's PROPOSE findings (8 of its 11) were triaged at PROPOSE, before G1: their fixes are in the proposal, design and delta spec you approved at G1, and one went to the backlog (B-232). The security record keeps the 6 findings of the run it records. Their one-by-one dispositions were in the G1 brief and are not repeated here.

## Findings
Round 1 escalations, answered 1a to 5a by the user at 15:12Z (all fixed):
- E1 (code-reviewer F-01 major, ux-reviewer F-01 major, escalate): the hint for a damaged credentials file named `connect --client-file`, which refused the same way; answered 1a, fixed (`connect --client-file` replaces a damaged file; one sentence and one scenario).
- E2 (ux-reviewer F-05 minor, escalate): prompt wording "If the browser then shows an error page, paste the address from its address bar here:"; answered 2a, fixed.
- E3 (ux-reviewer F-06 minor, escalate): intro says edits made there will be overwritten until sync ships; answered 3a, fixed.
- E4 (test-engineer run 6a F-01 minor, escalate): scenarios say "standard error is `tq: ...`" while the prompt is also on standard error; answered 4a ("the last line of standard error is"), fixed.
- E5 (prompt-auditor F-03 minor, escalate): safety line "never run tq calendar" versus the gate's end-to-end tests and the QA runner on throwaway homes with a fake client; answered 5a (allowed for both, written into the line), fixed.

Round 2 escalation, answered 6a by the user at 15:51Z (fixed):
- E6 (solution-architect review F-01 major, escalate): `sign_in_minutes` in domain/calendar_auth put hashlib, base64 and urllib.parse on every command's start-up path (about 3.3 ms on `tq list`); answered 6a, helper moved to domain/calendar_client, start-up check watches hashlib, RK-01 line.

Round 1 other findings:
- ux-reviewer F-02 major, auto-fix (A4: disconnect 5xx and other 4xx texts); F-03, F-04, F-07, F-08 minor, auto-fix (A9, README PATH, A8, README term).
- solution-architect review F-01 major (ADR-49 and ADR-47 access mechanism), F-02 major (trace kind kept), F-03 major (termios import inside flush_terminal), F-04 minor (ssl fitness test): auto-fix. F-05 minor (split cli/calendar.py): backlog B-233.
- prompt-auditor F-01 major (never-read sentence), F-02 major (hint rule wording), F-04 to F-06 minor (rule pointer, storage list, failures.py pointer): auto-fix.
- code-reviewer F-02 major, F-03 to F-11 minor: auto-fix (test-weakness findings F-03 to F-06 confirmed by mutations M1 to M4, all survived before the fix).

Round 2 findings (all auto-fixed unless noted):
- ux-reviewer F-01 minor: creation answer 200 without a calendar ID; fixed (CalendarIdMissingError).
- prompt-auditor F-01 minor (termios allowance wording, test added), F-02 minor (CLAUDE.md "that file" wording).
- solution-architect review F-02 minor: no test confines termios (same test).
- code-reviewer F-01 to F-05 minor: random suffix named, flush test split (mutation caught), dead `message` attribute, missing-id text, calendar_redirect uses os_reason.
- code-reviewer, seen in passing, dismissed: SHORT_CODE allows capitals; harmless, Google's codes are lower case.
- test-engineer run 6a F-02 minor, dismissed: "Connect without the network" uses a closed loopback port and the timeout path is unit-tested only; intended.
- subject-matter-expert (demo) F-01 minor, escalated: a pasted address with a wrong state ends the connect while the listener keeps waiting (needs the scenario "A pasted address from another sign-in is refused" changed), with the seen-in-passing "tq: tq has no Google client yet" (program named twice, pinned by a scenario). Went: Decisions for you, item 3.
- subject-matter-expert (demo) F-02 minor idea, backlog B-235 (a read-only `tq calendar status`). F-03 minor idea, dismissed: repeats B-223 (open the link in the browser).
- Note for B-224 (sync): Google may not return a new refresh token on a second consent without prompt=consent; unverified, the user's first reconnect shows it. Class backlog-note, repeats B-224.
- Probes (task 7.5): P1 deny rules refused Read and Write of a google-calendar.json, its .tmp and a client_secret_x.json, and Bash; Grep and Glob not probed (no such tool in the session). P4 listener binds 127.0.0.1 only, answers a wrong path or state with 400, is not reachable on the host IP, closes on Ctrl-C and prints no code. P5 a FIFO client file is refused at once.

Process findings:
- P-01 minor process: the Lead edited design.md between the test engineer's report and the red task's check (twice: groups 3-4 and run 6a); the diff against the snapshot showed only the Lead's edits. Rule: edit the design after the red task's check. Went: no item; the fingerprint check caught both, and the next retro weighs a lesson.
- P-02 minor design: the design was not ready on two text rules (no source string names the program; no text below the cli names a command); found at group 2; fixed in design and tasks, one test-engineer follow-up run. Went: fixed in the design (and then superseded by C-fixes).
- P-03 minor tooling: ruff's isort classed `tq.*` imports of not-yet-existing modules as third-party; `known-first-party = ["tq"]` added to pyproject.toml. Went: fixed in pyproject.toml (listed under watched paths).
- P-04 minor process: test-engineer run 6a passed its 10-minute box (10.4 min; cause: 42 scenarios, not a hang); a feature of 40+ scenarios is two runs. Went: no item; the next retro weighs a lesson for the BUILD briefs.
- P-05 minor process: the Lead ran `tq --help` without `XDG_DATA_HOME` once (denied by auto mode; rerun on a throwaway home). Went: no item; the auto-mode rule caught it, and CLAUDE.md's Safety section already states the rule.
- P-06 minor process: a test-engineer run (8.2, part A) stopped early, "cut by the time box" after 2.5 minutes; split in two runs. Went: no item; the next retro weighs it with P-04.
- P-07 minor process: the last step of the `fixes` run (the diff since the review) failed only because its output folder did not exist (the Lead's slip; G2 does not use that diff). Went: no item (one-off).
- P-08 minor process: the architect's round-2 major came from a round-1 fix the Lead designed (A7); the start-up check now watches hashlib. Went: no item (fixed by the check).
- P-09 minor process: the work table's footer counts 1 run without a record. The only row with no task and no finding is `no item | test-engineer | 1 run | $0.20 | 3 files`: that run is the likely one, but the table does not name it, so it is unconfirmed. It is counted as the Lead's finding, since a brief without the backlog line would explain both the missing item and the missing record. Went: no item.

Watchdog: it ran for every unattended stretch; no notice failed except one the Bash deny rule refused because its text named the credentials file (resent without the name).

Reinstalls: none

## Security
No blocker: the security review record 2026-12-14-connect-google-calendar.md has no blocker; its 1 major and 5 minor findings are fixed, and its Decisions section reads accepted, fixed.

## Maker edits to watched paths
Changed (`git diff --stat`, 2 files changed, 296 insertions(+)):
- pyproject.toml: 5 insertions (`known-first-party = ["tq"]`, P-03)
- tests/shared/unit/test_architecture_rules.py: 291 insertions

New: none.

## Decisions for you

1. **ADR-49, the sign-in listener (proposed).** It amends ADR-47 rules 2, 3, 4 and 9: a
   one-request listener on 127.0.0.1 raced against a pasted address, plain `http.client`
   for Google (rule 12), and the deny rules for the secret files. I recommend accepting it,
   because the code, the tests and the probes P1, P4 and P5 follow it. "accept" accepts it.
2. **Risk register changes from this change's reviews.** "accept" applies them:
   - RK-58 (new): a sign-in address with a used code could reach the shell's history if a
     paste ends just as the browser's redirect wins. Low likelihood and impact. Reduced by
     flushing pending terminal input (ADR-49 rule 3e); the code is single-use and bound to
     an in-memory PKCE verifier.
   - RK-01 (start-up time), mitigation +: the start-up check keeps the network, socket,
     `termios` and `hashlib` modules off `tq list` and `tq watch --once`.
   - RK-21 (the notifier's secret file), mitigation +: the calendar's sign-in file now
     exists, owner-only; its deny rules are your settings (ADR-49 rule 9).
   - RK-54 (the stored Google token), mitigation: the deny rules now cover Read, Edit and
     Bash, for `google-calendar.json*` and `client_secret*.json`.
3. **Two connect texts the demo review questioned.** Both are pinned by scenarios, so
   changing them is a contract change:
   - (a) A pasted address from an earlier sign-in ends the connect, so you must sign in
     again. The browser path ignores such a request and keeps waiting. The likely case is an
     error tab left open from a timed-out attempt. Refusing the code and asking again would
     still be safe (OAuth only requires that the code is refused).
   - (b) "tq: tq has no Google client yet. …" names the program twice. Proposed: "tq: No
     Google client is set up yet. …".

   I recommend a backlog item for both (small, $5-10, 20-40 min), placed before
   sync-google-calendar. The change is already over its estimate, nothing is sent to Google
   yet, and today's behavior costs at most one rerun. Say "fix now" to change them in this
   change instead: one more build round, about $6-10 and 30 minutes.

## Team cost
Harvest: skipped one workflow agent run (not read): 36d46c92-c483-4670-b7ed-e6aaed74d2ed/subagents/workflows/wf_042a029b-f92/agent-a2d9ba69b0da9472f.jsonl is a workflow agent run.

Agent cost, change connect-google-calendar (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 5,865,209 | 3.72 | 1.86 |
| devops-engineer | claude-sonnet-5-5 | medium | 1 | 258,388 | 0.11 | 0.11 |
| drafter | claude-sonnet-5-5 | medium | 6 | 6,729,938 | 3.12 | 0.52 |
| general-purpose | claude-sonnet-5-5 | medium | 3 | 1,414,387 | 0.73 | 0.24 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,753,189 | 1.61 | 0.81 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 4,217,409 | 0.27 | 0.27 |
| security-architect | claude-opus-5-5 | medium | 2 | 1,089,493 | 1.59 | 0.80 |
| software-engineer | claude-sonnet-5-5 | medium | 9 | 12,435,196 | 3.88 | 0.43 |
| solution-architect | claude-opus-5-5 | medium | 3 | 2,466,828 | 2.92 | 0.97 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 170,959 | 0.47 | 0.47 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 1,083,824 | 1.61 | 0.54 |
| test-engineer | claude-sonnet-5-5 | low | 13 | 23,558,517 | 7.50 | 0.58 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 665,816 | 1.16 | 0.58 |

Total 28.69 over 48 runs

Lead session (First call: 50,852 tokens of context), run 358832c1-2144-4252-8373-1551ef97bd86:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 118,737,173 | 39.31 | 39.31 |

Total 39.31 over 1 runs

Change KPIs, as printed:

```
- Time-box overruns: 2%, 1 of 48 runs: met (≤ 10%); over: test-engineer 10.4 min (box 10)
KPIs of connect-google-calendar (targets: docs/team/kpis.md)
Lead: $39.05, this change's part of session 358832c1 ($39.31 in all)
- Turnaround: 143 min from G1, estimate 30-85: not met
- Cost per change: $67.75 (agents $28.69, Lead $39.05), estimate $16-38: not met
- Escaped defects: counted at retros, once found
- QA pack time: 268 s, the median of 1 qa-end pass: not met (≤ 150 s)
- QA engineer time: 4.1 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 58%: not met (≤ 40%)
- Time-box overruns: 2%, 1 of 48 runs: met (≤ 10%); over: test-engineer 10.4 min (box 10)
```

KPIs not met:
- Turnaround 143 min (estimate 30-85) and Cost $67.75 (estimate $16-38): two VERIFY rounds with two escalations the team waited on (15:12Z and 15:51Z answers), 8 task groups and a context compaction of the Lead mid-change.
- QA pack time 268 s (target 150 s): the pack's 274 scenarios run one after another; no open item (B-110 and B-118, which cut QA's wall time, are done).
- Lead's share 58% (target 40%): the Lead's triage and design edits over two review rounds and the compaction.

Agent work, change connect-google-calendar (USD, API list-price equivalent):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-215 | code-reviewer | 2 | 3.72 | - | 16 (2 major, 14 minor) | 0 |
| B-215 | devops-engineer | 1 | 0.11 | - | - | 1 |
| B-215 | drafter | 6 | 3.12 | 1.1, 1.2, 2.1, 2.2, 3.1, 3.2, 4.1, 5.1, 5.2, 6.1, 8.1, 8.2, 8.3 | - | 21 |
| B-215 | general-purpose | 3 | 0.73 | 7.2, 7.3, 7.4 | - | 0 |
| B-215 | prompt-auditor | 2 | 1.61 | - | 8 (2 major, 6 minor) | 0 |
| B-215 | qa-engineer | 1 | 0.27 | - | - | 9 |
| B-215 | security-architect | 2 | 1.59 | - | 14 (4 major, 10 minor) | 0 |
| B-215 | software-engineer | 9 | 3.88 | 1.1, 1.2, 2.1, 2.2, 3.1, 3.2, 4.1, 5.1, 5.2, 6.1, 8.3 | 6 (3 major, 3 minor) | 48 |
| B-215 | solution-architect | 3 | 2.92 | - | 7 (4 major, 3 minor) | 0 |
| B-215 | spec-reviewer | 1 | 0.47 | - | 13 (5 major, 8 minor) | 0 |
| B-215 | subject-matter-expert | 3 | 1.61 | - | 11 (2 major, 9 minor) | 0 |
| B-215 | test-engineer | 12 | 7.30 | 1.1, 1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 4.1, 4.2, 5.1, 5.2, 5.3, 6.1, 8.2 | 9 (9 minor) | 80 |
| B-215 | ux-reviewer | 2 | 1.16 | - | 9 (2 major, 7 minor) | 0 |
| B-230 | drafter | 1 | 0.80 | 8.1, 8.2, 8.3 | - | 5 |
| B-230 | qa-engineer | 1 | 0.27 | - | - | 9 |
| no item | test-engineer | 1 | 0.20 | - | - | 3 |

Total 28.69 over 48 runs; 1 run without a record (named under Findings, P-09).

Estimate against the actuals (design.md, Estimate):
- Size: large (7 task groups, more than 20 files, a decision draft); actual 8 task groups, 48 agent runs, well over 20 files: inside (large).
- Cost: estimate $16-38; actual $67.75 (agents $28.69, Lead $39.05): outside, above.
- Time: estimate 30-85 min from G1 to G2; actual 143 min: outside, above.

## Tier changes
None.

Reply "accept", or say what to change.
