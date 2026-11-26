# Acceptance: fix-database-errors

## Outcome

- **No more tracebacks from storage.** A data folder that can't be written or created, a file that isn't a tq database, a database another program keeps locked past 5 seconds, or a disk that can't be read or written: each now ends in one `tq:` line. The line names the file or folder and says what to do, the exit status is 1, and nothing is changed.
- **Unknown IDs, however long.** A very long task ID is refused like any unknown ID: "There is no task #N.", with nothing changed.
- **A limit on IDs.** More than 1000 IDs in one `done`, `rm` or `restore` is refused before anything is read.
- **Closed pipes.** When the reader of `tq`'s output leaves early (`tq list | head -1` on a long list), `tq` stops silently with status 141, and the command's work is still done. A full disk on output gives one line and status 1.
- **Rules held by tests.** Storage's boundary turns the failures it can name into user errors, and leaves the rest alone as bugs (ADR-16). Fitness tests keep that in place, along with the remaining design rules of B-22.

## Demo

Run against a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`):

```
$ chmod a-w "$XDG_DATA_HOME/tq" && tq list
tq: Cannot write the task data in /tmp/…/tq: check that you may write to that folder and the files in it.
$ printf 'notes' > "$XDG_DATA_HOME/tq/tq.db" && tq list
tq: /tmp/…/tq/tq.db is not a tq task database. It has not been changed; move it aside to start a new one.
$ tq done 1 99999999999999999999
tq: There is no task #99999999999999999999.
$ tq done $(seq 1 1001)
tq: At most 1000 task IDs can be given at once; 1001 were given.
```

The QA engineer confirmed each of these on the installed command (QA-031 and QA-043 to QA-047).

## Gates

- `ruff check` / `ruff format --check` (`--no-cache`): clean, 249 files.
- `mypy`: no issues in 28 source files.
- `pytest --cov`: **1389 passed**, 0 failed; branch coverage **100.00%** (floor 90%). This includes 8 end-to-end failure tests with a real 5-second lock.
- `check_traceability.py`: OK. `openspec validate --all --strict`: 8 passed.
- QA pack: 52 scenarios, 48 passed, 4 known (D-04, D-05, D-06, D-10), 0 failed. `--check-defects`: 4 open, 0 blocking.
- Mutations:
  - 6 proposed by the code review, run after the fixes: 5 caught, and 1 still passes as intended, which proves the pipe test no longer races.
  - 0 survived.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer (proposal) | opus / medium | 7 | 7 | 0 | 0 | 0 |
| solution-architect `decide` ADR-16 | opus / medium | draft + 3 notes | applied | 0 | 0 | 0 |
| solution-architect `review` | opus / medium | 5 | 4 | 1 (B-23) | 0 | 0 |
| code-reviewer | fable / high | 14 + 4 seen in passing | 12 | 0 | 1 (F-01) | 1 (F-11) |
| qa-engineer | sonnet / high | 1 new defect + 3 observations | 2 | 0 | 1 (D-10) | 1 |

## Findings

- **Architect review:**
  - Storage translated every `sqlite3.Error`, against ADR-16 rule 3. Fixed: it now translates only named conditions, and `IntegrityError` and unknown errors pass through as bugs.
  - The design described a decorator that was never built. Corrected.
  - The storage rule overstated the boundary. Rescoped, with new fitness tests for the store methods and the service imports.
  - Two `Raises:` contracts were incomplete. Fixed.
  - `cli/__init__.py` is full at 200 lines: **backlog**, B-23's trigger now fires before the B-21 change.
- **Code review, auto-fixed:**
  - F-02: the pipe scenario could race. The test output is now three times the pipe size, and 25 of 25 runs pass.
  - F-03: the "refused before any read" test could not fail. It now patches the right name and records calls, and the mutation is caught.
  - F-04: a folder with no write permission and no database yet now gets the "cannot write" advice.
  - F-05: a data location that is a file gets the system's reason instead of a false "may not write".
  - F-07: the chunking test now asserts the 999 limit.
  - F-08: an unreachable `PermissionError` branch is removed.
  - F-10: a full disk on output gives one line and status 1, not a traceback.
  - F-12: one `Raises:` line per error.
  - F-13: the fitness check now requires exactly one translation block.
  - F-14: constants and an attribute name tidied.
  - Also: the generic database error now says what to do.
  - F-06 and F-09 were already fixed in the architect round.
- **Code review, dismissed (minor):** F-11, "check the limit before opening the database". The spec's "before reading or changing any task" holds, and `cli` has no room (B-23).
- **QA:**
  - D-01, D-02, D-03, D-07 and D-08 verified fixed. D-09 (the lock crash) is logged and fixed; the QA runner cannot hold a lock (B-20), so the end-to-end test verifies it.
  - **D-10 (new):** an ID longer than 4300 digits gets an unclear usage error. That is Python's digit limit. There is no traceback, but it contradicts "an ID of any length". **Escalated.**
  - The rule "fixed-in must name an archived change" made the defect test fail while a fix is in progress. Auto-fixed: an in-progress change name is now accepted.

## Decisions for you

1. **ADR-16 (proposed), "Error messages do not depend on the command; command-line hints are added in `cli`".** I recommend accepting it. This change applies its storage rules. Moving the existing hints waits for the B-21 change, as the record says.
2. **The closed-pipe scenario is wrong in practice (code review F-01).** "Given 200 active tasks … exits with status 141" is false in a real terminal: 200 lines fit in the pipe, so `tq` finishes before `head` leaves and exits 0, which is correct behavior. The in-process test reaches 141 only by shrinking the pipe. I recommend changing the Given to **"Given 20 000 active tasks"**, more than any pipe holds, and aligning the step. The end-to-end test already does both cases. "accept" includes this edit; say "keep the scenario" otherwise.
3. **D-10, IDs longer than 4300 digits.** I recommend deferring it to the B-19 change, where ID and option parsing are touched anyway (D-06), and tagging it `deferred: B-19`. It is `wrong`, not a crash, and needs nobody's real data.

## Team cost

API list-price equivalents, from `agent_costs.py report --change fix-database-errors`:

| Agent | Model | Effort | Runs | Cost |
|---|---|---|---|---|
| code-reviewer | fable | high | 1 | 3.62 |
| solution-architect | opus | medium | 2 | 1.08 |
| qa-engineer | sonnet | high | 1 | 0.95 |
| spec-reviewer | opus | medium | 1 | 0.29 |
| **Agents** | | | 5 | **5.94** |

- **Lead** (this session, opus / high): 28.66 in total, of which about 18.90 since the last change. That covers this change and the Stage 2 drafting. The Lead is again about three quarters of the spend.
- The Fable code review cost 61% of the agent spend. At your request it no longer runs on Fable.

## Tier changes

- `code-reviewer`: the Fable raise for error-handling and cross-layer changes is removed; it runs on opus / high. Your decision, 2026-11-26.

Reply "accept", or say what to change.
