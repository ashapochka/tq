# Acceptance: add-agent-logging

## Outcome

You, or an AI agent helping you, can now see afterwards what a `tq` command did, without
running it again. Set `TQ_TRACE=1` and every command appends one JSON line to
`~/.local/state/tq/trace.jsonl` (or to an absolute path you give in `TQ_TRACE`). Each line
holds the command, its option names, the task IDs, a count of the other words, the exit
status, the data folder it ran against and, for a refusal or a crash, the exact message
you saw (a crash also gets the code locations inside tq). Task titles and other free text
are never kept, and a file tq creates is readable by you only. `tq watch` adds a start
line and a line for each check that fails because the database is busy. With `TQ_TRACE`
unset nothing changes: `tq` loads none of the trace code. A trace that cannot be
written, or a value tq does not understand, gives one `tq: warning:` line after the
command's own output and never changes its result.

## Demo

Recorded 2026-12-14T11:56:14Z on throwaway data and state folders under the session
scratchpad (`$D` stands for that folder; the full transcript is
/tmp/claude-1000/s/526670312941/scratchpad/demo2.txt). Commands without `TQ_TRACE` write
nothing.

```
$ XDG_DATA_HOME=$D/data XDG_STATE_HOME=$D/state TQ_TRACE=1 tq add call the dentist about the crown --due tomorrow 10:00
added #2  call the dentist about the crown  (due Tue 15 Dec 10:00)
[exit 0]
$ ... TQ_TRACE=1 tq done 99
tq: There is no task #99.
[exit 1]
$ ... TQ_TRACE=1 tq list --frob
usage: tq list [-h] [--done | --bin]
tq list: error: unrecognized arguments: --frob
[exit 2]
$ ... TQ_TRACE=1 tq watch --once
[exit 0]
$ ls -l $D/state/tq/ && cat $D/state/tq/trace.jsonl
-rw------- 1 asher asher 972 Dec 14 13:56 trace.jsonl
{"v":1,"ts":"2026-12-14T11:56:14.864Z","run":"548f24628300","tq":"<version>","event":"exit","data":"$D/data/tq","cmd":"add","options":["--due"],"ids":[],"words":8,"exit":0}
{"v":1,"ts":"2026-12-14T11:56:14.926Z","run":"4755850c19c0","tq":"<version>","event":"exit","data":"$D/data/tq","cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}
{"v":1,"ts":"2026-12-14T11:56:14.986Z","run":"7661894a2a2d","tq":"<version>","event":"exit","data":"$D/data/tq","cmd":"list","options":["--frob"],"ids":[],"words":0,"exit":2,"error":{"kind":"usage"}}
{"v":1,"ts":"2026-12-14T11:56:15.049Z","run":"708d8b29414f","tq":"<version>","event":"exit","data":"$D/data/tq","cmd":"watch","options":["--once"],"ids":[],"words":0,"exit":0}
$ ... TQ_TRACE=true tq list
#1  -  Tue 15 Dec 09:00  buy milk
#2  -  Tue 15 Dec 10:00  call the dentist about the crown
tq: warning: TQ_TRACE is 'true', which is not understood; set it to 1 or an absolute file path to trace, or to 0 for no trace.
[exit 0]
$ ... TQ_TRACE=$D/missing/t.jsonl tq list
#1  -  Tue 15 Dec 09:00  buy milk
#2  -  Tue 15 Dec 10:00  call the dentist about the crown
tq: warning: cannot write the trace file '$D/missing/t.jsonl': no such file or directory; the command itself is not affected.
[exit 0]
```

The title "call the dentist about the crown" appears nowhere in the trace: only `"words":8`.

## Gates

The full gate run (`gates-final.log`), after the round-2 fixes:

- uv sync: Checked 70 packages
- ruff check: All checks passed!
- ruff format --check: 1238 files already formatted
- mypy: Success: no issues found in 189 source files
- secret scan: no leaks in 1392 files
- pytest --cov: 7107 passed in 56.40s, 100% branch coverage (TOTAL 9293 statements, 0 missed; 2436 branches, 0 missed)
- traceability: Traceability OK: every checked spec scenario has a Gherkin scenario.
- openspec validate --all --strict: 16 passed, 0 failed (16 items)

8 of 8 gates passed. An earlier full run after round 1 (the `fixes` task) also passed 8 of 8 with 7107 passed.

QA: the last `qa-end` is R-84: baseline unchanged; 265 scenarios: 265 passed, 0 known, 0 failed; run log check ok; defect check 0 open, 0 blocking. QA's runs came before the round-2 fixes, which changed only tests and docs. R-83 added 13 new scenarios (QA-258 to QA-270: 11 passed, 2 known) and found defect D-14.

Mutations: 8 single mutations the Lead ran for red checks and round-1 test fixes (the on_busy call and guard, the warning's flush, the busy callback, the frame cut, the crash's exit status, the encode branch), all caught; 1 worktree run for round 2 (code-reviewer F-02), caught.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 15 | 14 | 0 | 1 | 0 |
| solution-architect review (2 runs) | opus / medium | 7 | 7 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 5 | 4 | 0 | 1 | 0 |
| prompt-auditor (2 runs) | opus / high | 1 | 1 | 0 | 0 | 0 |
| qa-engineer (2 runs) | haiku / high | 1 | 1 | 0 | 0 | 0 |
| subject-matter-expert demo | opus / medium | 5 | 1 | 3 | 1 | 0 |

The spec reviews at PROPOSE (the spec-reviewer and the subject-matter-expert spec run) are in the proposal round (B-226 came from the latter's F-03, F-05 and F-06), not in this table. The ux-reviewer's seen-in-passing item (toast line order) was also auto-fixed and is not counted. The two architect items that were dismissed (below) are not counted as findings.

## Findings

Round 1:

- code-reviewer F-01 error-path major: a 5000-digit ID made the JSON encoder raise ValueError out of the trace: auto-fixed, caught with the reason "the line could not be encoded".
- code-reviewer F-02 contract-drift major: a dash-digit word after an option was kept as an option (`-1h`): auto-fixed (option-name rule); same as solution-architect F-01 and QA D-14.
- code-reviewer F-03 error-path major: a closed output pipe was traced as a crash: auto-fixed (exit 141, re-raised).
- code-reviewer F-04 minor: `when` kept IDs: auto-fixed.
- code-reviewer F-05 minor: watch's stop time missing on some ways out: auto-fixed (finally).
- code-reviewer F-06 test-weakness minor: the frame test: auto-fixed (mutation caught).
- code-reviewer F-07 test-weakness minor: substring steps: auto-fixed (parsed JSON; mutation caught).
- code-reviewer F-08 readability minor: the `tq` key: auto-fixed (a why-comment; a fitness test forbids the literal).
- code-reviewer F-09 readability minor: `_started`, the partial: auto-fixed.
- code-reviewer F-10 minor: CommandSummary re-export: auto-fixed.
- code-reviewer F-11 docs minor: ADR-48 and design drift: auto-fixed.
- code-reviewer F-12 docs minor: README file mode: auto-fixed.
- solution-architect F-01 major: same as code-reviewer F-02: auto-fixed.
- solution-architect F-02 stale-decision major: ADR-48 against the code: auto-fixed.
- solution-architect F-03 minor: trace helpers in exits.py: auto-fixed (moved to cli/trace_output.py).
- solution-architect F-04 minor: data path built in the service: auto-fixed (paths.data_folder).
- solution-architect F-05 minor: the frame cut can miss a new layer: auto-fixed (fitness test).
- solution-architect hypothesis "no HOME crashes": dismissed, `Path.home()` falls back to the password database (verified).
- ux-reviewer F-01 docs major: README mode: auto-fixed.
- ux-reviewer F-02 message-clarity minor: warning wording: escalated, the user chose 2a ("warning:" texts), fixed.
- ux-reviewer F-03 docs minor: README: auto-fixed.
- ux-reviewer F-04 docs minor: README: auto-fixed.
- ux-reviewer F-05 minor: "not a directory": auto-fixed.
- prompt-auditor F-01 minor: the storage.md surroundings sentence: auto-fixed (and the seen-in-passing ADR-48 TraceTarget).
- qa-engineer D-14 wrong major: option values traced as option names: fixed under add-agent-logging (QA-269 and QA-270 pass in R-84); it becomes verified after the commit.
- BUILD escalation (not a finding): the busy scenario needed a due task; the user chose 1a.

Round 2:

- code-reviewer F-01 test-weakness major: the broken-pipe test raises on write, so it never reaches the new `sys.stdout.flush()` in main (src/tq/cli/__init__.py:100); deleting that line would survive: second-round major, not fixed, escalated under Decisions for you (no backlog item).
- code-reviewer F-02 test-weakness minor: `_fits` matched closed fragments as subsets: auto-fixed by the test engineer; the mutation (a usage error with a message) was caught by "An unknown option is traced as a usage error" and by "An unknown command word is not kept in the trace".
- code-reviewer F-03 contract-drift minor: design D5 and tasks 1.3 and 2.2 stale: auto-fixed.
- solution-architect F-01 minor: ADR-48 rule 6 did not say the service builds the not-written text for an encode failure: auto-fixed (a sentence in rule 6).
- solution-architect F-02 minor: rule 2 "data folder" ambiguous and the `_LAYERS` guard missing from the fitness list: auto-fixed.
- solution-architect seen in passing: narrow the try in `Tracer._write` to `trace_line`: dismissed, a ValueError from the write side would then crash the command, against the requirement that a trace never changes the command's result.
- ux-reviewer rerun and prompt-auditor rerun: 0 findings.

Demo review (subject-matter-expert demo):

- F-01 surprise minor: `TQ_TRACE=true` and `false` are refused, while git accepts them: escalated (it needs a scenario change), under Decisions for you.
- F-02 term minor: `1` means stderr in git, a file in tq: auto-fixed (a README sentence).
- F-03 idea minor: show the trace's location: backlog B-227.
- F-04 idea minor: the IDs a command acted on: backlog B-227.
- F-05 idea minor: the local UTC offset: backlog B-227.

QA observations (not findings): the runner cannot pin the order of stdout and stderr (the e2e and feature tests do); the edge option shapes `-`, `--` and `-ab` are unpinned (unit tests cover `-50`, `-1h`, `-pizza`, `-p` and `--done=x`).

Process:

- Lead, process, minor: one test-engineer run ($0.13, 4 files, no item) ended without a work record. It was a run started without the work-record instruction or one that came back malformed: where it went: a minor process finding, no backlog item.
- Watchdog: it ran for every unattended stretch (started at apply, restarted after each notice). No notice failed.
- Time-box overruns: none (0 of 36 runs).
- Reinstalls: none.

## Maker edits to watched paths

Changed (`git diff --stat`): `tests/shared/unit/test_architecture_rules.py`, 1 file changed, +216 -1. These are the change's fitness tests: the lazy-loading probes, the imports of random-number modules, the traceback functions, the boundary table entry, the shared cli module, and the layer-package guard. New files: none.

## Decisions for you

1. **ADR-48, the trace's design** (proposed in this change: `TQ_TRACE` in the XDG state
   home, an allowlist of fields plus the error you saw, built in the domain, written by
   storage, loaded only when switched on). I recommend accepting it because the code, its
   fitness tests and two architecture reviews match it. "accept" accepts it.
2. **Risk register: RK-57 new, and RK-01 updated** (proposed by this change's
   architecture reviews). "accept" keeps both as written:
   - RK-57 "A shared trace carries what the user typed into a refused or crashing
     command": open, likelihood low, impact medium, mitigation accept (opt-in, owner-only,
     only option names, IDs and a count kept, the README says to read a trace before
     sharing it); review when connect-google-calendar (B-215) lands, when
     sync-google-calendar (B-224) adds HTTP details, or at the first shared trace that
     held a title.
   - RK-01 (start-up time) mitigation, one line added: "2026-12-14, add-agent-logging:
     trigger checked, `tq.service.tracing` joins the start-up path but loads `json` and
     `tq.domain.trace` only when `TQ_TRACE` asks; a fitness test keeps both off `tq list`
     and `watch --once` with tracing off".
3. **A test that cannot catch the loss of the broken-pipe fix** (code review round 2,
   F-01, major). Round 1 fixed `tq list | head -0` being traced as a crash: `main` now
   flushes its output inside its `try`, so a closed pipe is traced as exit 141. The test
   for it fails on the first `write`, so it never reaches that flush: deleting the flush
   line would leave every test green. The behavior is right today; only its guard is
   missing. A second-round major is not fixed without you (L-38). I recommend fixing it
   before the commit because it is one test (a stream that fails only on `flush`), proven
   by deleting that line, about $1 and 10 minutes. Reply "accept, fix F-01" for that;
   a plain "accept" puts it in the backlog instead.
4. **`TQ_TRACE=true` is refused, while git accepts `GIT_TRACE=true`** (demo review F-01,
   minor). Today `true`, `TRUE` or `false` give the one warning line and no trace, so
   an agent used to git may lose the trace of the run it wanted. Accepting `true` as `1`
   and `false` as `0` changes a spec scenario, so it is yours to decide. I recommend a
   backlog item (trigger: the first time someone sets `TQ_TRACE=true` and loses a trace)
   because the warning already names the fix (`set it to 1`) and the change is small to
   add later with B-226 or B-227. Reply "true now" to add it to this change instead
   (one scenario, about $2 and 15 minutes, then the gates and a review rerun).

## Team cost

Agent cost, change add-agent-logging (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,267,626 | 2.46 | 1.23 |
| drafter | claude-sonnet-5-5 | medium | 3 | 905,321 | 0.90 | 0.30 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 93,146 | 0.10 | 0.10 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 268,019 | 0.52 | 0.26 |
| qa-engineer | claude-haiku-5-5 | high | 2 | 4,413,593 | 0.36 | 0.18 |
| software-engineer | claude-sonnet-5-5 | medium | 5 | 8,503,142 | 2.50 | 0.50 |
| solution-architect | claude-opus-5-5 | medium | 3 | 2,104,706 | 2.57 | 0.86 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 201,475 | 0.49 | 0.49 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 580,909 | 1.15 | 0.38 |
| test-engineer | claude-sonnet-5-5 | low | 12 | 13,413,350 | 4.53 | 0.38 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 722,443 | 1.07 | 0.54 |

Total 16.66 over 36 runs. Lead session b6d9d2aa: $25.62 in all, $25.40 of it this change's part. First call: 47,269 tokens of context.

Change KPIs (targets: `docs/team/kpis.md`):

- Turnaround: 103 min from G1, estimate 25-40: not met. Cause: two review rounds, two escalations that waited for the user's answers, and a compaction of the Lead's session.
- Cost per change: $42.05 (agents $16.66, Lead $25.40), estimate $19-26: not met. Cause: the Lead's part ($25.40) is most of it, from two review rounds triaged and the docs fixed in the Lead's context, and the re-reads after the compaction; the estimate was low for 29 scenarios, ADR-48 and two new storage boundaries.
- Escaped defects: counted at retros, once found
- QA pack time: 165 s, the median of 2 qa-end passes: not met (≤ 150 s). Cause: the pack grew to 265 scenarios, 13 of them new trace scenarios.
- QA engineer time: 5.4 min, the longest of 2 runs: met (≤ 20 min)
- Lead's share of cost in other changes: 60%: not met (≤ 40%). Cause: the same as the cost.
- Time-box overruns: 0%, 0 of 36 runs: met (≤ 10%)

Work per backlog item (`work --change`; every run served B-220):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-220 | code-reviewer | 2 | 2.46 | - | 15 (4 major, 11 minor) | 0 |
| B-220 | drafter | 3 | 0.90 | 1.3, 1.4, 2.1, 2.2, 3.1, 3.2, 3.3 | - | 8 |
| B-220 | general-purpose | 1 | 0.10 | - | - | 0 |
| B-220 | prompt-auditor | 2 | 0.52 | - | 1 (1 minor) | 0 |
| B-220 | qa-engineer | 2 | 0.36 | - | 1 (1 major) | 9 |
| B-220 | software-engineer | 5 | 2.50 | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3 | 5 (4 major, 1 minor) | 29 |
| B-220 | solution-architect | 3 | 2.57 | - | 15 (4 major, 11 minor) | 0 |
| B-220 | spec-reviewer | 1 | 0.49 | - | 14 (4 major, 10 minor) | 0 |
| B-220 | subject-matter-expert | 3 | 1.15 | - | 11 (4 major, 7 minor) | 0 |
| B-220 | test-engineer | 11 | 4.39 | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3 | 5 (1 major, 4 minor) | 42 |
| B-220 | ux-reviewer | 2 | 1.07 | - | 5 (1 major, 4 minor) | 0 |
| no item | test-engineer | 1 | 0.13 | - | - | 4 |

Total 16.66 over 36 runs; 1 run without a record (the test-engineer run above, under Findings).

Estimate against actuals: plan row 82: size large, cost $19-26, time 25-40 min. Actuals: $42.05 and 103 min. Size as estimated (large: 9 requirements, 29 scenarios, 6 new modules); cost above its range; time above its range.

## Tier changes

None.

Reply "accept", or say what to change.
