# Acceptance: fix-red-ids-and-qa-commands

## Outcome

- **B-87:** the `red` task reads parametrized test ids that hold spaces. During this change
  it reported them `MISSING`, and now it reads them whole.
- **B-88:** the QA engineer's agent file has a table of the commands its hook denies, each
  with a replacement. A test checks the table against the QA guard, the way the makers'
  tables are checked.
- **B-89:** the test database exists at `~/.local/share/tq-test/tq/tq.db` and persists
  between sessions. The hook that guessed from shell text whether `tq` would run is **off**,
  by the user's request at VERIFY ("turn off that hook!!!"): `.claude/settings.json` is now
  `{}`. Nothing prompts any more. The real data is protected by the rule in `CLAUDE.md`
  (Safety): every command that runs `tq` names an absolute data home, usually
  `XDG_DATA_HOME=$HOME/.local/share/tq-test`. The guard's rewrite-and-ask code, which was
  built and tested in this change, is still in `scripts/` but no hook calls it. Its
  deletion is under Decisions.
- **Strategy (L-46):** the user chose to finish this change, then freeze tooling. They also
  chose a light lane for small tooling fixes, rituals every 8 changes, and dropping the
  tooling backlog items that have no blocking trigger. These apply at the next grooming.

## Demo

Through the live hook, before it was turned off. The command ran `tq` only if a data home
was set:

```
$ echo "data home: $XDG_DATA_HOME"; test -n "$XDG_DATA_HOME" && tq list
data home: /home/asher/.local/share/tq-test
#1  -  -  demo task from the live hook check
```

The real database was last changed on 2026-11-25 20:51, and the test database was created
at 16:05 today. No command in this change touched the real database.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.17ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  464 files already formatted
ok    mypy                    0.2s  Success: no issues found in 89 source files
ok    pytest --cov           53.0s  3583 passed in 52.45s | TOTAL 3881 0 1024 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA, after the fixes: the scripted pass ran 93 scenarios, with 92 passed, 1 known (QA-085,
D-11), 0 failed and 0 fixed?. The defect check found 1 open defect, none blocking.
Exploration (R-22) ran before the fixes (L-34).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 14 | 8 | 0 | 1 | 5 |
| prompt-auditor (2 runs) | opus / high | 5 | 5 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 1 | 1 | 0 | 0 | 0 |

## Findings

First round:
- **CR F-01 (major), auto-fixed.** Clearing or un-exporting the data home undid the rewrite.
  The ask now covers `env -i`, `export -n`, a quoted `unset`, `declare +x` and Python `env=`.
- **CR F-02 (major), auto-fixed.** An empty, relative or quoted-`~` value, or a quoted real
  home, now asks.
- **CR F-03, F-04, F-05, F-07, F-08 (minor), auto-fixed.** The untested regexes were replaced
  and their forms tested. The rewritten-command test now needs the export, and its mutation
  is caught. Quoted text is read as data. A docstring was corrected. A redundant assertion
  was deleted.
- **CR F-06 (minor), auto-fixed.** The proposal, design D3 and an ADR-12 note now describe
  what was built.
- **Found while fixing (Lead), auto-fixed.** `tq list; export XDG_DATA_HOME=/tmp/x` ran `tq`
  on the real data unasked. Every command that runs `tq` was then rewritten.
- **PA F-01 to F-04 (minor), auto-fixed.** The `CLAUDE.md` data home value was named. The
  profile's unset forms were spelled out. L-45's pointer was fixed. L-44's measure now counts
  QA runs.
- **QA F-01 (minor), auto-fixed.** The proposal still promised a "run `tq`" row. Corrected:
  the core may not name the product (design D3).

Rerun:
- **CR F-01 (major), escalated, below.** A value made from a variable passes as safe even
  when the variable is empty (`XDG_DATA_HOME=$D tq list` with `D` unset).
- **CR F-02, F-03, F-04, F-05 (minor), dismissed as moot.** They concern a missed `env -iv`
  and `exec -c`, unnormalized spellings of the real home, two untested pattern branches, and
  dead code in `guard_shell`. All are in the real-data guard, which no hook runs since the
  user turned it off. Its deletion is proposed below.
- **CR F-06 / PA F-01 (minor), fixed.** The profile's list of asking cases read as complete.
  It was rewritten when the hook went off.

Process (minor):
- **Repeated prompts.** The Lead's own commands made the guard prompt the user three times
  in this change:
  - two `python -c` probes holding sample commands, at PROPOSE;
  - one live check that used `printenv XDG_DATA_HOME`, at VERIFY.

  The last one led the user to turn the hook off (L-47).
- **Core-terms miss.** Design D3 first put the product and the runner's script in the QA
  table, which the core-terms test refuses. That took one extra test-engineer run.
- **Size limit.** The guard went past the scripts' 200-line limit twice. It was split into
  `scripts/guard_real_data.py`.
- **Time boxes.** No run overran its time box. The test engineer made 5 runs, the longest
  about 1 minute.

## Maker edits to watched paths

```
 tests/unit/test_claude_guard.py   | 259 +++++++++++++++++++++++++++++++++-----
 tests/unit/test_flow_red.py       |  46 +++++++
 tests/unit/test_guard_makers.py   |   1 +
 tests/unit/test_maker_commands.py |  58 +++++++--
 4 files changed, 325 insertions(+), 39 deletions(-)
```

All four are this change's tests, written by the test engineer to the brief. No assertion
was weakened. The changed real-database expectations follow design D7. No new watched files.

## Decisions for you

1. **Delete the unhooked real-data guard.** I recommend deleting it, as the first use of the
   light lane right after CLOSE, because no hook runs it. That means the real-database mode
   of `scripts/claude_guard.py`, `scripts/guard_real_data.py`, `scripts/guard_embedded.py`,
   `scripts/guard_python.py`, the `tq` reading in `scripts/guard_shell.py`, and their tests:
   about 500 script lines and 700 test lines. Its open finding (CR rerun F-01, major) and
   RK-06 and RK-09 go with it. The QA and maker guards keep the shared parts
   (`SHELL_OPERATORS`, `is_read_only_git`, the search check). The alternative is to keep the
   code unhooked, which leaves dead code and an open major finding.
2. **Risk register.** I recommend closing RK-09 (the hook's reliance on `updatedInput`) and
   RK-06 (the guard's fixed list of runners) with this change's commit, because no hook runs
   that code any more. A one-line diff for each: `status: open` becomes `status: closed`,
   with the reason "the user turned the real-data hook off (L-47)".

## Team cost

Agents: $3.40 over 10 runs.

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,167,721 | 2.05 | 1.02 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 441,679 | 0.71 | 0.35 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 1,158,337 | 0.03 | 0.03 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 595,916 | 0.61 | 0.12 |

The Lead's session cost $11.00. That figure covers the whole session, PROPOSE and the hook
docs lookup included. The first call carried 44,100 tokens of context.

Work per item (from `work --change`):
- B-87: code-reviewer 1 run, $1.40, 8 findings; test-engineer 1 run, $0.29, tasks 1.1, 2.1
  and 3.1, 3 files.
- B-88: code-reviewer 1 run, $1.40, 8 findings; prompt-auditor 2 runs, $0.71, 5 findings;
  qa-engineer 1 run, $0.03, 1 finding, 3 files; test-engineer 2 runs, $0.37, tasks 1.1,
  2.1, 3.1 and 3.3, 5 files.
- B-89: code-reviewer 2 runs, $2.05, 14 findings; prompt-auditor 2 runs, $0.71, 5 findings;
  qa-engineer 1 run, $0.03, 1 finding, 3 files; test-engineer 5 runs, $0.61, tasks 1.1,
  2.1, 3.1, 3.3 and 3.4, 8 files.

Every run had a work record.

Estimate against actuals:
- Size: medium, as estimated. It grew to 5 test-engineer runs against 1 planned.
- Cost: $14.40 against $10-18 (inside).
- Time: about 35 min from G1 to G2 against 25-50 (inside).

## Tier changes

None.

Reply "accept", or say what to change.
