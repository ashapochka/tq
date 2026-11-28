# Acceptance: close-qa-runner-gaps

## Outcome

QA can now test what its charters asked for and the runner could not set up. A scenario can:

- start from an empty, newer or directory-shaped database (`@db empty|newer|directory`);
- put the data location under `/mnt` (`@data-under-mnt`);
- hold a real write lock while a command runs (`@lock N`), released on time even while
  the command waits for it;
- leave a command's writes in the write-ahead log, as a crash would (`@keep-wal`);
- interrupt or kill a command (`@signal NAME N`; exit status 128 plus the signal's
  number);
- change the time zone partway through (`@env` after a command);
- type tabs, control characters and whitespace-only lines (`@stdin` escapes);
- write an empty error line as `!` or `! <BLANK>`.

`--list` shows every scenario with its file. `--explore` on a file with no scenario says
so, without installing first.

With these, QA verified D-09 (a lock held past the busy timeout) and added 11 scenarios.
The runner no longer imports test code. A defect fixed in an archived change without a
`commits:` line now fails the gate. The `/mnt` refusal is specified in failure-reporting
for every command that reads or changes the tasks: as written or through a link, in the
one-line `tq: ` format, after any mistake typed to `add`. `tq` itself does not change.

## Demo

Against a throwaway sandbox (the runner's `--explore`) and a nonexistent `/mnt` path:

```
$ uv run python scripts/qa_run.py --explore qa/scratch/lead-demo.md
## QA-900 Demo of the new directives
$ tq add waits out a short lock          (after @db new, @lock 1)
added #1  waits out a short lock
[exit 0]
$ tq add left in the log                 (after @keep-wal)
added #2  left in the log
[exit 0]
$ tq list                                (after @env TZ=Asia/Tokyo)
#1  -  -  waits out a short lock
#2  -  -  left in the log
[exit 0]

$ uv run python scripts/qa_run.py --list | tail -1
82 scenarios in 8 files                  (before QA's run; 93 now)

$ XDG_DATA_HOME=/mnt/tq-demo-nonexistent tq list
tq: The data directory /mnt/tq-demo-nonexistent/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ ls -d /mnt/tq-demo-nonexistent
ls: cannot access '/mnt/tq-demo-nonexistent': No such file or directory
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.15ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.1s  429 files already formatted
ok    mypy                    0.2s  Success: no issues found in 83 source files
ok    pytest --cov           51.9s  3283 passed in 51.38s | TOTAL 3506 0 918 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA after the fixes (`qa_run.py --all`): 93 scenarios, 92 passed, 1 known (QA-085, D-11),
0 failed, 0 fixed?. `--check-defects`: 1 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 4 | 3 | 0 | 0 | 1 |
| code-reviewer (2 runs) | opus / high | 11 | 11 | 0 | 0 | 0 |
| ux-reviewer | opus / medium | 2 | 1 | 1 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 6 | 6 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 1 defect, 7 observations | 2 | 5 | 0 | 1 |
| test-engineer (doubts) | sonnet / medium | 2 | 2 | 0 | 0 | 0 |

No architecture review: the candidates script printed no TRIGGER.

## Findings

Spec review (`docs/reviews/spec-review/2026-11-28-close-qa-runner-gaps.md`):
- F-01 overlap-or-contradiction | major | spec-reviewer: the /mnt refusal did not rank against "mistakes in `add` first". Auto-fixed: the requirement says a typed mistake is reported first, and a scenario was added.
- F-02 ambiguous-wording | minor | spec-reviewer: the renamed durability requirement did not state its concurrency and first-run scenarios. Auto-fixed.
- F-03 ambiguous-wording | minor | spec-reviewer: "every command" and links were unclear. Auto-fixed: "every command that reads or changes the tasks", as written or through links, with a link scenario.
- F-04 | minor | spec-reviewer: dismissed. The message already was one `tq: ` line naming the location (checked by hand).

Test engineer, run A:
- F-01 spec-doubt | minor: the unknown-escape message's quoting was ambiguous. Auto-fixed in design D3, with an exact-message test.
- F-02 spec-doubt | minor: two more tracked paths had no area. Auto-fixed in `qa/areas.json`.

Code review, round 1:
- F-01 correctness | major: `@lock N` held the lock until the command ended, so a short lock could never be waited out. My design error. Auto-fixed: a holder thread releases on time. Red then green; mutation "release 6 s late" is caught.
- F-02 error-path | major: `@lock` or `@keep-wal` on a file SQLite cannot open escaped as a traceback, and `@keep-wal` on a non-WAL file could fake a busy error. Auto-fixed: SandboxError texts and a WAL check.
- F-03 contract-drift | minor: explore aborted on a refused `@env` after a command. Auto-fixed.
- F-04 simplification | minor: `--explore` installed before checking the file. Auto-fixed.
- F-05 test-weakness | minor: a dead patch with `raising=False` in the `/mnt` fixture. Auto-fixed.
- F-06 simplification | minor: a pipe and a timer were made for every command. Auto-fixed.
- F-07 readability | minor: re-exports in `sandbox.py` and `transcript.py`. Auto-fixed: every importer uses the module that holds the name.
- F-08 readability | minor: the escape pattern was unexplained. Auto-fixed.
- F-09 rule-violation | minor: the design, the proposal's Impact and the profile's options described less than was built. Auto-fixed ("corrected during apply").

Code review, round 2 (rerun on the fixes):
- F-01 contract-drift | minor: the design's `run_command` Raises and `_hold` text were stale. Auto-fixed.
- F-02 rule-violation | minor: `qa/README.md` did not say that `@keep-wal` needs WAL mode. Auto-fixed.
- Its four proposed mutations were run, and all four were caught: `taken.set()` after the sleep; `holder.join()` removed; the WAL check inverted; install before the explore check.

UX review:
- F-01 message-clarity | minor: a data location linked into `/mnt` is named by the path as typed. Backlog: B-61 point (7). The fix is a wording change in `src/`, which this change leaves alone, and B-61 is the planned wording change.
- F-02 contract-drift | minor: the README named only `/mnt/c`. Auto-fixed.

Prompt audit:
- round 1: no findings (`.claude/rules/storage.md`).
- round 2 (the time-box rule added mid-VERIFY, L-40, and the profile line):
  - F-01 core-leak | major: the rule named the product command in a core skill, which failed the core-terms test. Auto-fixed.
  - F-02 unfollowable-step | major: the agent itself must run in the background for the timer to wake the Lead. Auto-fixed.
  - F-03 ambiguous-instruction | minor: the figures read two ways, and "reviewer" is not a roster kind. Auto-fixed.
  - F-04 ambiguous-instruction | minor: the Lead's own timers looked like stray `sleep`s. Auto-fixed.
  - F-05 unfollowable-step | minor: a restarted maker needs the fingerprint check. Auto-fixed.
  - F-06 stale-reference | minor: no retro step set the figures. Auto-fixed: LEARN step 2.
  - See Decisions.

QA (R-17):
- D-11 rough → minor: a newer database is refused without naming the file. Deferred to B-68 (the fix is in `src/tq/storage`).
- Observation 1: the same as code review F-01. Fixed.
- Observation 2: a held write lock makes `tq list` fail as busy. Backlog: new B-71.
- Observation 3: Ctrl-C leaves a blank error line. Backlog: B-61 point (8).
- Observations 4 and 5: the wording for a directory in place of the file, and the meaning of an empty file. Backlog: B-68.
- Observation 6: the README's `@lock` wording. Auto-fixed.
- Observation 7: dismissed. A refused `@lock` in a scripted run is a FAIL that carries the same message.

Process:
- minor, time box: a resumed test-engineer run (one import fix, 4 tool uses) took about 78 minutes of wall time while the Lead waited. The cause is unknown: no process was left running afterwards. A pending permission question is the likeliest. This led to the user's rule L-40, which the Lead applied to the runs after it (all ended inside their box).
- minor, my own: I ran the full gates only before the docs step, so the stale `STRUCTURE.md` line surfaced in a maker's later run. Fixed.

## Maker edits to watched paths

```
 scripts/qa_lib/expand.py     |   2 +-
 scripts/qa_lib/explore.py    |  46 ++++++++-----
 scripts/qa_lib/files.py      |   3 +-
 scripts/qa_lib/runner.py     |  40 +++++++-----
 scripts/qa_lib/sandbox.py    | 151 +++++++++++++++++++------------------------
 scripts/qa_lib/selection.py  |   2 +-
 scripts/qa_lib/transcript.py | 130 ++++++++++++-------------------------
 scripts/qa_run.py            |  45 +++++++++++--
 tests/unit/test_qa_files.py  |  69 ++++++++++----------
new: scripts/qa_lib/directives.py, scripts/qa_lib/locations.py, scripts/qa_lib/model.py,
     scripts/qa_lib/old_database.py, scripts/qa_lib/process.py
```

All are this change's own work. `tests/unit/test_qa_files.py` lost the `COMMITS_EXEMPT` set
and gained the area-map coverage tests, as design D6 says. No guard or gate script changed.

## Decisions for you

- **The prompt audit's two major findings on the new time-box rule were fixed, not held
  back.** The policy sends a second round's majors to you unfixed. But the rule (L-40,
  your instruction during this change) was first written after the first audit, so this
  was its first review. One of the two also broke a gate test. I recommend accepting the
  fixed rule, because it now passes the gates and states your instruction in a form an
  agent can follow. If you want the rule held back to its first wording, say so.
- No ADR is proposed. ADR-10 gained the "absolute path" wording and a dated consequence
  line. No risk-register entry is proposed.

## Team cost

```
Agent cost, change close-qa-runner-gaps (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,766,777 | 2.39 | 1.19 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 394,369 | 0.67 | 0.34 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 5,828,059 | 0.50 | 0.50 |
| software-engineer | claude-sonnet-5-5 | medium | 3 | 2,598,135 | 1.23 | 0.41 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 65,210 | 0.27 | 0.27 |
| test-engineer | claude-sonnet-5-5 | medium | 3 | 5,797,862 | 2.25 | 0.75 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 56,746 | 0.20 | 0.20 |

Total 7.51 over 13 runs

Agent cost, run b2ac858d-0c51-403b-8eed-2b4ecba1e1d7 (Lead session)
| lead | claude-opus-5-5 | high | 1 | 31,421,801 | 14.78 | 14.78 |
First call: 43,948 tokens of context.
```

Work: every one of the 13 runs ended with a work record, all for B-20. Breakdown:
- test engineer: tasks 1.1 to 5.1;
- software engineer: tasks 2.2 to 4.2;
- QA: task 6.1, 33 files in `qa/`;
- findings raised: code review 11, prompt audit 6, spec review 4, UX 2, test engineer 2, QA 1.

The Lead's first-call context, 43,948 tokens, is below the 50,000 mark.

Estimate against actuals (size large, $20-40, 30-75 min):
- **size:** large, inside. 5 task groups and about 50 files outside the change folder and
  ledgers.
- **cost:** $22.29 ($7.51 agents + $14.78 Lead), inside the range.
- **time:** about 239 min from G1 (09:36) to G2 (13:35), outside the range, more than
  three times its top. Three causes, in order of size:
  - the stalled test-engineer run (about 78 min);
  - the fix round for two major code-review findings (two maker runs, two reruns and the
    QA scripted pass);
  - QA's timed scenarios (about 12 min).
  The estimate assumed one review round.

## Tier changes

None.

Reply "accept", or say what to change.
