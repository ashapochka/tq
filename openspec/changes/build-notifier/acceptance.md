# Acceptance: build-notifier

## Outcome
The team now tells you when it needs you, on your phone (Telegram) and on the Windows
desktop. `uv run python scripts/notify.py send --title ... --text ...` sends a notice, and
the Lead sends one at every gate, escalation and blocked run, and at the end of every
long task, as CLAUDE.md and the lifecycle skill now say. A Claude Code `Notification` hook
sends a short fixed notice when the session asks a permission or a question, or sits idle
(never the prompt's text). While the team works without you, `notify.py watch` pings a
healthchecks.io check every 5 minutes. If the session dies or hangs (no tool activity for
30 minutes), the pings stop and healthchecks.io alerts you. When the Lead's notice says the
work ended, the watchdog stops and the check is paused, so a wait does not raise an alert.
The secrets stay in `~/.config/agent-team/notifier.toml` (owner-only, refused otherwise,
and denied to the agents' Read and Edit). No output or error contains them.

## Demo
Run against your real bot and check (ADR-27's spike), from this session:

```
$ uv run python scripts/notify.py send --title "Demo: build-notifier" --text "First real notice ..."
notice sent                                  # sent at 19:22:41; arrival: your report
$ claude -c "uv run python scripts/notify.py watch"    # a stand-in session (bash named claude)
watching session 1581106; pinging every 300 s           # first ping 19:22:50
$ kill 1581106                                          # the session dies at 19:23:04
the session ended; watchdog stopped                    # at its next tick, by 19:28:40;
                                                        # no ping, no pause; pid file removed
```

Expected next (QS-13): healthchecks.io marks the check down about 15 minutes after the last
ping (period 5 + grace 10), so at about 19:38, and alerts you by Telegram and email.
Your report at G2: "got a couple of toasts and a tg bot notification", so the Telegram
notice and the desktop toasts arrived (QS-12's exact times were not measured). The
healthchecks.io alert had not arrived when you accepted; you report it if it does not
come. Not seen: whether `idle_prompt` fires while agents run in the background (ADR-29's
hypothesis; left to use).

## Gates
```
uv sync                       Checked 24 packages
ruff check --no-cache         All checks passed!
ruff format --check           714 files already formatted
mypy                          Success: no issues found in 120 source files
pytest --cov                  4189 passed in 16.86 s; 100.00% branch coverage (5022 statements, 1198 branches)
check_traceability.py         Traceability OK
openspec validate --all       16 passed, 0 failed
7 of 7 gates passed
```
QA (before the fixes, L-34): R-39 smoke 3 of 3; `qa-end` pack 205 of 205 in 168 s. After
the fixes (the `fixes` task): pack 205 of 205 in 172 s; 0 open defects.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 6 (2 major, 4 minor) | 5 | 0 | 1 (answered at G1) | 0 |
| code-reviewer (2 runs) | opus / high | 21 (6 major, 15 minor) | 19 | 0 | 2 (round 2's majors) | 0 |
| prompt-auditor (2 runs) | opus / high | 9 (1 major, 8 minor) | 9 | 0 | 0 | 0 |
| qa-engineer (1 run) | haiku / high | 0 | 0 | 0 | 0 | 0 |
| architecture review | - | did not run: no TRIGGER | | | | |

## Findings
Architect (decide):
- F-01 stale-decision | major | ADR-27's watchdog "outlives the terminal" against your rule | auto-fix: ADR-29 extends ADR-27; ADR-27 gains a dated line at CLOSE
- F-02 fitness-gap | major | a ping after the pause wakes the check | auto-fix: the stop waits for the watchdog's exit before the pause (ADR-29 rule 4), fitness test 3
- F-03 fitness-gap | minor | RK-21 overstated the deny rule | auto-fix: RK-21 says Read and Edit only
- F-04 fitness-gap | minor | no quality scenario for the notifier | auto-fix: QS-12, QS-13 (proposed)
- F-05 undocumented-decision | minor | which notices pause | escalated at G1, you approved; changed later by the prompt audit's F-01
- F-06 layer-leak | minor | a toast that imports the product | auto-fix: own toast module, fitness test 5

Code reviewer, round 1 (all auto-fixed; design D11):
- F-01 correctness | major | a stale pid file could make `stop` signal an unrelated process | `is_watchdog` checks the process's command line
- F-02 correctness | major | `http.client` protocol errors escaped unworded | mapped to `<service> could not be reached: <ClassName>`
- F-03 correctness | major | an idle prompt during background work stopped the watchdog | no hook stops it; the idle hook is silent while it runs
- F-04 test-weakness | major | the 15-minute idle rule's boundary untested | 899 s / 901 s tests; mutations `return last.exists()` and a 2 s shift both fail a test
- F-05..F-17 minor: the activity hook run in both branches (mutation fails a test); the idle-limit boundary (`>= limit` fails a test); the exact malformed-address text (mutation fails a test); hook timeout 90 s; usage errors in-process; `notify:` lines on standard error; other `stat` errors worded; numbers finite and above zero; `stop` stops first; the title cut to 256 characters; a plain loop and no `__defaults__` patch; shared test helpers; docs and the package docstring

Code reviewer, round 2 (on the fix diff):
- F-01 test-weakness | major | the subprocess hook test exits before reading standard input | escalated (Decisions 4); confirmed: the mutant `stdin = StringIO("")` survives
- F-02 correctness | major | one watchdog for all sessions silences a second session's idle notice | escalated (Decisions 5)
- F-03 contract-drift | minor | `http.client.InvalidURL` got the protocol wording | auto-fix: worded as a malformed address, test red then green
- F-04 test-weakness | minor | the web helper could not see a missing `from None` | auto-fix: the helper checks `__suppress_context__`; removing `from None` fails 3 tests

Prompt auditor, round 1 (all auto-fixed): F-01 major (the idle hook stopped the watchdog during background waits; same fix as the code reviewer's F-03); F-02..F-07 minor (a test for "long", the full `send` command in CLAUDE.md, one go-ahead list, the `adhoc` title, the G2 line, the Notices label).
Prompt auditor, round 2 (auto-fixed): F-01 minor (CLAUDE.md's title said `<task>`; now the change name or `adhoc`); F-02 minor (the G2 template now names the watchdog line). Seen in passing: tasks.md's stale idle-hook line, fixed.

Makers: test engineer F-01 minor (the token pattern matched uv.lock's sha256 digests; narrowed), F-02 minor (the healthchecks wording unstated; the design states it), run B's three wording doubts (the design states them). Software engineer: run 1's gap (non-number and unreadable settings; tests then code); run 2's test-dispute (the fake server answered `{}`; upheld, test fixed); run 3's flaky stop test (fixed; 20 of 20 serial runs pass).

Process (minor): the `red` task reported collection errors as unexpected (B-94's known gap), checked by hand three times; the Lead's brief to test-engineer D asked for a loop its guard denies (the Lead ran it); software-engineer run 4's gates failed on a QA log heading the Lead wrote with `(HEAD d5950ec)` after `working-tree` (fixed). No run overran its time box.
Notices: this change was built before the notifier existed, so no watchdog covered its unattended stretches; the first real notice went out at 19:22:41. No notice failed.

## Maker edits to watched paths
- `tests/unit/test_qa_files.py` (1 insertion, 12 deletions): the test engineer moved `tracked_files()` to `tests/support/repo_files.py` for `test_no_secrets.py`, as task 3.1 says. No check was loosened.
- New: none.

## Decisions for you
1. **ADR-29 "Notices and the watchdog" (proposed).** I recommend accepting it: it is what you approved at G1 and what the code and tests enforce (fitness tests 1 to 5). ADR-27 gains a dated line pointing to it.
2. **Risk register.** New RK-23 "the session lookup finds the wrong process" (medium/medium) and RK-24 "unwatched unattended work" (medium/low). RK-21's mitigation changes to: API key, deny rule for Read and Edit only, the hook never forwards the prompt's text, `test_no_secrets.py`. I recommend accepting all three: they describe what was built.
3. **Quality scenarios QS-12** (a wait reaches your phone within about a minute) **and QS-13** (a dead session is alerted in about 15 minutes, a hang in about 50, nothing while waiting), proposed in `drivers.md`. I recommend accepting them; the arrival times you report set whether QS-12 holds.
4. **Round 2's F-01: the subprocess hook test cannot fail for what it is named after** (major, confirmed by mutation). I recommend fixing it before CLOSE: one test with a settings file and the fake Telegram server, piping a permission prompt and checking the one notice sent (about 5 minutes, about $1). Reply "fix F-01, then accept".
5. **Round 2's F-02: one watchdog serves every session.** The state folder is shared by all your Claude Code sessions. If two team sessions run at once, a watchdog started by one keeps the other's idle notice silent, and the other's `send` stops the first one's watchdog and pauses the check. I recommend accepting this for now as a stated limit (one team session at a time; a line in ADR-29's consequences) and adding B-120 "one watchdog per session: the pid file records its session, the hook and `send` act only on their own" (medium, $8-15, 30-60 min). Its trigger: before you run two team sessions at once. If you already do, say so and I will fix it in this change instead (it changes ADR-29 rule 3 and design D11.3).
6. **The demo, from you:** when did the 19:22:41 notice reach your phone, and with a sound? Did a "needs a permission" or "waits for you" notice arrive during this session? When the healthchecks.io alert for the killed stand-in session arrives (about 19:38), its time. After the alert I will start and stop a watchdog once, so the check is up and paused again.

## Team cost
Agent cost, change build-notifier (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,020,453 | 2.42 | 1.21 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 491,607 | 0.94 | 0.47 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 282,596 | 0.01 | 0.01 |
| software-engineer | claude-sonnet-5-5 | medium | 5 | 4,818,812 | 1.75 | 0.35 |
| solution-architect | claude-opus-5-5 | medium | 1 | 487,252 | 0.99 | 0.99 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 4,124,916 | 2.09 | 0.35 |

Total 8.20 over 17 runs. Two runs (test-engineer F, software-engineer 5) ended after this
harvest and are not in it; the CLOSE harvest adds them.

Lead session (this whole session, PROPOSE included): claude-opus-5-5, high, 43,100,045 tokens, $15.36. First call: 45,632 tokens of context.

Agent work, change build-notifier

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-112 | code-reviewer | 2 | 2.42 | - | 21 (6 major, 15 minor) | 0 |
| B-112 | prompt-auditor | 2 | 0.94 | - | 9 (1 major, 8 minor) | 0 |
| B-112 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-112 | software-engineer | 5 | 1.75 | 1.2, 2.2 | 2 (1 major, 1 minor) | 21 |
| B-112 | solution-architect | 1 | 0.99 | - | 6 (2 major, 4 minor) | 0 |
| B-112 | test-engineer | 6 | 2.09 | 1.1, 2.1, 3.1 | 5 (5 minor) | 34 |

Estimate against actuals: size large (as estimated). Cost $23.56 (agents $8.20 + Lead $15.36)
against $22-40: inside. Time from G1 (18:28) to this report (about 19:35): about 67 minutes
against 70-140: just under the range.

## Tier changes
None.

## Your answer (G2, 2026-12-02)
"in general accept, keep going": decisions 1 to 3 accepted as recommended; decision 4
fixed before CLOSE (test-engineer run G rewrote the test with a settings file and the fake
Telegram server; the mutant `stdin = StringIO("")` now fails it; the gates passed again);
decision 5 accepted as a stated limit in ADR-29's consequences, with B-120 added.
