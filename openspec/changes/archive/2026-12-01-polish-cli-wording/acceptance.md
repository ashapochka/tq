# Acceptance: polish-cli-wording

## Outcome

`tq`'s command line is more consistent, and its messages more useful:

- **Prompts go to standard error.** `add`'s `Title:` prompt and purge's list and question
  are on standard error, so standard output holds only results (`tq add > out.txt` keeps
  the prompt on screen). Ctrl-D at the prompt ends the line before the error. Ctrl-C exits
  130 and prints only a line end.
- **Checks come before the prompt.** Plain `tq add` checks the due value, the priority and
  the data location before it asks for a title. `tq watch` reports a damaged database
  before its start line.
- **The top-level command line.**
  - `tq --help` and every command's `--help` print help on standard output.
  - A mistyped option is named as an option: `tq: unknown option '--versoin'`.
  - A word after `--version` is refused with status 2.
  - `tq add call -p --help` shows help.
- **One hint for several tasks**, e.g. `Tasks #1 and #2 are in the bin; restore them first
  with: tq restore 1 2`.
- **The example of a time is a whole command you can copy:**
  `tq add 'call mom & dad' --due today 17:00`.
- **Priority hints.**
  - A bare `-p` or `-p -hot` ends with `tq add: for a priority, write -p high (with a space).`
  - `-p 01` is `1`.
  - `tq when -p high` names what `when` takes.
- **Due errors.** An impossible date or time (`13 pm`, `2026-02-30`) lists the accepted
  forms, and a past year is written with four digits.
- **"Data location" everywhere.** Messages say "data location" instead of "data
  folder"/"data directory". A link to `/mnt` names both paths.
- **Code split (no text changed).** `render.py` became the package `render/` (`table`,
  `results`, `hints`), and `add`'s and `when`'s parsers moved to `cli/capture_parsers.py`
  (RK-12).

## Demo

Run against a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`, `TZ=UTC`):

```
$ tq --version x
tq: unexpected 'x' after --version. Try 'tq --version'.
[exit 2]
$ tq --versoin
tq: unknown option '--versoin'. Try 'tq --help'.
[exit 2]
$ tq add call mom -p 01
added #1  call mom  [high]
$ tq add 'buy milk'
added #2  buy milk
$ tq rm 1 2
removed #1  call mom  (restore with: tq restore 1)
removed #2  buy milk  (restore with: tq restore 2)
$ tq done 1 2
tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2
[exit 1]
$ tq add call -p
usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
tq add: error: argument -p/--priority: expected one argument
tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq when -p high
usage: tq when [-h] words [words ...]
tq when: error: unrecognized arguments: -p
tq when: give only the words of a due time, for example: tq when tomorrow 9am.
[exit 2]
$ echo "pay rent" | tq add > out.txt      # the prompt stays on the screen
Title:
$ cat out.txt
added #3  pay rent
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.26ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  570 files already formatted
ok    mypy                    0.4s  Success: no issues found in 102 source files
ok    pytest --cov           30.8s  3592 passed in 29.87s | TOTAL 4167 0 1020 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA:

- The scripted pass after the fixes gave 183 scenarios: 183 passed, 0 known, 0 failed,
  0 fixed?.
- The defect check: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (PROPOSE) | opus / medium | 13 | 13 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 10 | 10 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 6 | 3 | 0 | 2 | 1 |
| solution-architect review (2 runs) | opus / medium | 5 + 1 register entry | 5 | 0 | 1 (RK-18) | 0 |
| prompt-auditor (2 runs) | opus / high | 0 | 0 | 0 | 0 | 0 |
| qa-engineer (R-31) | haiku / high | 0 defects, 5 observations | 0 | 0 | 1 | 4 |
| makers' disputes and doubts | sonnet | 13 | 11 | 0 | 2 (decided) | 0 |

## Findings

Escalated during BUILD and decided by you:

- **Closed output pipe and the prompts** (test-engineer, spec-doubt, major ×2). failure-reporting
  said an `add` cut off while asking for the title stores nothing. That held only while the
  prompt went to standard output. You chose to change the contract: "A closed output pipe
  ends quietly" is MODIFIED, and its two prompt scenarios have new steps.

Code review:

- First run:
  - F-01: `--version x y` naming the first word was untested. Fixed with a test; the
    `argv[-1]` mutation now fails it.
  - F-02: a data location that cannot be entered was not tested before the prompt. Fixed
    with two tests; the "only `/mnt`" mutation now fails both.
  - F-03: the `--` form of the time example was not in the spec. Fixed: the task-capture
    delta now states it, with a scenario.
  - F-04: a redundant `isascii()` guard. Removed.
  - F-05: a slice trick. Written plainly.
  - F-06: two stale docstrings. Fixed.
  - F-07: RK-04's path and the marker list in the rules. Fixed.
  - F-08: a redundant `or` in a test. Fixed.
  - Seen in passing: `tq add call -p --help` was refused. Fixed; `--help` wins.
- Rerun:
  - F-01: the fitness test's self-test covered only one import form. Fixed; the
    `alias.name` mutation now fails it.
  - F-02: D10 still described the guard. Fixed in the design.

UX review:

- F-01: the `--` form, the same as code review F-03. Fixed.
- F-02: the refusals quoted with Python's repr (`"don't"`, `'C:\\x'`). Fixed to `'{word}'`.
- F-04: the README's "data directory". Fixed.
- F-03 and F-05: escalated, see "Decisions for you".
- Rerun F-01 (major): "help catches `tq add -- -h`". **Dismissed:** `add_command` passes
  only the words before `--` to the parser. `tq add -- -h` stores a task titled `-h`, run
  and checked.

Architecture review:

- F-01: ADR-25 named `render.py`. Fixed: a dated Consequences line, and rule 2 names the
  package.
- F-02: the marker list in `.claude/rules/architecture.md`. Fixed.
- F-03: the `parsers.py` docstring and the README line. Fixed.
- F-04: a fitness test that a command's `cli` module never imports another command's.
  Added.
- Rerun F-01: the command modules were listed by hand. Fixed: the list is derived from
  the folder.

Prompt audit: none.

QA (R-31): no defects. The QA engineer updated the 35 scenarios that failed on purpose and
added QA-180 to QA-188.

- Observation 1 (a piped empty answer puts the error on the prompt's line) goes to
  "Decisions for you".
- Observations 2 to 4 (the 09:00 rule, an input without a line end, Ctrl-C at the prompt)
  are **dismissed** for QA. The QA runner cannot pin them, and the behavior tests do:
  "Today with the default time already passed", "Title ended without a line end", "Add
  interrupted at the title prompt".
- Observation 5 (the order of `list --bin` for tasks removed together) is **dismissed**.
  It is outside this change's scope and not a wording point.

Maker disputes:

- Each test that the software engineer found contradicting the design went back to the
  test engineer and was fixed. They were:
  - the render-import rule;
  - 15 old tests asserting the old streams;
  - two old hint tests;
  - one QA-runner sample.
- None was a code defect.

Process findings (minor, the Lead's):

- **P-1:** I ticked `tasks.md` after saving a maker's fingerprint, so the next check flagged
  my own edit. Restoring was blocked by the permission classifier, so I undid the tick by
  hand and the check passed. From then on I ticked only after each green check.
- **P-2:** the group 3 test-engineer runs checked only their own files, so 15 tests that
  asserted the old streams surfaced only at the software engineer's gate run. From then on,
  every brief asked for the whole suite.
- **P-3:** the spec review did not catch the closed-pipe conflict; a test caught it in BUILD.
- **P-4:** the `red` task stops at a collection error, so a new test module that fails at
  import has to be run apart. That cost one extra command each time.
- **P-5:** one edit was made with a shell heredoc (L-20).
- No agent overran its time box.

## Maker edits to watched paths

- `tests/unit/test_architecture.py` (+ the render import rule within the package, its
  sample, and a docstring path). D1 and the review fixes.
- `tests/unit/test_architecture_rules.py`:
  - the astimezone allowance names the `render` package;
  - the marker test includes `render`;
  - the bare `--` pattern and its samples;
  - `run_probe` asserts the return code with standard error;
  - `database_location` in the service boundary;
  - the new fitness test for ADR-25 rule 2.

  These come from D1, D14 and the review fixes.
- `tests/unit/test_qa_files.py`: `_status_problems` uses `_is_archived` (D14).
- New files in watched paths: none.

## Decisions for you

1. **The priority hint after a bare `-p`** (UX F-03). `tq add call -p` ends with `tq add:
   for a priority, write -p high (with a space).`, although the user did type a space. I
   recommend keeping it, because it still shows the right form, and changing it reopens
   scenarios you approved in task-capture and task-priority.
2. **`tq --help x` is accepted while `tq --version x` is refused** (UX F-05). I recommend
   keeping it as it is, because help that never fails is the usual convention, and the spec
   fixes only `tq --help` alone.
3. **RK-18, proposed by the architecture review.** I recommend accepting it, because
   `storage/failures.py` is at 195 of 200 lines and the next storage message has nowhere to
   go:
   ```
   ## RK-18 The storage failure messages have no room left
   - status: open
   - likelihood: medium
   - impact: low
   - since: 2026-12-01, polish-cli-wording
   - statement: If `storage/failures.py` (195/200 lines) must take another failure class or message, then the new text lands in another storage module or the file is split under time pressure, and a reviewer can no longer tell where a storage failure's wording lives, against QS-03 for the user who reviews the code.
   - mitigation: reduce: split `storage/failures.py` by job (data location and folder failures apart from database-file and locking failures) before the next change that adds a storage failure message
   - owner: solution architect
   - review: the PROPOSE of the next change that adds a storage failure or its message
   - links: QS-03, ADR-16, ADR-04
   ```
4. **RK-01's trigger is met** (an import, `shlex`, on the start-up path). The same method
   gives these medians for `tq watch --once`:
   - this change: 62 ms;
   - HEAD: 71 ms.

   This change adds nothing measurable, but the 45 ms trigger was already exceeded before
   it. I recommend applying one line to RK-01's mitigation, and raising the measurement at
   the next grooming:

   `+ 2026-12-01, polish-cli-wording: trigger checked: watch --once median 62 ms (HEAD 71 ms), unchanged by this change; above 45 ms before it`
5. **A piped empty answer joins the error to the prompt's line** (QA observation 1).
   `printf '\n' | tq add` gives `Title: tq: A title is required.` on standard error. It
   matches the spec, which ends the line only when the input lacks one, and a terminal's
   echo hides it. I recommend a backlog item, small, along with one other leftover:
   - the priority refusal still quotes with repr (`Unknown priority "don't"`), as before
     this change.

   The trigger would be the next wording change.

## Team cost

Agent cost, change polish-cli-wording (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 3,315,328 | 2.59 | 1.30 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 284,514 | 0.47 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 9,878,496 | 0.87 | 0.87 |
| software-engineer | claude-sonnet-5-5 | medium | 6 | 1,895,125 | 1.10 | 0.18 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,708,773 | 1.48 | 0.74 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 367,726 | 0.83 | 0.83 |
| test-engineer | claude-sonnet-5-5 | low | 14 | 7,750,672 | 3.33 | 0.24 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 893,687 | 1.14 | 0.57 |

Total 11.81 over 30 runs.

Lead session (PROPOSE, BUILD and VERIFY in one session; first call 44,451 tokens of
context): opus / high, 41,974,465 tokens, $16.42.

Work per backlog item (from `work --change`, abridged: every item's reviews are shared):

| Item | Maker runs (test / software) | Maker tasks |
|---|---|---|
| B-93 | 4 / 2 | 1.2, 1.3, 6.1 |
| B-61 | 11 / 5 | 2.1-2.2, 3.1-3.3, 4.1-4.3, 5.1-5.2 |
| B-63 | 7 / 3 | 1.2, 4.1-4.3, 5.1-5.2, 6.1 |
| B-86 | 2 / 2 | 2.1, 2.2 |
| B-99 | 9 / 4 | 2.1-2.2, 3.1-3.3, 4.1-4.3 |

Every run ended with a work record.

Estimate against actuals:

- Size: large. As estimated.
- Cost: $28.23 in all ($11.81 agents + $16.42 Lead, PROPOSE included). Estimated $30-52:
  **below the range**. The test engineer on sonnet/low was cheap per run, though 14 runs is
  more than planned. The six follow-up runs were caused by P-2 and by old tests the briefs
  did not name.
- Time: 96 minutes, from "apply" at 09:14 to G2 at 10:50. Estimated 60-120 min: **inside**.
  The two full QA passes took 9 minutes each.

## Tier changes

None.

Reply "accept", or say what to change.
