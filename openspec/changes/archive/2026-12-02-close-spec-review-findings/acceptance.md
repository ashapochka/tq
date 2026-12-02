# Acceptance: close-spec-review-findings

## Outcome

Nothing changes in how `tq` behaves. The contract now says what it already does, and tests
check each point:

- A full date in the past without a time of day, such as `--due 2020-01-01`, is refused
  like any past time, with status 1. This was the whole-spec review's major finding, F-01.
- Several unknown IDs are named in one line, each once, in the order first given.
- Unknown IDs are refused before tasks in the bin, or not in it for `purge`.
- A refusal for unknown IDs prints nothing on standard output.
- Every refusal of a value or a task says status 1, and every usage error of `add` and
  `list` says status 2. Failures of the surroundings keep "non-zero", on purpose.
- task-storage says which commands create the data location. Commands that read or change
  the tasks create it. `watch --once`, `when`, `--help`, a usage error and a mistake typed
  to `add` create nothing.
- Rules moved to the one spec that owns them:
  - the watch's reminder counting moved to task-reminders;
  - "Impossible calendar value" sits under its calendar requirement and checks its line;
  - the confirmation's due time is defined once.
- At archive, the Purposes of task-show and task-storage name what those specs now hold.

## Demo

On a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`, `TZ=UTC`), 2026-12-02:

```
$ tq when tomorrow 9am
Thu 3 Dec 09:00
(status 0)
data location exists: no
$ tq add report --pri high
tq add: error: unrecognized arguments: --pri
(status 2)
data location exists: no
$ tq add write report --due 2020-01-01
tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
(status 1)
$ tq list
No tasks.
(status 0)
data location exists: yes
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
$ tq done 8 7 8
tq: There is no task #8. There is no task #7.
(status 1)
$ tq done 2 7
tq: There is no task #7.
(status 1)
$ tq rm 2 7
tq: There is no task #7.
(status 1)
```

## Gates

The gate command after the last fix:

```
ok    uv sync                 0.0s  Checked 24 packages in 0.31ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  684 files already formatted
ok    mypy                    0.3s  Success: no issues found in 110 source files
ok    pytest --cov           32.6s  3998 passed in 31.63s | TOTAL 4560 0 1112 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

QA:
- **Scripted pass at `qa-start`:** 197 scenarios, 197 passed, 0 known, 0 failed, 0
  fixed? in 186 s.
- **QA engineer's run R-38:** six scenarios added (QA-207 to QA-212), 6 of 6 passed.
- **Pack at `qa-end`:** 205 of 205 passed in 178 s; defect check 0 open, 0 blocking.
- **Pack of the `fixes` task:** 205 of 205 passed in 182 s; 0 open, 0 blocking.
- **Slow set:** not run, because no change selects the real clock.
- **QA engineer:** 4 min.

No product code changed. Every test of the change passed on the current code, and each
was proved by a mutation that turns it red. The Lead ran 15 mutations, and all were
killed:
- the exit statuses 1 and 2;
- the past check;
- the calendar message;
- naming only the first unknown ID;
- the bin checked before unknown IDs, for done, undo and purge;
- standard output printed for `rm` and `done`;
- the data location not created, and created by `when` and by `add`;
- the prompt left out;
- the 1000-ID message on two lines, twice.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (PROPOSE, the deltas) | opus / medium | 5 (1 major, 4 minor) | 5 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 5 minor, plus 2 notes | 5, plus 1 note | 0 | 0 | 1 note |
| qa-engineer | haiku / high | 0 defects | – | – | – | – |
| solution-architect | not run: no TRIGGER | – | – | – | – | – |
| ux-reviewer | not run: no user-visible text path changed | – | – | – | – | – |

## Findings

Spec review of the deltas (`docs/reviews/spec-review/2026-12-02-close-spec-review-findings.md`):
- F-01 coverage-gap | major | spec-reviewer | auto-fix: the data-location rule says a
  usage error and a mistake typed to `add` create nothing; new scenario "A mistake typed
  to add on the first run creates no data location".
- F-02 overlap | minor | spec-reviewer | auto-fix: the rule applies "unless
  failure-reporting refuses it first".
- F-03 overlap | minor | spec-reviewer | auto-fix: the bin refusals say unknown IDs are
  refused first.
- F-04 coverage-gap | minor | spec-reviewer | auto-fix: a refusal for unknown IDs prints
  nothing on standard output; new scenario for `rm`.
- F-05 stale-purpose | minor | spec-reviewer | auto-fix: task-storage's Purpose, at
  archive.

Code review, first round:
- F-01 test-weakness | minor | code-reviewer | auto-fix: the prompt step checks the whole
  standard error.
- F-02 test-weakness | minor | code-reviewer | auto-fix: the 1000-ID step checks one `tq: `
  line.
- F-03 readability | minor | code-reviewer | auto-fix: "Impossible calendar value" beside
  its requirement's scenarios; the duplicate comment deleted.
- F-04 rule-violation | minor | code-reviewer | auto-fix: the scenario counts in the
  proposal and design.
- Note (spec coverage) | code-reviewer | auto-fix: new scenario "Unknown ID refused by
  done beside a task already done".
- Note (tooling) | code-reviewer | dismissed: the review diff leaves out
  `openspec/changes/` by design (`scripts/review_diff.py`'s docstring); the brief's "new
  files included" was the Lead's wording.

Code review, second round:
- F-01 test-weakness | minor | code-reviewer | auto-fix: task-show's 1000-ID step checks
  one `tq: ` line and the literal 1000, proved by the line-break mutation. No third
  review.

QA (R-38): no defects. Its observation that a first `tq list`'s database file cannot be
seen from outside needs no action: the Gherkin scenario "Listing on the first run creates
the data location" checks the file.

Process (minor, the Lead's own):
- P-1: the Lead fixed `tasks.md`'s `Run:` line while the three test-engineer runs worked
  (L-54 forbids it). The runs' fingerprint checks then flagged that file. The Lead checked
  that it was the only change, made by the Lead, and saved new fingerprints before the
  `red` task.
- P-2: that `Run:` line named `tests/features/test_due_preview.py`, which does not exist
  (`due_preview.feature` is bound by `test_due_expressions.py`). It was a PROPOSE error;
  the test engineer reported it.
- P-3: D3's mutation for "Past date without a time of day" was wrong and survived.
  `parse_due` checks the moment a second time. The corrected mutation, `require_future`
  refusing nothing, was killed (design D3).
- P-4: the Lead edited `tasks.md` and `design.md` once through a Python heredoc instead of
  the file tools (L-20); no question to the user resulted.
- Time boxes: no run passed its time box. The longest were QA at 4 min of 20 and the
  code reviewer at 3 of 10.

## Maker edits to watched paths

None. The `report` task's two watched-paths steps list no changed and no new file.

## Decisions for you

None.

## Team cost

Agents of this change:

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,101,685 | 1.73 | 0.86 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 3,809,459 | 0.26 | 0.26 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 643,185 | 0.80 | 0.80 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 3,086,496 | 1.29 | 0.21 |

Total 4.08 over 10 runs.

Lead session (`2fa8304f-…`; the whole session went to this change): $9.54. The first call
held 45,709 tokens of context, under the 50,000 mark.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-119 | code-reviewer | 2 | 1.73 | - | 5 (5 minor) | 0 |
| B-119 | qa-engineer | 1 | 0.26 | - | - | 5 |
| B-119 | spec-reviewer | 1 | 0.80 | - | 5 (1 major, 4 minor) | 0 |
| B-119 | test-engineer | 6 | 1.29 | 1.1, 2.1, 3.1, 5.2 | - | 22 |

Every run has a work record.

Estimate against actuals:
- **Size:** medium, as estimated. It had 4 task groups, 6 test-engineer runs and no
  software-engineer run.
- **Cost:** $13.62 ($4.08 agents and $9.54 Lead), just under the $14-28 range.
- **Time:** about 27 minutes from G1 (15:56) to this report (about 16:23), under the 45-90
  min range. Three test-engineer runs went in parallel and needed no code. The comparable,
  close-spec-gaps, had a code group.

## Tier changes

None.

Reply "accept", or say what to change.
