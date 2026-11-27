# Acceptance: speed-up-change-turnaround

## Outcome

The team now has commands for the Lead's routine checks, reviews that start from the diff,
builders that can move and delete their own files, and a lessons record that travels with
the team core.

- **One gate command** runs all seven gates, in parallel after `uv sync`, and prints one line
  per gate with exact counts. Makers can run it too.
- **One fingerprint command** saves, checks and restores everything outside a maker's lane.
  It now also covers Python's start-up files in `.venv/` (B-38).
- **One review-diff command** writes the full diff for the reviewers and, later, only the
  diff since that review, for the fixes pass.
- **Reviews start from the diff** (`diff-first-reading`) and list where they read further.
  The code reviewer and the architect split rule findings by scope. Every rerun reviewer
  gets only the fix diff.
- **Builders can `git mv`, `git rm` and `rm`** inside their own lane (B-43). Glob paths and
  files named like standard-library modules in `scripts/` are refused.
- **Maker edits to gate tests and lifecycle tools** are listed at every G2 (B-37).
- **The lessons record** (`docs/team/lessons.md`, ADR-20) has 24 entries: what the team
  learned, its evidence, where it is applied, and how a new project reproduces it.
  Eighteen are applied and six are on trial until R-03.
- **The real-database guard no longer asks** about a shell command that only mentions
  `src/tq/` in a path. It still asks whenever `tq` itself would run, including after
  `sudo`, `env`, `uv run` and the other wrappers. This answers your request during BUILD.
- **The roster has the guardrail** "every checker except the QA engineer defaults to opus or
  above". It is your G1 answer, and a test checks it.

## Demo

From this change's own build (the commands do not run `tq`, so no data directory is
involved):

```
$ uv run python scripts/lane_fingerprint.py save code <scratch>/fix-code
saved 309 files outside the code lane: fb2c4e3f6f9f
$ # ... the software engineer's run ...
$ uv run python scripts/lane_fingerprint.py check code <scratch>/fix-code
unchanged: fb2c4e3f6f9f
$ uv run python scripts/review_diff.py since <scratch>/review.snapshot <scratch>/fix.diff
wrote <scratch>/fix.diff: 20 files, +353 -61
$ uv run python scripts/run_gates.py --logs <scratch>/gates-r3
ok    uv sync                 0.0s  Checked 22 packages in 0.17ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  325 files already formatted
ok    mypy                    0.3s  Success: no issues found in 70 source files
ok    pytest --cov           51.0s  2072 passed in 50.31s | TOTAL 2814 0 734 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 8 passed, 0 failed (8 items)
7 of 7 gates passed. Logs: <scratch>/gates-r3
```

## Gates

The gate command's lines, last run:
- uv sync: ok.
- ruff check: all checks passed.
- ruff format --check: 325 files already formatted.
- mypy: no issues in 70 source files.
- pytest --cov: 2072 passed, 0 failed, 0 skipped; branch coverage 100% (2814 statements,
  734 branches, 0 missed).
- traceability: OK.
- openspec validate: 8 passed, 0 failed.

QA:
- the scripted pass: 3 of 3 passed;
- the full pack: 61 scenarios, 57 passed, 4 known, 0 failed;
- `--check-defects`: 4 open, 0 blocking, so the archive gate passes.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect (`decide`, ADR-20) | opus / medium | 3 (1 major, 2 minor) | 1 (F-01: seeded as L-04) | 1 (F-02: B-45) | 1 (F-03: answered at G1) | 0 |
| test-engineer (3 runs) | sonnet / medium | 5 spec-doubts (minor) | 5 (folded into the design) | 0 | 0 | 0 |
| software-engineer (2 runs) | sonnet / medium | 1 (minor, an import-order lint error in the test lane) | 1 (by the test engineer) | 0 | 0 | 0 |
| code-reviewer, first pass | opus / high | 9 (4 major, 5 minor) | 9 | 0 | 1 seen in passing (ADR-19 wording) | 0 |
| code-reviewer, fixes pass | opus / high | 6 (minor) | 2 (wording, by the Lead, not re-reviewed) | 4 (B-47) | 0 | 0 |
| prompt audit, first pass | opus / high | 16 (5 major, 11 minor) | 16 (PA-11's path filter: B-46) | 1 | 0 | 0 |
| prompt audit, fixes pass | opus / high | 10 (minor) | 10 (wording, by the Lead, not re-reviewed) | 0 | 0 | 0 |
| qa-engineer | sonnet / medium | 0 | – | – | – | – |
| solution-architect (`review`) | – | did not run: no structural `TRIGGER` | – | – | – | – |
| ux-reviewer | – | did not run: no user-visible text changed | – | – | – | – |

## Findings

First code review (all auto-fixed; tests written first, red, then green):
- F-01 security | major | glob characters in a move or delete path passed the lane check, so `rm scripts/guard_make?s.py` could delete a guard. Glob paths are now refused.
- F-02 security | major | the narrowed real-database fallback stopped asking for wrapped `tq` (`sudo tq`, `uv run tq` after a heredoc). The fallback now accepts the same wrappers as the splittable reading.
- F-03 security | major | a software-engineer file `scripts/hashlib.py` would replace the standard-library module in the Lead's own guard and fingerprint runs. Writing, moving or deleting such names in `scripts/` is refused.
- F-04 error-path | major | a gate whose program is missing crashed the gate command and lost the report. It is now a `FAIL` line, and the output is decoded with replacement.
- F-05 error-path | minor | a fingerprint `save` that could not read a file left a `.sums` file with a partial snapshot. The tar is now written first, and errors exit 2 without a traceback.
- F-06 correctness | minor | a tracked but ignored file showed as deleted in the review diff. The temporary index is now seeded from the real one.
- F-07 test-weakness | minor | the "folder that holds a protected script" rule had no test: the mutation `is_relative_to` to `==` survived all 445 guard tests. It is now caught.
- F-08 contract-drift | minor | lessons-record pointers fixed.
- F-09 readability | minor | the gate line is built as the design states it.

Prompt audit, first pass (all auto-fixed, in the lifecycle, the four reviewer agents, the diff-first skill, the architect command and the lessons record):
- PA-01 major | the G2 list of watched paths missed new files.
- PA-02 major | the architect's review read every touched module in full.
- PA-03 major | inputs vs. widening was unclear.
- PA-04 major | the spec reviewer's delta reading lost overlap checks.
- PA-05 major | structural rule findings were lost when no architecture review ran.
- PA-06 to PA-16 | minor wording, deadlines, pointers, and the prompt audit's own brief: read-only, wider trigger. Its path filter went to B-46.

Second round (fixes pass; under the lifecycle these come to G2 as they are; the wording ones I fixed myself, not re-reviewed):
- Fixed by the Lead:
  - PB-01 to PB-10 (minor): the merged-groups green rule, the architect's rerun gets the fix diff, the spec reviewer's delta reading, the prompt-audit trigger, the settings rule as `CLAUDE.md` states it, guard roles in the profile, and the design's note on where the final wording lives.
  - Code review F-01 and F-05 (minor wording).
- To backlog B-47 (code, minor): UTF-8 decoding in the gate command; the stdlib-name rule's extensions, untested (its mutation survived 340 guard tests); git's reason in fingerprint errors; one tuple assignment.

My own:
- process | minor | four agent runs (the second and third test-engineer runs, the second software-engineer run, the prompt audit's rerun) have no work record in the ledger. I numbered task groups `1b` and `3b`, and the work-record grammar accepts only numbers joined by dots. The runs and costs are in the ledger; only their task link is missing. From the next change, groups are numbered plainly.
- process | minor | I ran `ruff check --fix` with two test files in its list; their timestamps show they were not changed. I keep tool commands off the other lane.
- note | the software engineer guarded the copy of the real index with `contextlib.suppress(FileNotFoundError)`. A repository with no index cannot reach `full` or `since`, since both need a commit. Kept; it is not an exclusion from coverage.

## Maker edits to watched paths

Changed (`git diff --stat HEAD -- <watched paths>`):
- `scripts/agent_costs.py` (+16): the first-call line.
- `scripts/team_lib/transcripts.py` (+6): `first_call_tokens`.
- `tests/unit/test_claude_guard.py` (+107): the new real-database and per-lane mode cases.
- `tests/unit/test_guard_makers.py` (+263): the `maker-bash` tests now run per lane, plus moves, globs and stdlib names.
- `tests/unit/test_maker_lanes.py` (+58 -21): each maker's hook names its own mode.
- `tests/unit/test_team_docs.py` (+269): the diff-first skill, the guardrail, the lessons-record checker.
- `tests/unit/test_team_profile.py` (+46): the watched-paths key; the lessons record joins the term check.

New: `scripts/review_diff.py`, `tests/unit/test_lane_fingerprint.py`,
`tests/unit/test_review_diff.py`, `tests/unit/test_run_gates.py`.

I read every removed line. Each belongs to the planned `maker-bash` split (design part 4)
or to `core_files()` gaining the lessons record, and a stricter per-lane check replaces
each one. No check was loosened.

## Decisions for you

1. **ADR-20 (proposed): one core lessons record, kept by the retro.** I recommend accept
   because it is what you asked for at the proposal, and its fitness test is in place.
2. **ADR-19's text still names the old `maker-bash` mode and its allow-list.** The code
   reviewer saw this in passing. This change splits that mode per lane and adds the gate
   command, moves and deletes. The decision itself is unchanged: two lanes, and the Lead
   checks the other lane. I recommend amending ADR-19's Decision 2 in place, with a dated
   line naming this change, because the rule against rewriting forbids only turning a
   decision into its opposite. The alternative is a superseding ADR-21 for a renaming.

## Team cost

```
Agent cost, change speed-up-change-turnaround (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,267,895 | 2.64 | 1.32 |
| general-purpose | claude-opus-5-5 | high | 2 | 2,224,434 | 2.25 | 1.12 |
| qa-engineer | claude-sonnet-5-5 | medium | 1 | 129,064 | 0.09 | 0.09 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 618,544 | 0.34 | 0.17 |
| solution-architect | claude-opus-5-5 | medium | 1 | 490,537 | 0.67 | 0.67 |
| test-engineer | claude-sonnet-5-5 | medium | 3 | 4,819,775 | 2.01 | 0.67 |

Total 8.00 over 11 runs

Agent cost, run 086fcbe2-80cd-49ea-a885-cce16480bf2c (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 28,588,038 | 11.52 | 11.52 |

Total 11.52 over 1 runs
First call: 42,363 tokens of context.
```

The Lead's figure is the whole session total. It also covers closing B-44, the backlog
analysis and this proposal. The first call shows the context trim holding at 42,363 tokens.

`work --change speed-up-change-turnaround`:
- Every recorded run lists all five items (B-37, B-38, B-39, B-41, B-43), with the
  findings above.
- The footer counts 4 runs without a record. That is my task-numbering slip, described
  under Findings.

**First evidence for the R-03 trials:**
- **L-15, the fixes pass reviews the fix diff:** the code reviewer's fixes pass cost
  0.84 USD against 1.80 for its first pass (-53%). At R-02 both passes cost the same.
  The prompt audit's rerun did not save (1.14 against 1.11): it widened into 14 sections.
  B-46's path filter would narrow its diff.
- **L-16, signatures and exact output before BUILD:** no test-engineer run went back for a
  design gap (add-work-records: 3 of 4 groups did). Five minor doubts were folded into the
  design in the same run.
- **L-21, merged groups:** 3 test-engineer and 2 software-engineer runs for 5 task groups
  (add-work-records: 12 maker runs for 4 groups).
- **L-14, diff-first reviews:** the code reviewer's first pass read a 3,583-line diff
  diff-first and listed 8 widenings, each with its reason.
- This change was large: five items, the guard fix you asked for, and two review rounds.
  The per-change comparison is at R-03, against split-cli-service-store (Lead 9.42 USD,
  code review 1.84, G1 to G2 27 minutes).

## Tier changes

None. The QA engineer's trial at sonnet / medium has run 1 of its 2 changes, and nothing
escaped.

Reply "accept", or say what to change.
