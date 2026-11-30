# Acceptance: settle-database-failures

## Outcome

When the task database can't be used, `tq` now says which file or folder is the problem
and what to do about it:

- **A damaged `tq.db`.** The line says the file is damaged and unchanged. It names SQLite's
  `.recover`, a backup, or moving the file aside. The README gives the full `.recover`
  command line, which I checked on SQLite 3.46.1: the tasks, the schema version and the ID
  sequence all survive.
- **A `tq.db` made by a newer `tq`.** The refusal names the file (D-11 fixed, verified by
  QA). This holds for every command, `watch --once` and the watch loop. It also holds when
  another program holds the lock and the file is in the older journal mode (D-13, found
  and fixed in this change).
- **A folder where `tq.db` should be.** It is reported as a folder, for every command and
  `watch`.
- **A data folder you may not open.** The line says the folder can't be opened, for every
  command including `watch --once`. This covers the data folder itself and any folder
  above it that can't be searched. Before, these cases said "cannot write the output" or
  "cannot be created".
- **`tq list` while another program writes.** In every view, it returns at once with the
  saved tasks. Before, it waited 5 s and then failed. Commands that change tasks still wait
  for the lock.
- **The data location is specified:** an absolute `XDG_DATA_HOME`, otherwise
  `~/.local/share/tq`; an unset, empty or relative value falls back. An empty `tq.db` is
  used as a new database. The `/mnt` refusal states its stream and covers `done` and
  `watch --once`.

## Demo

Run with the checkout's `tq` against throwaway data folders (`<demo>` is a temporary folder
in the session scratchpad):

```
$ tq list    # a damaged tq.db
tq: The task database <demo>/damaged2/tq/tq.db is damaged: database disk image is malformed. It has not been changed. SQLite's .recover command may save its tasks; otherwise restore it from a backup or move it aside to start a new one.
exit 1

$ tq list    # tq.db made by a newer tq
tq: The task database <demo>/newer/tq/tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
exit 1

$ tq watch --once    # a folder where tq.db should be
tq: <demo>/folder/tq/tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
exit 1

$ tq list    # a data home the user may not open (chmod 000)
tq: Cannot open the data folder <demo>/closed/tq: permission denied. Check that you may open that folder and read and write the files in it.
exit 1

$ tq list    # while another program holds the write lock for 7 s, with an unsaved "second"
#1  -  -  first
exit 0 after 0.05 s
```

## Gates

The final `fixes` task, after the second review round:

```
ok    uv sync                 Checked 22 packages
ok    ruff check              All checks passed!
ok    ruff format --check     516 files already formatted
ok    mypy                    Success: no issues found in 94 source files
ok    pytest --cov            3691 passed in 64 s | TOTAL 3939 0 948 0 100%
ok    traceability            Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
qa scripted pass   146 scenarios: 145 passed, 0 known, 0 failed, 1 fixed? (QA-149, D-13)
qa defect check    1 open, 0 blocking
```

QA's exploration (R-25) ran before the fixes. Its own full pack gave 145 passed and
1 known (QA-149, D-13). The scripted pass shows QA-149 passing now. QA has not yet verified
D-13 itself (see CLOSE below).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (delta) | opus / medium | 7 | 7 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 8 | 8 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 4 | 4 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 1 | 1 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 1 defect (D-13) | 1 | 1 (observation 1 into B-92) | 0 | 0 |
| solution-architect | not run | `verify` listed no TRIGGER | | | | |

## Findings

Spec review (`docs/reviews/spec-review/2026-11-30-settle-database-failures.md`), all fixed
in the delta before G1:

- F-01 major: two permission scenarios overlapped. Fixed: "cannot be written" now says the
  user may still enter the folder.
- F-02 major: the unset and empty `XDG_DATA_HOME` cases had no scenario. Fixed: two
  scenarios added.
- F-03 major: the damaged-database GIVEN was vague. Fixed: the file's beginning is intact
  and the task pages are damaged.
- F-04 minor: the read-without-lock requirement was in the wrong capability. Fixed: moved
  to task-list.
- F-05 minor: the "busy requirement" cross-reference didn't name anything. Fixed: it names
  the scenario.
- F-06 minor: no `watch --once` scenario for a folder in place of `tq.db`. Fixed: added.
- F-07 minor: no `watch --once` scenario under `/mnt`. Fixed: added.

Code review, round 1:

- F-01 major, contract drift: a folder above the data folder that can't be searched was
  not covered. Fixed: `_checked_directory` stats the folder (design D2), with unit and e2e
  tests.
- F-02 minor: no `0o600` test. Fixed, and proven by the mutation `X_OK -> R_OK`.
- F-03 minor: a stale `DatabaseFailedError` docstring. Fixed.
- F-04 minor: a misleading `Raises:` entry in `claim_due_tasks`. Fixed.
- F-05 minor: the lock helper was duplicated in the test steps. Fixed: one shared helper
  in `tests/support/write_lock.py`.

Code review, round 2 (minor only, fixed with no third review):

- F-01: the storage rule, the README tree, ADR-02 and design D3 still named
  `open_connection` as the place of the mode switch and its retry. Fixed: they now name
  `enable_write_ahead_log`. ADR-02 got a name correction only, not a change of decision.
- F-02: two `Raises:` lines and a comment in `paths.py` were stale. Fixed.
- F-03: a `CANTOPEN` error in a folder that can't be searched gave the cannot-be-written
  line. Fixed: `_recognized` now gives the cannot-open line, and the test pins it, proven
  by a mutation that removes the new branch.

UX review:

- Round 1, F-01 major: the same issue as code review F-01. Fixed with it.
- Round 1, F-02 minor: the README had no `.recover` command line. Fixed.
- Round 2, F-01 minor: the README didn't mention the `-wal` and `-shm` files. Fixed.
- Round 2, F-02 minor: the README didn't mention the folders above the data folder. Fixed.

Prompt audit:

- Round 1, F-01 minor: the storage rule left a gap that nothing tracked. Fixed: the gap is
  closed in the code and the sentence is rewritten. Round 2 found nothing.

QA (R-25):

- D-13, wrong, major: a newer database in rollback-journal mode, under another program's
  lock, gave the busy line after 5 s. Cause confirmed by the Lead: the switch to
  write-ahead-log mode came before the version check. Fixed: design D5, with a unit test.
- Observation 1: the runner cannot set up a damaged page, a folder you can't enter, a link
  under `/mnt` or an `XDG_DATA_HOME` value. Backlog: added to B-92, whose estimate is now
  $10-18 and 30-60 min.
- Observation 3: `tq list` in a read-only folder prints the cannot-be-written line.
  Dismissed: both specs state this.
- QA-017 was a date-dependent scenario (B-92). QA changed it to check titles only.

Dismissed:

- Code review rerun, "seen in passing": with a closed data home and no `tq/` folder, the
  line names `<home>/tq`, which doesn't exist yet. Dismissed: the spec fixes the line to
  name the data location, and the README now says to check the folders above it.

Process findings (minor, mine):

- **A mutation wrote to the Windows drive.** The Lead's `/mnt` mutation in task 3.2
  switched off the refusal, so the scenarios created
  `C:\tq-test-data-must-never-be-created\tq\tq.db`. You removed it by hand, because Claude
  Code refuses to remove a folder at the top of a drive. Backlog: B-96 points the `/mnt`
  tests at a location under `/mnt` that a user can't create.
- **Two fingerprint checks failed on my own edits.** Twice I ticked `tasks.md` (once I
  also edited the design and the storage rule) after saving a lane fingerprint. Each time,
  a diff against the snapshot showed only my edits. The maker runs were not voided.
  Fixed for the rest of the change: tick tasks before saving.
- **A brief missed a file.** Test-engineer run 1.2 also edited `tests/unit/storage/test_rows_ids.py`
  (a caller of `ensure_schema`), which its `Tests:` line didn't name. Later briefs named
  such files.
- Time boxes: no run went over its time box.

## Maker edits to watched paths

None. The `report` task's two watched-paths steps list no changed or new watched file.

## Decisions for you

None. No ADR is proposed and no risk register entry is drafted.

One note for CLOSE, so it doesn't surprise you: every gate run in this change took 60 to
66 s for `pytest --cov`. The plan's watch rule says the first gate run at 60 s or more
brings speed-up-test-suite ahead of its wave. At CLOSE I will set it `next`, ahead of
polish-cli-wording, unless you say otherwise.

## Team cost

Agent cost, change settle-database-failures (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,810,576 | 2.01 | 1.00 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 270,373 | 0.48 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 16,128,622 | 1.00 | 1.00 |
| software-engineer | claude-sonnet-5-5 | medium | 4 | 975,281 | 0.58 | 0.14 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 252,570 | 0.44 | 0.44 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 4,428,734 | 1.75 | 0.35 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 455,517 | 0.81 | 0.40 |

Total 7.06 over 17 runs.

The Lead session (PROPOSE included, a session total) cost $10.11 over 27,310,566 tokens.
Its first call had 44,332 tokens of context, under the 50,000 mark.

Work records: every run carries a record for B-68, B-71 and B-85, and none is missing.
- test-engineer: tasks 1.2, 2.1, 3.1, 5.2 and 6.2; 26 files.
- software-engineer: tasks 1.3, 2.2, 5.3 and 6.3; 14 files.
- qa-engineer: 1 defect; 11 files.
- Review findings recorded: code reviewer 8, UX reviewer 4, prompt auditor 1, spec
  reviewer 7.

Estimate against actuals:
- Size: medium, as estimated.
- Cost: about $17.17 for the whole session (agents $7.06, Lead $10.11), PROPOSE included.
  That is below the $20-38 range.
- Time: about 115 minutes from G1 (10:33) to G2 (12:30), above the 40-80 range. The
  causes: three QA scripted passes at 4 to 5.5 min each, QA's 15.5-minute exploration, a
  second fix round (D-13 and the folder above), and a wait for you to remove the leftover
  folder.

## Tier changes

None.

Reply "accept", or say what to change.
