# Design

## Context

Three tooling fixes, all in the Lead's lane for code (guard scripts, ADR-19) and the test
engineer's for tests. `tq`'s behavior and specs are unchanged (`skip_specs: true`).

- B-87: the red judge (`scripts/flow_red.py`, ADR-23) reads pytest's `-rA` summary with
  `OUTCOME = ^(PASSED|...) (\S+)(?: - (.*))?$`. An id with a space in its parameter part
  (`test_x[no heading]`) makes the whole line fail to match, so the id is reported `MISSING`.
- B-88: the QA engineer's agent file has no table of the commands its hook (`qa-bash`)
  denies. `tests/unit/test_maker_commands.py` checks the makers' tables against the maker
  guard only.
- B-89: the project hook (`claude_guard.py real-database`) asks whenever it reads a command
  as running `tq` with no `XDG_DATA_HOME`. False positives have reached the user three times
  (L-20, L-43, L-45). The user asked for a separate test database.

## Interview

No interview round: the intent of B-87 and B-88 is in the backlog, and the user stated
B-89's in their own words at PROPOSE: "Can you just create a separate database solely for
testing purposes!?" The test data home's place, its persistence and the remaining ask are
assumptions (proposal), shown at G1.

## Decisions

### D1 Files

| File | Lane | What |
|---|---|---|
| `tests/unit/test_flow_red.py` | test engineer | D2's tests |
| `tests/unit/test_maker_commands.py` | test engineer | D4's checker change and tests |
| `tests/unit/test_claude_guard.py` | test engineer | D5's tests |
| `scripts/flow_red.py` | Lead (guard script) | D2 |
| `scripts/claude_guard.py`, `scripts/guard_shell.py`, `scripts/guard_real_data.py` (new), `scripts/guard_makers.py` (its protected list) | Lead (guard scripts) | D5 |
| `tests/unit/test_guard_makers.py` | test engineer | D5 (the new script is protected) |
| `.claude/agents/qa-engineer.md` | Lead | D3 |
| `CLAUDE.md`, `docs/team/profile.md`, `STRUCTURE.md`, `docs/team/lessons.md` | Lead | D6 |

### D2 The red judge reads spaced parameter ids (B-87)

`scripts/flow_red.py`:

```python
# An id is a run of non-space characters, or one whose bracketed parameter part may hold
# spaces: up to the first "]" that ends the line or comes before " - " and the message.
OUTCOME = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S*\[.*?\]|\S+)(?: - (.*))?$")
```

The first alternative needs a `[` right after the id's non-space run, so an id with no
parameter part, whose message holds brackets (`FAILED tests/a.py::test_x - assert [1] == [2]`),
still takes the second alternative and keeps its message whole. The lazy `.*?` stops at the
first `]` after which the line can end or go on with ` - `, so a message that holds brackets
(`FAILED tests/a.py::test_x[a b] - assert [1] == [2]`) is not swallowed into the id. Nothing
else in the judge changes.

### D3 The QA engineer's table (B-88)

In `.claude/agents/qa-engineer.md`, after "How you run the product", one sentence that
points to the table, then a new section in the makers' format (L-44):

```
## Commands the hook denies

Each command on the left is denied; the one on the right does the same and is allowed.

| Denied | Use instead |
|---|---|
| `git -C /home/user/project diff --stat HEAD` | `git diff --stat HEAD -- qa` |
| `cd qa && ls scenarios` | `ls qa/scenarios` |
| `grep -rn "Given" qa/scenarios` | `grep -rn 'Given' qa/scenarios` |
| `grep -rn 'Given' qa/scenarios \| head` | `grep -rn -m 5 'Given' qa/scenarios` |
| `uv run python scripts/qa_run.py --all 2>&1 \| tail -20` | `uv run python scripts/qa_run.py --all` |
| `grep -rn 'Given' qa/scenarios 2>&1` | `grep -rn 'Given' qa/scenarios` |
| `cat qa/LOG.md \| tail -30` | `tail -n 30 qa/LOG.md` |
| `sed -n 10,40p qa/LOG.md` | the Read tool, with `offset` and `limit` |
```

The Lead checked every row against `decide("qa-bash", ...)` on 2026-11-29. The left column
is denied and the right column allowed.

Revised in BUILD: the agent file belongs to the team core, which may not name the product
or its scripts (`tests/unit/test_team_profile.py`). So the table has no row that runs the
product or the QA runner. The `2>&1` example is a search instead, and the agent file's
existing text already says to run the product only through the runner (profile: Scripts).

### D4 The table test covers the QA engineer (B-88)

`tests/unit/test_maker_commands.py`:

- `REQUIRED_FORMS` becomes a mapping by mode:
  `REQUIRED_FORMS: dict[str, tuple[str, ...]]`, with `test-bash` and `code-bash` holding
  today's tuple, and `qa-bash` holding `("git -C", "cd ", '"', "|", "2>&1", "sed -n")`.
  Revised in BUILD: `"uv run tq"` dropped, as D3 says.
- A new helper, `guard_allows(mode: str, command: str) -> bool`. For a maker mode it returns
  `maker_allows(mode, {"command": command}, ROOT)`. For `qa-bash` it returns
  `decide("qa-bash", {"tool_input": {"command": command}}, ROOT).kind == "allow"`.
  `guard_problems` calls it instead of `maker_allows`.
- `command_table_problems(text: str, mode: str) -> list[str]` keeps its signature and its
  problem wording. `mode` may now be `qa-bash`, and the forms checked are `REQUIRED_FORMS[mode]`.
- The module docstring says "hooked agents" (makers and the QA engineer).
- New sample tests: a good QA table (the D3 rows) has no problems in `qa-bash`; that table
  without its `git -C` row reports exactly `["no denied example of: git -C"]`; a row
  `| \`ls qa\` | \`ls qa/scenarios\` |` added to it reports exactly
  `["listed as denied, but the guard allows it: ls qa"]`.
- The real-file test's parameters gain `qa-engineer`. Its mode comes from its hook line
  (`claude_guard.py\" qa-bash`) through the existing regular expression.

### D5 The project hook sends `tq` to a test database (B-89)

The decision changes from "ask" to "rewrite". Claude Code applies a `PreToolUse` hook's
`updatedInput` without a permission decision, so the normal permission flow still decides
(hooks reference, checked 2026-11-29; RK-09).

Revised in BUILD: `scripts/claude_guard.py` would pass the scripts' 200-line limit
(`tests/unit/test_architecture.py`), so the real-data guard's texts and helpers move to a new
guard script, `scripts/guard_real_data.py`: `REAL_DATA`, `TEST_DATA`, `REAL_HOME_REASON`,
`ASK_REASON`, `sandbox_data_home` and `sandboxed`. `claude_guard.py` imports and uses them,
so `claude_guard.sandboxed` and the others still resolve for the tests. The new script joins
the protected guard scripts (`PROTECTED_SCRIPTS` in `scripts/guard_makers.py`, its test in
`tests/unit/test_guard_makers.py`), the profile's guard scripts and guard roles, and
`STRUCTURE.md`.

`scripts/claude_guard.py` (with `scripts/guard_real_data.py`):

- `Decision(kind: str, reason: str = "", updated_input: dict[str, object] | None = None)`.
  The new kind `rewrite` carries `updated_input`.
- `sandbox_data_home() -> Path`: `Path.home() / ".local" / "share" / "tq-test"`. `tq` then
  keeps its test database at `~/.local/share/tq-test/tq/tq.db`, which stays between
  sessions.
- `sandboxed(command: str, data_home: Path) -> str`: returns
  `f"export XDG_DATA_HOME={shlex.quote(str(data_home))}\n{command}"`. A newline, not `;`,
  keeps a leading comment or a here-document of the command intact. The export reaches every
  program and subshell the command starts.
- The `real-database` mode, for a `command` string:
  1. `points_tq_at_real_data(command, Path.home())`: answer `Decision("ask", REAL_HOME_REASON)`;
  2. otherwise, `runs_tq_without_sandbox(command)`: answer
     `Decision("rewrite", updated_input={**tool_input, "command": sandboxed(command, sandbox_data_home())})`
     (the other fields, such as `description` and `timeout`, are kept);
  3. otherwise `Decision("none")`. A missing or non-string command stays `none`.
- `REAL_HOME_REASON` (exact):
  `"This command points XDG_DATA_HOME at your real data, so tq would use your real task database (~/.local/share/tq/tq.db). Approve only if you mean your real data; without XDG_DATA_HOME the command runs against the test database (~/.local/share/tq-test/tq/tq.db)."`
- `ASK_REASON`, the fail-safe answer to input the guard cannot read, is unchanged.
- `main` prints a rewrite as
  `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": {...}}}`, with no
  `permissionDecision` and no reason. The other answers are printed as today.
- The module docstring describes the rewrite and the remaining ask.

`scripts/guard_shell.py`, revised in VERIFY (code review F-01, F-02, F-05). The first
version below listed the ways of pointing at the real data. The review found ways it missed,
each of which undoes the rewrite and reaches the real data without a question:
- `env -i`;
- `export -n`;
- a quoted `unset` name;
- `declare +x`;
- Python with `env=`;
- a value that `tq` does not treat as absolute (a quoted `~`, a relative path).

So the rule is now the other way round: a command that runs `tq` asks unless every mention
of `XDG_DATA_HOME` is a safe one.

- `points_tq_at_real_data(command: str, home: Path) -> bool` (same signature). It is true
  when the command would run `tq` whatever data home it sets, and also either clears the
  environment or mentions `XDG_DATA_HOME` in an unsafe way.
  - **Runs `tq`:** `runs_tq_without_sandbox` of the command with every `XDG_DATA_HOME=`
    renamed, so quoted text stays data (a test id or a commit message that holds a command
    does not ask).
  - **Clears the environment:** `env` with `-i`, `--ignore-environment` or `-` among its
    leading options, or `env=` (Python's `subprocess`).
  - **A safe mention of `XDG_DATA_HOME`** is either a read (`$XDG_DATA_HOME`,
    `${XDG_DATA_HOME}`) or an assignment whose value is absolute and is not the real data
    home. The value is read up to an unquoted space or `;&|)<>` and a backtick. An assignment
    that begins inside a quote starts in that quote.
  - **A value is absolute and not the real data home** when all of these hold:
    - a quoted `~` is not expanded, so it is not absolute;
    - without its quotes, the value starts with `/` or `$` once a leading `~`, `$HOME` or
      `${HOME}` is replaced by `home`;
    - with a trailing `/` removed, it is not `home/.local/share`.

    An empty or relative value fails: `tq` then falls back to the real data.
  - **Every other mention is unsafe** and asks: `unset`, `env -u`, `export -n`,
    `declare +x`, `printenv XDG_DATA_HOME` and the like. That is rare in a command that runs
    `tq`, and errs on the side of asking.

Revised again in VERIFY: the old check `runs_tq_without_sandbox` counts any assignment of
`XDG_DATA_HOME` anywhere in the command as a sandbox. So `tq list; export XDG_DATA_HOME=/tmp/x`
runs `tq` on the real data unasked. Every command that runs `tq` is now rewritten, whatever
data home it sets itself, and a data home the command sets still wins, since its assignment
comes after the export. `guard_shell.runs_tq(command: str) -> bool` is that check
(`runs_tq_without_sandbox` with the assignments renamed). The `real-database` mode is:
1. `points_tq_at_real_data`: ask;
2. otherwise `runs_tq`: rewrite;
3. otherwise none.

`may_reach_real_data` and its helpers live in `scripts/guard_real_data.py` (the size limit).

The first version, kept for the record:

- `points_tq_at_real_data(command: str, home: Path) -> bool`. It is true when the command
  names `tq` (`TQ_COMMAND` or `TQ_MODULE` finds it, or `runs_tq_without_sandbox` is true)
  and the text holds one of:
  - an assignment `XDG_DATA_HOME=<value>`, optionally quoted with `'` or `"`, whose value is
    empty, or is the real data home: `~`, `$HOME`, `${HOME}` or `str(home)`, then
    `/.local/share`, with or without a trailing `/`. The assignment ends at whitespace, `;`,
    `&`, `|`, `)` or the end of the text;
  - `unset` with `XDG_DATA_HOME` among its names;
  - `-u XDG_DATA_HOME`, `-uXDG_DATA_HOME` or `--unset=XDG_DATA_HOME` (`env`'s unset options).
- It reads the raw text with regular expressions, not the shell tokens. A quoted mention
  that names both `tq` and the real data home also asks. That is rare and errs on the safe
  side.
- `XDG_DATA_HOME=~/.local/share/tq-test`, `$(mktemp -d)` or any other absolute value does
  not match.

Considered and not taken: rewriting every Bash command, not only those read as running `tq`.
That is more robust against missed ways of running `tq` (RK-06), but it moves uv's,
openspec's and every other program's data home in every command, and it leaves the guard's
command reading unused. A settings `env` entry for `XDG_DATA_HOME` would do the same for the
whole session, Claude Code itself included (env-vars reference).

### D6 Docs and records

- `CLAUDE.md`, "Safety: the real database", replaced with:

  ```
  `~/.local/share/tq/tq.db` holds the user's real tasks. The project hook
  (`scripts/claude_guard.py`) runs every command it reads as running `tq` against a test
  database instead: it puts `export XDG_DATA_HOME=~/.local/share/tq-test` in front, so such
  a run uses `~/.local/share/tq-test/tq/tq.db`, which stays between sessions, and its output
  shows test tasks, not the user's. Run `tq` against the real database only when asked:
  set `XDG_DATA_HOME` to the real data home in the command, and the hook asks the user
  first. Every command opens the file, and the first run after an upgrade changes its
  schema, even `tq list`. A throwaway data directory still works:
  `XDG_DATA_HOME=$(mktemp -d) tq ...`.
  ```
- `docs/team/profile.md`, Running safely: a bullet for the test database
  (`~/.local/share/tq-test/tq/tq.db`, used automatically by the project hook), and the real
  data bullet saying that the hook asks only when a command points the data home at it.
- `STRUCTURE.md`: the `.claude/settings.json` line says that the hook sends `tq` to a test
  database and asks before a command reaches the real one.
- `docs/team/lessons.md`: L-45 (added at PROPOSE). L-44 gains a core line for
  `.claude/agents/qa-engineer.md` (the table of denied commands), and its adapter line says
  "each hooked agent's denied-command table".
- `docs/architecture/risks.md`: RK-09 (added at PROPOSE).

### D7 Test strategy, lint and coverage

- **Unit only:** the three test files. They call the guard and judge functions in-process.
  The existing subprocess tests of `claude_guard.py` keep `**os.environ` (ADR-18). Every
  test that reaches `sandbox_data_home()` pins `HOME` (with `monkeypatch.setenv`, or `env=`
  for a subprocess), so no test depends on the machine's home folder.
- **Tests that change (B-89 justifies each):** the real-database tests that expect `ask`
  for a command that runs `tq` without a data directory now expect `rewrite`, with
  `updated_input == {"command": sandboxed(command, <pinned home>/.local/share/tq-test)}`:
  `test_a_wrapped_tq_in_a_command_that_cannot_be_split_still_asks`,
  `test_running_tq_without_a_sandbox_asks`,
  `test_an_unsplittable_command_that_runs_tq_as_a_command_still_asks`,
  `test_a_python_string_that_runs_tq_asks_for_the_real_database`,
  `test_the_ask_reason_names_the_real_data_directory` (it moves to the real-home ask) and
  `test_the_script_answers_ask_in_the_documented_shape` (it becomes the rewrite shape, plus
  the real-home ask's shape). They are renamed to say what they now check. The garbage-input
  test keeps `ask`.
- **New names are reached through their modules** (`claude_guard.sandboxed`,
  `guard_shell.points_tq_at_real_data`), not imported by name, so that before the code
  exists each new test fails with an `AttributeError` and the test file still loads.
- **Gates:** ruff with `--no-cache`, mypy strict on `scripts/`, 100% branch coverage of
  `src/` and `scripts/` (the new guard lines are covered by D5's tests), the traceability
  check and `openspec validate`.
- **Package tree:** unchanged. The two new guard functions each have one caller, plus the
  tests; there is no new abstraction.

### D8 Reviews

- **Code review:** yes.
- **Prompt audit:** yes: the QA agent file, `CLAUDE.md`, the profile and the lessons record.
- **QA:** `/qa`. The QA agent file edit takes effect from the next session (L-37).
- **Architecture:** `/architect review` only if the candidates print a TRIGGER.
- **UX review:** none: no user-visible text path of `tq` changes. The guard's reason is
  team tooling.
- **Live check (G2 demo):** one command that runs `tq` through the live hook, printing the
  `XDG_DATA_HOME` it ran with, shows the rewrite works in this Claude Code (RK-09).

## Estimate

- **Counts:**
  - 3 task groups of tests with Lead code, and 1 of records;
  - maker runs: 1 test-engineer run for the three test files, and no software engineer
    (all code is in guard scripts);
  - about 18 files: 3 tests, 3 scripts, 5 instruction and team files, 4 records,
    4 change files.
- **Reviewers:** the code reviewer, the prompt auditor and QA.
- **Size:** medium: three small fixes, one of them a guard behavior with rewritten tests.
- **Comparables:**
  - tune-test-engineer-briefs: medium, 2 groups, 9 files, $8.46, 16 min;
  - use-sqlite-error-codes: small, 1 group, 17 files, $7.12, 14 min;
  - fix-lead-commands: large, guard fixes with many test cases, $18-35 estimated.

  Above the first two for the guard rewrite and its test changes.
- **Estimate: medium, $10-18, 25-50 min from G1 to G2.**

## Risks

- **RK-09 (new, in the register): Claude Code stops applying `updatedInput`.** Likelihood
  low, impact high: a command that runs `tq` would then reach the real database without a
  question. Mitigation: the tests pin the answer's shape, the G2 demo checks the live hook,
  and each retro looks at Claude Code's release notes.
- **This change: a request for the real tasks runs against the test database.** Likelihood
  medium, impact low: when the user asks to see the real tasks, a plain `tq list` shows test
  tasks. Mitigation: `CLAUDE.md` says how to reach the real data (an explicit
  `XDG_DATA_HOME`, which asks).
- **This change: the export moves the other programs' data home in a rewritten command.**
  Likelihood low, impact low: checked for `uv run` and `openspec`. Only commands read as
  running `tq` are rewritten.
- **RK-06 is unchanged.** A way of running `tq` that the guard does not read still reaches
  the real database, as it does today.
