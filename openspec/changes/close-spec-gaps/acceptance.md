# Acceptance: close-spec-gaps

## Outcome

- A title piped into `tq add` now ends the `Title:` line, so an error starts on its own
  line: `printf '\n' | tq add` prints `Title: `, then `tq: A title is required.` (B-102).
  A typed answer at a terminal looks as before.
- Every message of `tq` that repeats a value the user typed (or set in `TZ`) now quotes it
  the same way: in single quotes, as typed, with control characters written as escapes.
  `tq add call -p "don't"` says `Unknown priority 'don't'` (it said `"don't"`), and a
  mistyped command holding an escape sequence no longer reaches the terminal raw: `tq
  $'ls\x1b[2J'` says `tq: unknown command 'ls\x1b[2J'.` (it cleared the screen). This
  covers eleven messages: priority, task ID, four due-value messages, "Only ... reads as a
  due time", the dash title hint, the `TZ` warning, the word after `--version` and the
  unknown command or option. A fitness test keeps new messages on the same helper.
- The specs close the gaps of the whole-spec reviews (B-69): the done and bin views' tie
  order, the `[priority]` and empty-title rules stated once, the exact messages and status 2
  of the ID refusals of `done`, `rm` and `restore`, abbreviated options refused by `purge`
  and `watch`, every task of one `done` or `rm` getting the same time, and the
  configuration file defined in user terms.

## Demo

Against a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`):

```
$ printf '\n' | tq add
Title: 
tq: A title is required.
[exit 1]
$ tq add call -p "don't"
tq: Unknown priority 'don't'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq $'ls\x1b[2J'
tq: unknown command 'ls\x1b[2J'. Try 'tq --help'.
[exit 2]
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.17ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.0s  609 files already formatted
ok    mypy                    0.3s  Success: no issues found in 106 source files
ok    pytest --cov           16.6s  3758 passed in 16.01s | TOTAL 4349 0 1048 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       1.1s  Totals: 14 passed, 0 failed (14 items)
7 of 7 gates passed.
```

QA: the first scripted pass (before the fixes) had 187 scenarios, 184 passed and 3 failed
(QA-027, QA-093, QA-058: they expected the old prompt line, and QA updated them to the
change's contract). After QA's run: 193 of 193 passed, 0 open defects. After the review
fixes (`fixes` task): 193 of 193 passed, 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 5 | 5 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 8 | 7 | 1 (B-108, with F-01 of round 2) | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 3 | 3 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 1 | 1 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 5 | 5 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 4 observations | - | - | - | - |
| test-engineer (7 runs), software-engineer (2 runs) | sonnet / low, sonnet / medium | 2 doubts | 2 | 0 | 0 | 0 |

## Findings

Spec review (PROPOSE, `docs/reviews/spec-review/2026-12-02-close-spec-gaps.md`), all fixed
in the delta: F-01 major (tie order relied on an unstated "one time per command": stated in
"Mark tasks done" and "Remove tasks to the bin"), F-02 minor ("Impossible calendar value"
restated another requirement's message), F-03 and F-04 minor (wording), F-05 minor (undo's
status 2).

Makers:
- test-engineer, spec-doubt minor: three of D2's messages cannot be reached with an
  apostrophe; accepted, their tests pin the quotes with an ordinary value (task 1.4
  corrected).
- test-engineer, spec-doubt major: failure-reporting's "Reader goes away before the title
  is asked for" pinned `Title: ` with no line end for a piped answer; the scenario follows
  the user's choice now (`Title: ` and a line end); see Decisions made for you.
- software-engineer: six older tests expected the old prompt line; updated by the test
  engineer (no dispute).

VERIFY, round 1:
- code-reviewer F-01, ux-reviewer F-01, solution-architect F-01 | contract-drift / abstraction | major | auto-fix: the four `render/hints.py` messages repeated a typed word in hand-typed quotes with control characters raw; now `quoted`, with unit tests and a scenario; D2 corrected.
- code-reviewer F-02 | test-weakness | minor | auto-fix: the day-month message's quotes untested; the mutation `{quoted(first)}` -> `{first}` now fails 7 tests.
- code-reviewer F-03 | test-weakness | minor | auto-fix: a prompt-order test that could not see the order, deleted.
- code-reviewer F-04 | simplification | minor | auto-fix: `TerminalInput(echo=False)` replaces a third terminal stand-in; one last-line step.
- code-reviewer F-05 | readability | minor | auto-fix: two tests still expected `repr`.
- solution-architect F-02 | fitness-gap | minor | auto-fix: `test_messages_quote_values_only_through_quoted`, proven on a sample of each form, and a rule line in `.claude/rules/architecture.md`.
- prompt-auditor F-01, F-02 | ambiguous-instruction | major | auto-fix (docs, Lead lane): the roster entry now holds a grooming that falls due mid-run, runs R-07 early, and says how PROPOSE works without an interview.
- prompt-auditor F-03 | stale-reference | minor | auto-fix: the up-front interview rule is in `change-lifecycle` PROPOSE step 2, and L-53 points there.

VERIFY, round 2 (reruns on the fix diff):
- code-reviewer F-01 | contract-drift | major: argparse's own `ignored explicit argument "don't"` line breaks the new requirement's "single quotes". Under L-53 a reversible, in-scope escalation takes the Lead's recommendation; see Decisions made for you.
- code-reviewer F-02 | rule-violation | minor | fixed: D2's sentence and stale line numbers.
- code-reviewer F-03, solution-architect F-01 | readability / fitness-gap | minor | fixed: the fitness test's docstring and the rule line name `_APP_ID` and what the test cannot see.
- prompt-auditor F-01, F-02 | minor | fixed: the rule line covers the `TZ` value and the test's full reach; the grooming hold names every Rituals trigger.
- ux-reviewer: no findings.

QA observations (low, not defects): the runner cannot see a missing line end, so the
terminal case is covered by the behavior tests only; QA-027 and QA-194 overlap; the usage
line of `tq done "don't"` is matched with `<ANY>`; the runner reports the first mismatch
only.

Process (Lead, minor):
- My first mutation script restored a file with `git checkout`, which cannot restore the
  untracked `src/tq/domain/quoting.py`; the mutated file stayed changed for one command.
  I saw it in the output, restored it by hand at once, and the gates passed after. The
  script now copies the file aside and compares it after the restore.
- The `red` task stops at a module that fails at import (B-94's known gap); I ran it
  without `test_quoting.py` and checked that module's `ModuleNotFoundError` by hand.
- No run passed its time box.

## Maker edits to watched paths

- `tests/unit/test_architecture_rules.py`: 76 lines added, the new fitness test and its
  checker (architecture review F-02); no existing check changed.
- New files: none in the watched paths.

## Decisions for you

- RK-01 gets one line in its mitigation: "close-spec-gaps (2026-12-02): trigger checked,
  `domain.quoting` joins the start-up path, no new extension import (`unicodedata` was
  already loaded)" (the architecture review's proposal). check-hook-startup measures the
  installed command next.

## Decisions made for you

- The failure-reporting scenario "Reader goes away before the title is asked for" now
  expects `Title: ` and a line end. Recommendation taken: follow the contract you chose
  ("always end the line") rather than make the closed-pipe case an exception, because the
  scenario pipes its answer like any other.
- The quoting fix went beyond the priority refusal (B-102 named only that) to all eleven
  messages that repeat a typed value. Recommendation taken: one helper and one rule,
  because the same word gave different quotes in different messages, and four of them sent
  control characters to the terminal raw.
- The new requirement leaves the command-line parser's own wording as it is
  (`unrecognized arguments:` lists the words raw; `ignored explicit argument` quotes with
  `repr`). Recommendation taken: narrow the requirement to `tq`'s own messages and defer
  the parser's lines to B-108 (placed under "Not yet placed"), because changing them
  needs an override of the parser's errors and new scenarios, outside this change.

## Team cost

Agent cost, change close-spec-gaps (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,308,150 | 1.82 | 0.91 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,106,009 | 1.09 | 0.55 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,008,700 | 0.06 | 0.06 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 341,292 | 0.23 | 0.11 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,031,680 | 1.15 | 0.57 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 604,518 | 0.75 | 0.75 |
| test-engineer | claude-sonnet-5-5 | low | 7 | 2,859,480 | 1.42 | 0.20 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 458,228 | 0.63 | 0.31 |

Total 7.14 over 19 runs (the last test-engineer run, $0.04, was harvested after the report
ran). Lead session so far: $11.63 (this session also runs the next three changes; this is
its share up to this report). First call: 44,669 tokens of context.

Work per backlog item (from `work --change`): B-102 and B-69 share the reviewers' runs;
the test engineer's 7 runs wrote 29 files for B-102 and 13 for B-69; the reviewers raised
22 findings across both. One run without a record: the test engineer's docstring run
("no item", $0.04), whose brief named B-102 but whose record came after the harvest.

Estimate against actuals:
- Size: medium as estimated (46 changed files and 4 new, 17 scenarios at PROPOSE, 22 by the
  end, 7 code points at the start, 12 after the scope grew).
- Cost: about $18.8 (agents 7.14, Lead 11.63), inside $12-24.
- Time: about 75 minutes from G1 (07:40) to this report, outside 25-55: two full QA passes
  of 12 minutes each (`quoting.py` was not in `qa/areas.json`, so the first pass ran every
  scenario) and a second review round after the scope grew.

## Tier changes

None.

Accepted by the Lead under L-53.
