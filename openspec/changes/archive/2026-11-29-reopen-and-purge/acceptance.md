# Acceptance: reopen-and-purge

## Outcome

- **`tq undo 3`** puts a task marked done by mistake back on the active list, with its own
  priority and due time. Marking it done again records the new time. A task that is not
  done gets `#3 is not done` (exit 0). A task in the bin is refused with "restore it first".
- **`tq purge 3 5`** and **`tq purge --all`** erase tasks in the bin for good.
  - Purge lists them in the `list --bin` format and asks `Erase 2 tasks for good? [y/N]`.
    Only `y` or `yes` (any letter case) erases.
  - Anything else, an empty line, Ctrl-D or Ctrl-C erases nothing: `tq: Nothing erased.`,
    exit 1, or exit 130 for Ctrl-C.
  - `--yes` (`-y`) skips the question. Without it, purge refuses when standard input is not
    a terminal, including when it is closed.
  - Only tasks already in the bin can be erased. A task restored, or newly removed, while
    the question waits is never erased by mistake.
  - Erased IDs are never given again.
  - The file is not scrubbed, by your choice at G1 (RK-11, accepted).
- `tq --help` lists both commands.
- The rest is under the hood:
  - the task-state rules are pure domain checks (B-49);
  - the service has one way to add a task (B-62);
  - B-52's spec gaps are closed: repeated IDs, ID `0`, mixed states, the 1000-ID
    boundaries, a closed output pipe for `undo`/`rm`/`restore`/`purge`, and the attached
    priority forms.
- A pre-existing crash is fixed as well: `tq add` with standard input closed printed a
  traceback.

## Demo

A throwaway data directory, `TZ=UTC`. In the terminal run, `y` was typed ahead, so its echo
comes first.

```
$ tq add buy milk -p high
added #1  buy milk  [high]
$ tq add call mom
added #2  call mom
$ tq done 1
done #1  buy milk
$ tq undo 1
undone #1  buy milk
$ tq list
#1  high  -  buy milk
#2  -     -  call mom
$ tq undo 1
#1 is not done
$ tq rm 2
removed #2  call mom  (restore with: tq restore 2)
$ tq purge 2 </dev/null
tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.
[exit 1]
$ tq purge 2          (at a terminal, answering y)
#2  -  Sun 29 Nov 16:02  call mom
Erase 1 task for good? [y/N] y
erased #2  call mom
$ tq list --bin
Nothing in the bin.
$ tq restore 2
tq: There is no task #2.
[exit 1]
$ tq add next task
added #3  next task
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.15ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.1s  488 files already formatted
ok    mypy                    0.1s  Success: no issues found in 93 source files
ok    pytest --cov           57.1s  3735 passed in 56.54s | TOTAL 4024 0 1052 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       1.1s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

The QA scripted pass (the `fixes` task, after all code fixes) ran 117 scenarios: 115
passed, 2 known (D-11), 0 failed. The defect check: 1 open, 0 blocking.

The gate's `pytest --cov` run took 57 s. It was 53 s at the last CLOSE, and the parking
trigger for the testing improvements is 60 s (RK-08).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (2 runs, PROPOSE) | opus / medium | 18 | 18 | 0 | 0 | 0 |
| solution-architect decide (1 run, PROPOSE) | opus / medium | 4 | 3 | 0 | 1 (decided at G1) | 0 |
| test-engineer (10 runs) | sonnet / low | 0 | – | – | – | – |
| software-engineer (5 runs) | sonnet / medium | 4 disputes | 4 (test side) | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 7, plus 1 mutation survived | 7 + 1 | 0 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 3 | 2 | 0 | 1 | 0 |
| ux-reviewer (1 run) | opus / medium | 3 | 3 | 0 | 0 | 0 |
| qa-engineer (1 run) | haiku / high | 0 defects, 5 observations | 0 | 2 (B-92, B-61) | 0 | 3 |
| prompt-auditor (1 run) | opus / high | 0 | – | – | – | – |

## Findings

**PROPOSE** (fixed before G1, or decided there):

- Spec review 1, all accepted and fixed in the deltas (spec-reviewer;
  `docs/reviews/spec-review/2026-11-29-reopen-and-purge.md`).
  - 3 major:
    - F-01: "Removed tasks stay recorded" contradicted purge.
    - F-02: very long IDs for undo and purge.
    - F-03: a scenario without a clock.
  - 7 minor (F-04 to F-10).
- Spec review 2 (after B-52 joined), all accepted and fixed
  (`docs/reviews/spec-review/2026-11-29-reopen-and-purge-2.md`).
  - 1 major, F-01: undo/purge usage scenarios passed before the commands existed.
  - 7 minor, F-02 to F-08. F-08 gave purge its own capability, `task-purge`.
- Architect decide (solution-architect).
  - F-01 major: erased text stays readable in the file. You chose plain delete at G1, and
    RK-11 is accepted.
  - F-02 to F-04 minor: the drivers updated, module placement planned, a fitness test for
    `DELETE` added. All done.

**BUILD**:

- software-engineer, test-dispute, major: a fitness test still listed the old command
  names. auto-fix: the test engineer updated it, and it was red until `purge` existed.
- software-engineer, test-dispute ×2, major: the purge usage-error step required a whole
  stderr line, while argparse prefixes `tq purge: error: `. auto-fix: the step accepts the
  prefixed line; the scenario is not edited.
- software-engineer, test-dispute, minor: a unit test did not drain the captured `add`
  output. auto-fix.

**VERIFY, round 1**:

- code-reviewer F-01, error-path, major: with stdin closed, `tq purge 1` and `tq add` gave
  a traceback. Confirmed by running it. auto-fix:
  - `cli.run` reads a missing stdin as empty input;
  - 2 end-to-end tests run with fd 0 closed;
  - the mutation that removes the fallback turns both red.
- code-reviewer F-02, minor: the README purge paragraph left out the order, the empty bin,
  what `--all` erases and the limit. auto-fix.
- code-reviewer F-03, F-04, minor: test readability. auto-fix.
- code-reviewer mutations:
  - 4 of 5 were caught (`.strip()`, `check_all_in_bin` in `purge`, `if task.is_done`, the
    stdin fallback).
  - Dropping `flush=True` from the question survived, a confirmed test-weakness. A unit
    test now shows the question is flushed before the answer is read, and the mutation
    turns it red.
- solution-architect F-01, decision-violation, major: escalated, see "Decisions for you".
  Purge's text builders and parser sit in `cli/purge.py`, against ADR-16 rule 2, because
  `render.py` is at 198 of 200 lines and `parsers.py` at 195.
- solution-architect F-02, minor: `.claude/rules/storage.md` still said "nothing is
  deleted (ADR-07)". auto-fix: rewritten to cite ADR-24, and the prompt audit is clean.
- solution-architect F-03, minor: the delete fitness test counted lines and missed split
  literals. auto-fix: it uses `ast` constants and compares modules.
- ux-reviewer F-01 to F-03, minor: README wording ("undo it" for `rm`, "so is the whole
  command", "in any letter case"). auto-fix.
- ux-reviewer, seen in passing: the `format_task_in_bin` docstring. auto-fix.
- qa-engineer:
  - no defects, none regressed. QA-003 and QA-028 were updated for the new help lines,
    and 24 scenarios were added (QA-094 to QA-117).
  - observations 2 and "not covered" become backlog **B-92**: the QA runner needs a
    pseudo-terminal, a many-task database and long-ID tokens.
  - observations 3 and 5 join backlog **B-61** (polish-cli-wording): the joined multi-ID
    refusal, and `-p` with no value giving no title hint.

**VERIFY, round 2** (minor findings only, fixed with no third review):

- code-reviewer F-01, minor: the README did not give the `--all` order. auto-fix.
- code-reviewer F-02, minor: the closed-stdin `add` test never checked the prompt.
  auto-fix: it now checks stdout `Title: `; the mutation that drops the prompt turns it red.
- code-reviewer F-03, minor: a test docstring misdescribed line buffering. auto-fix.
- solution-architect rerun: no new findings. prompt-auditor: no findings.

**Dismissed**:

- QA observation 1: `tq purge -yy 1` is accepted. argparse reads `-yy` as `-y -y`, which is
  the same as giving `--yes` twice, so there is no ambiguity and nothing unsafe.
- QA observation 4: with a damaged database, the 1001-ID refusal comes after the database
  error. That is the same order as `done`. An unreadable file is not "reading a task".
- Code review, seen in passing: `bin_tasks` takes the write lock briefly for its check. The
  architect weighed it against QS-02: it holds no lock while you answer.

**Process** (minor):

- P-1: ticking group 1's tasks made the traceability gate check all of the change's
  scenarios. Every maker gate in groups 2 to 4 showed expected traceability failures for
  later groups. The briefs said so. I propose no item, since this is tooling that blocks
  nothing (L-46).
- P-2: the group 2 test-engineer run ended without a work record. It is the "no item" row,
  $0.34.
- P-3: `ruff check --fix` sorted an import of a not-yet-existing module into the wrong
  group. It cost one follow-up test-engineer run in group 1, and later briefs said not to
  run it on such files.
- P-4: the group 1 brief did not name the architecture test's list of service modules
  (`Widened`). Later briefs named the fitness rules.
- Time boxes: no run overran.

## Maker edits to watched paths

```
tests/unit/test_architecture_rules.py | 75 ++++++++++++++++++++++++++++++++++-
1 file changed, 73 insertions(+), 2 deletions(-)
```

All test-engineer edits:

- `"new_task.py": {}` in the service-to-storage map (group 1);
- the command-names list with `purge` and `undo` (group 4);
- the D6 delete-statement fitness test with its sample tests, rewritten on `ast` in VERIFY
  (architect F-03).

No new watched files.

## Decisions for you

1. **ADR-24 (proposed): "Purge erases tasks in the bin for good, after a question or --yes;
   IDs are never reused and rm still moves to the bin".** It supersedes ADR-07 and records
   your plain-delete choice (rule 9). I recommend accepting it: the change is built to it,
   and every review checked against it.
   - "accept" sets it `accepted` with `supersedes: ADR-07`.
   - ADR-07 becomes `superseded`.
   - ADR-08's consequence line "There is no command to reopen a done task (B-16)" is
     replaced.
2. **Where a command's own texts live** (architect F-01, major).
   - **The problem:** ADR-16 rule 2 puts hint texts in `render`. `render.py` is at 198 of
     200 lines, so the design put purge's question, `erased` line, refusal and parser in
     `cli/purge.py`.
   - **The draft:** the architect drafted ADR-25. Rule 1: a parser or text used by only
     one command may live in that command's `cli` module, as pure functions or constants
     that never print. Rule 2: texts shared by several commands stay in `render`. Rule 3:
     it amends ADR-16 rule 2. The draft also says the refusal that pairs with
     `format_task_in_bin` must move to `render`, which needs `render.py` split first.
   - **My recommendation:** accept ADR-25 with rules 1 and 3 and with rule 2 as "shared
     texts stay in `render`". Then `format_task_not_in_bin`, which only purge uses, stays
     in `cli/purge.py` and nothing moves now. Also add **RK-12** (below) with the
     mitigation "split `render.py` by job before polish-cli-wording".
   - **Why:** no code has to move in this change, and one recorded rule ends the guessing
     about where a new text goes.
   - **The alternative:** keep ADR-16 as is and open a code change that splits `render.py`,
     then moves purge's texts. That costs about a small change.

   RK-12 draft:
   - status: open; likelihood: high; impact: low; since: 2026-11-29, reopen-and-purge.
   - statement: If `render.py` (198/200) and `cli/parsers.py` (195/200) stay at the limit,
     then each new text or parser is put wherever there is room, and a reviewer can no
     longer tell where a command's wording lives, against QS-03 for the user who reviews
     the code.
   - mitigation: reduce: ADR-25, and split `render.py` by job before polish-cli-wording
     (plan row 19).
   - owner: solution architect.
   - review: the PROPOSE of the next change that adds user-visible text or a parser.
   - links: QS-03, ADR-16, ADR-25.
3. **Where purge's list and question go** (code reviewer, seen in passing).
   - **The problem:** they go to standard output, as the spec says and as `add`'s `Title:`
     prompt does. With `tq purge 1 > out.txt` at a terminal you would see neither, and
     typing `y` would still erase.
   - **My recommendation:** keep standard output now, and add "prompts (`Title:`, purge's
     list and question) on standard error" to B-61 for polish-cli-wording.
   - **Why:** both prompts should move together under one spec change. It is rare, and purge
     still erases only tasks you put in the bin.
4. **Register entries** of this change:
   - RK-10 (open) and RK-11 (accepted) are already in `docs/architecture/risks.md`;
   - RK-12 is the draft above. "accept" writes it.
5. **After CLOSE**, as you asked, I groom the backlog and the plan: closed items under Done,
   the strategy of L-46 applied, and `PLAN.md` made short and easy to scan. You approve its
   brief.

## Team cost

Agent cost, change reopen-and-purge (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,709,119 | 1.83 | 0.91 |
| prompt-auditor | claude-opus-5-5 | high | 1 | 86,000 | 0.23 | 0.23 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 8,879,386 | 0.72 | 0.72 |
| software-engineer | claude-sonnet-5-5 | medium | 5 | 1,102,163 | 0.73 | 0.15 |
| solution-architect | claude-opus-5-5 | medium | 3 | 1,071,082 | 1.67 | 0.56 |
| spec-reviewer | claude-opus-5-5 | medium | 2 | 448,299 | 0.92 | 0.46 |
| test-engineer | claude-sonnet-5-5 | low | 10 | 6,303,944 | 2.78 | 0.28 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 200,527 | 0.41 | 0.41 |

Total 9.29 over 25 runs.

Lead session, run 4a6f6dfb (the whole session, PROPOSE included): claude-opus-5-5 / high,
58,702,023 tokens, **$19.58**. Its first call held 44,346 tokens of context, under the
50,000 mark.

Work per backlog item: from `work --change reopen-and-purge`. A run serving several items
is counted under each.

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-15 | code-reviewer | 2 | 1.83 | - | 7 (1 major, 6 minor) | 0 |
| B-15 | prompt-auditor | 1 | 0.23 | - | - | 0 |
| B-15 | qa-engineer | 1 | 0.72 | - | - | 17 |
| B-15 | software-engineer | 3 | 0.46 | 2.3, 4.3 | 3 (2 major, 1 minor) | 10 |
| B-15 | solution-architect | 3 | 1.67 | - | 7 (2 major, 5 minor) | 0 |
| B-15 | spec-reviewer | 2 | 0.92 | - | 18 (4 major, 14 minor) | 0 |
| B-15 | test-engineer | 5 | 1.20 | 4.2 | - | 21 |
| B-15 | ux-reviewer | 1 | 0.41 | - | 3 (3 minor) | 0 |
| B-16 | code-reviewer | 2 | 1.83 | - | 7 (1 major, 6 minor) | 0 |
| B-16 | qa-engineer | 1 | 0.72 | - | - | 17 |
| B-16 | software-engineer | 3 | 0.44 | 2.3, 3.3 | 1 (1 major) | 12 |
| B-16 | solution-architect | 3 | 1.67 | - | 7 (2 major, 5 minor) | 0 |
| B-16 | spec-reviewer | 2 | 0.92 | - | 18 (4 major, 14 minor) | 0 |
| B-16 | test-engineer | 3 | 0.68 | 3.2 | - | 15 |
| B-16 | ux-reviewer | 1 | 0.41 | - | 3 (3 minor) | 0 |
| B-49 | code-reviewer | 2 | 1.83 | - | 7 (1 major, 6 minor) | 0 |
| B-49 | qa-engineer | 1 | 0.72 | - | - | 17 |
| B-49 | software-engineer | 1 | 0.22 | 2.3 | - | 6 |
| B-49 | solution-architect | 3 | 1.67 | - | 7 (2 major, 5 minor) | 0 |
| B-49 | spec-reviewer | 2 | 0.92 | - | 18 (4 major, 14 minor) | 0 |
| B-49 | ux-reviewer | 1 | 0.41 | - | 3 (3 minor) | 0 |
| B-52 | code-reviewer | 2 | 1.83 | - | 7 (1 major, 6 minor) | 0 |
| B-52 | qa-engineer | 1 | 0.72 | - | - | 17 |
| B-52 | solution-architect | 2 | 1.18 | - | 3 (1 major, 2 minor) | 0 |
| B-52 | spec-reviewer | 1 | 0.53 | - | 8 (1 major, 7 minor) | 0 |
| B-52 | test-engineer | 1 | 0.49 | 5.1 | - | 7 |
| B-52 | ux-reviewer | 1 | 0.41 | - | 3 (3 minor) | 0 |
| B-62 | code-reviewer | 2 | 1.83 | - | 7 (1 major, 6 minor) | 0 |
| B-62 | qa-engineer | 1 | 0.72 | - | - | 17 |
| B-62 | software-engineer | 1 | 0.12 | 1.3 | - | 3 |
| B-62 | solution-architect | 3 | 1.67 | - | 7 (2 major, 5 minor) | 0 |
| B-62 | spec-reviewer | 2 | 0.92 | - | 18 (4 major, 14 minor) | 0 |
| B-62 | test-engineer | 2 | 0.27 | 1.2 | - | 3 |
| B-62 | ux-reviewer | 1 | 0.41 | - | 3 (3 minor) | 0 |
| no item | test-engineer | 1 | 0.34 | - | - | 6 |

One run has no record: the group 2 test-engineer run (`adabb2b4`). Its report ended
without a work record (P-2).

**Estimate against actuals:**

| | Estimate (at G1, with B-52) | Actual | |
|---|---|---|---|
| Size | large | large: 5 groups, about 50 files, 2 new commands | inside |
| Cost | $35-58 from G1 to G2 | $28.87 for the whole session ($9.29 agents + $19.58 Lead), PROPOSE included | **below the range** |
| Time | 55-110 min from G1 to G2 | about 65 min (17:03 to 18:08) | inside |

Cost came in below the range because the makers' runs were cheaper than the comparables
suggested: $3.51 for 15 runs. B-52's scenarios needed no code. The estimates record gets
this row at CLOSE.

## Tier changes

None.

Reply "accept", or say what to change.
