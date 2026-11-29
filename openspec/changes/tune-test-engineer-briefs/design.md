# Design

## Context

review-test-suite (`docs/reviews/test-suite/2026-11-28.md`, M5 and TE-F01 to TE-F06)
measured the test engineer's 49 runs. The briefs that named Relevant / Not relevant files
cut the context before the first edit from 127k-133k tokens to 21k-33k. One 37-file group
cost $3.55, and the merged-group runs were 30% of the role's cost. The agent files and the
lifecycle's BUILD briefs are the levers; the maker guard and its hooks stay as they are
(B-84 parked).

Probing the guard (`maker_allows` in `scripts/guard_makers.py`) at PROPOSE showed the agent
files are stricter than the guard: since fix-lead-commands, `ruff format` and
`ruff check --fix` are allowed on paths inside the maker's own lane, but both agent files
still say "never with a fixing option".

## Interview

- **The command table (2026-11-28):** "Yes, test it". A unit test checks every denied
  command and every replacement in the table against the real guard.
- **Which makers:** "Both makers". The software engineer's brief and agent file get the same
  rules as the test engineer's: the brief names the files, design sections and signatures;
  the agent reads only those, widening with a reason; it has its own table.

## Decisions

### D1 Files

| File | Who | What |
|---|---|---|
| `tests/unit/test_maker_commands.py` (new) | test engineer | the table checker, its sample tests, the real-file test (D3) |
| `.claude/agents/test-engineer.md` | Lead | D2 |
| `.claude/agents/software-engineer.md` | Lead | D2 |
| `.claude/skills/change-lifecycle/SKILL.md` | Lead | D4 |
| `docs/team/profile.md` | Lead | the new test joins "watched at G2", after `tests/unit/test_guard_python.py`; a `testing conventions` path (added during apply, D2) |
| `openspec/config.yaml` | Lead | the `rules.tasks` grouping rule points to PROPOSE step 3 (added during apply, D4) |
| `docs/team/lessons.md` | Lead | L-44 (D5) |
| `STRUCTURE.md` | Lead | only if `tests/unit/test_structure_map.py` asks for the new file |

No source, script or guard file changes.

### D2 The maker agent files

Both files keep their role, lane, red-first rule (test engineer) and dispute rule (software
engineer). The changes:

**"What you read"** becomes, for the test engineer:

- The brief's lists first: the test files to write or change (`Tests:`), the helper and step
  modules to reuse (`Reuse:`), the design sections (`Design:`) and the signatures
  (`Signatures:`). Read those, the change's proposal, tasks and delta specs, and the testing
  conventions (profile: Paths, testing conventions). The project instructions are already
  in your context at start; do not read them again.
- From the design, read only the sections the brief names, and of those only the interfaces
  (names, signatures, messages, docstrings), not the planned implementation.
- Read further only for a reason you can state (a name the brief does not give, a helper it
  points to), and list each widening in your report's `Widened` line. Read each file once;
  use `grep -n` to find a region, then read only that region.
- Of the source, only the public names and signatures a unit test must call.

For the software engineer: the same, with `Code:` naming the source and script files to
change, and the red tests in place of `Reuse:`; it keeps reading the conventions the profile
lists for the code it writes (the architecture and module rules).

Corrected during apply (the prompt audit's F-01, F-04): the brief's one `Files:` label became
two, `Tests:` and `Code:`, since one task group's line cannot hold both lists; the testing
conventions are named through a new profile path, `testing conventions`, not by their file.

**"How you run"** (new paragraph, before the hook paragraph):

- Test engineer: run only your own test files, as
  `uv run pytest <your files> -q --tb=line -rf`. Never the whole suite, never `-rA`, and no
  `--cov` (the Lead's `red` task runs them).
- Software engineer: run the red tests the same way until they pass, then the gate command
  (profile: Scripts) once, and again after tidying. It prints one line per
  gate; read a gate's log only when it fails.

**Edits:** write a new file in one Write call; change an existing file in few edits, each
covering a whole function or block, not many edits of one to three lines.

**Lint before handing back:** run `uv run ruff format --no-cache <your files>` and
`uv run ruff check --fix --no-cache <your files>`; the hook allows both on files inside your
lane only. Then run `uv run ruff check --no-cache <your files>` and fix what remains by
editing. This replaces "never with a fixing option". The software engineer skips the last
`ruff check`, since the gate command it runs next includes it. The hook paragraph's
allow-list names both fixing forms, limited to files in the lane (the prompt audit's F-05).

**The hook paragraph** keeps its list of what is allowed, and points to the new table.

**`## Commands the hook denies`** (new section, after the hook paragraph). One sentence:
"Each command on the left is denied; the one on the right does the same and is allowed." Then
the table. For the test engineer:

| Denied | Use instead |
|---|---|
| `git ls-files tests` | `find tests -name 'test_*.py'` |
| `uv run pytest --collect-only -q tests/unit/test_example.py` | `grep -n 'def test_' tests/unit/test_example.py` |
| `sed -n 10,40p tests/unit/test_example.py` | the Read tool, with `offset` and `limit` |
| `grep -rn "def test_" tests` | `grep -rn 'def test_' tests` |
| `uv run pytest tests/unit/test_example.py 2>&1 \| tail -5` | `uv run pytest tests/unit/test_example.py -q --tb=line -rf` |
| `grep -rn 'fixture' tests \| head` | `grep -rn -m 5 'fixture' tests` |
| `cd tests && ls support` | `ls tests/support` |
| `uv run ruff format --no-cache scripts/example.py` | `uv run ruff format --no-cache tests/unit/test_example.py` |

For the software engineer:

| Denied | Use instead |
|---|---|
| `git ls-files src` | `find src -name '*.py'` |
| `uv run pytest --collect-only -q tests/unit/test_example.py` | `grep -n 'def test_' tests/unit/test_example.py` |
| `sed -n 10,40p scripts/example.py` | the Read tool, with `offset` and `limit` |
| `grep -rn "def " src` | `grep -rn 'def ' src` |
| `uv run pytest tests/unit/test_example.py 2>&1 \| tail -5` | `uv run pytest tests/unit/test_example.py -q --tb=line -rf` |
| `grep -rn 'import' src \| head` | `grep -rn -m 5 'import' src` |
| `cd src && ls` | `ls src` |
| `uv run ruff format --no-cache tests/unit/test_example.py` | `uv run ruff format --no-cache scripts/example.py` |

Every row was checked against `maker_allows` at PROPOSE. During BUILD, the rows' `src/tq`
paths became `src` and `scripts/example.py`, and the gate command is named through the
profile: the agent files are core files, and `tests/unit/test_team_profile.py` refuses a
project term (`tq`, a project script's name) in them (ADR-17). `\|` is the Markdown escape of a
pipe inside a table cell; the command it shows has a plain `|`.

**Report:** a new line after "Tests" (test engineer) or "Gates" (software engineer):
`- **Widened**: each file or section read beyond the brief, with its reason, or "none".`

### D3 The table test, `tests/unit/test_maker_commands.py`

Like `tests/unit/test_team_docs.py`, the file holds its checker, tests of the checker on
small samples, and tests of the repository's files. It imports `maker_allows` from
`guard_makers` (the `scripts` folder is on pytest's path) and `AGENTS`, `ROOT` from
`support.team_files`.

```python
HEADING = "## Commands the hook denies"
HEADER = "| Denied | Use instead |"
REQUIRED_FORMS = ("git ls-files", "--collect-only", "sed -n", '"', "|", "2>&1", "cd ")


def command_table_problems(text: str, mode: str) -> list[str]:
    """Problems with an agent file's table of denied commands, against the maker guard
    in ``mode`` (``test-bash`` or ``code-bash``) run on ``ROOT``."""
```

The table is the first line that starts with `|` after the heading and before the next line
that starts with `#`; its first line is `HEADER`, its second the separator (`|---|---|`), and
it ends at the first line that does not start with `|`. In each cell, `\|` stands for `|`. A
cell holds one command when it is exactly one backticked span; a "Use instead" cell may
instead start with `the Read tool` (a tool the hook does not cover), and is then not checked.

Problems, in this order and with this exact wording (`<n>` counts the table's body rows
from 1; a row's problems come in row order, its "Denied" cell before its "Use instead" cell):

- `no table under "## Commands the hook denies"`: no such heading, no `|` line after it
  before the next heading, a first `|` line that is not `HEADER`, or a second line that is
  not `|---|---|`; nothing else is checked.
- `row <n>: expected 2 cells, got <k>`: a body row that does not split into exactly two
  cells (an unescaped `|` inside a command); that row's cells are not checked.
- `row <n>: not one backticked command: <cell>`: a "Denied" cell, or a "Use instead" cell not
  starting with `the Read tool`, that is not exactly one backticked span (`<cell>` stripped).
- `listed as denied, but the guard allows it: <command>`
- `listed as a replacement, but the guard denies it: <command>`
- `no denied example of: <form>`: for each of `REQUIRED_FORMS`, in that order, that no
  "Denied" command contains.

The row problems (cell count and backticks) come first, in row order; then the guard
problems, denied commands first; then the missing forms. Corrected during apply (the code
review's F-02 to F-06): the order across kinds, the cell count, the separator, the table's
end at the next heading, and the required forms `|`, `2>&1` and `cd ` were added, since the
first version crashed or skipped those cases silently.

Tests:

- a good sample table has no problems;
- one sample per problem, each giving exactly that problem (parametrized), including a
  heading with no table, a missing separator, a table only under a later heading, and a row
  of three cells;
- one sample with several problems of different kinds, giving the full list in order;
- the `\|` escape: the parsed rows of a sample whose denied cell is `` `a \| b` `` hold
  `` `a | b` ``;
- **the real files:** for each of `test-engineer.md` and `software-engineer.md` in `AGENTS`,
  the mode is the word after `claude_guard.py\" ` in its frontmatter (`test-bash`,
  `code-bash`), and `command_table_problems` returns `[]`.

Red: the two real-file cases fail with `no table under "## Commands the hook denies"`, since
neither agent file has the section yet. The sample tests check the checker, so they pass
from the start; the Lead runs them with `--passing`, and proves them by one mutation of the
checker (`mutation-spot-check`: drop the `not` of the denied check, and the "allows it"
sample must fail).

### D4 The lifecycle (`.claude/skills/change-lifecycle/SKILL.md`)

**PROPOSE step 3**, the grouping sentences become:

> Group tasks by who makes them green (software engineer or Lead); merge small groups with
> the same implementer whose tests need none of each other's code. Each task group lists,
> as lines the BUILD briefs copy: `Tests:` its test files; `Reuse:` the helper and step
> modules and fixtures its tests reuse; `Design:` its design sections; `Signatures:` each
> public name its tests call, with its signature; `Run:` the test command for those files,
> with `-q --tb=line -rf`; and, for the software engineer, `Code:` the source and script files it changes. A
> test-engineer run holds about 8 test files at most, whether one group or merged ones:
> split a larger group, and split a mechanical migration (the same edit across many files)
> into one run per test layer (L-44). One test-engineer run may serve several groups.

The old "split only when one group's tests need another's code first or one maker run would
grow past about five test files" goes: the first half is the merge condition, and the figure
becomes 8, the review's (TE-F02). The same old rule in `openspec/config.yaml` (`rules.tasks`,
which the propose workflow reads) becomes a pointer to this step.

**BUILD step 2**, after "the paths of the proposal, delta specs, tasks and design":

> , and the task group's `Tests:`, `Reuse:`, `Design:`, `Signatures:` and `Run:` lines
> (PROPOSE step 3; L-44).

**BUILD step 3**, after "the paths of the proposal, delta specs, design and tasks":

> , and the task group's `Code:`, `Design:` and `Signatures:` lines.

**BUILD step 5**, a new last bullet:

> - A rerun or follow-up goes to a fresh maker run with the brief and what went wrong.
>   Resume a finished run only when it took fewer than about 20 tool calls: a resumed
>   run re-reads its whole context on every call (L-44).

**BUILD, after the last group**, a new sentence: "Read each maker report's `Widened` line:
name what a brief should have named in the next brief (L-44)."

Corrected during apply: the quotes above are the built text. The prompt audit's F-01 to F-03
gave the two labels, the brief lines in PROPOSE step 3 and the `openspec/config.yaml` pointer;
the lines cite L-44 rather than the backlog items.

### D5 L-44 (practice, trial until R-05)

`## L-44 Brief the makers with their files, sections and signatures, and cap a test-engineer
run at about 8 test files`, kind practice, status `trial until R-05`, since 2026-11-28,
tune-test-engineer-briefs. Evidence: the review's figures (context before first edit 127k-133k
against 21k-33k; the 37-file run at $3.55; merged runs 30%; 26 denied calls in 6 runs). At R-05,
compare the makers' context before the first edit, calls, denied calls and cost per run with
these, and feed B-84's trigger (denied calls per test-engineer run). Applied in: core, the two
maker agent files and the lifecycle (PROPOSE step 3, BUILD steps 2, 3 and 5); adapter, the
table test and the profile's watched paths; on a new project: briefs name files, sections and
signatures, and each maker's denied-command table is tested against its guard.

### D6 Test strategy, lint and coverage

- **Unit:** `tests/unit/test_maker_commands.py`, as D3 says. It runs the real guard function
  in-process: no subprocess, no files written.
- **No behavior or end-to-end test:** `tq`'s behavior is unchanged.
- **Gates:** ruff with `--no-cache`, mypy strict (its scope is `src/` and `scripts/`, so the
  test file is checked by ruff only), 100% branch coverage of `src/` and `scripts/` (this
  change adds no counted code), the traceability check and `openspec validate`.
- **Package tree:** unchanged; no new abstraction.

### D7 Reviews

- **Code review:** yes, on the test file and the instruction diff.
- **Prompt audit:** yes: two agent files, the lifecycle skill, the profile and the lessons
  record.
- **QA:** a confirmation run with no product change (`/qa`).
- **Architecture:** `/architect review` only if the candidates print a TRIGGER.
- **UX review:** none (no user-visible text path).
- **Calibration:** none (the spec reviewer's files are not edited).

## Estimate

- **Counts:**
  - 2 task groups (the table test with the agent files; the lifecycle and records);
  - maker runs: 1 test engineer (group 1), no software engineer (the agent files are the
    Lead's lane);
  - about 12 files: 1 new test, 3 instruction files, 4 records, 4 change files.
- **Reviewers:** the code reviewer, the prompt auditor and QA.
- **Size:** medium: instruction edits with one new test file, 2 groups, no decision.
- **Comparables:**
  - improve-review-tooling: 3 groups, 26 files, $15.32, 18 min;
  - choose-workflow-engine: 2 groups, 8 files, $7.99, 14 min;
  - use-sqlite-error-codes: 1 group, 17 files, $7.12, 14 min.

  Between the last two and the first, widened for the prompt audit over two agent files and
  the user's extension to the software engineer (+$1-2, +5 min).
- **Estimate: medium, $10-18, 20-45 min from G1 to G2.**

## Risks

- **This change: a brief too narrow sends the maker back for more.** Likelihood medium,
  impact low. Mitigation: the makers may widen with a reason and say so (`Widened`), the
  Lead fixes the next brief, and R-05 compares calls per run (L-44).
- **This change: the agent edits take effect only from the next session (L-37).** Likelihood
  high, impact low: this change's test-engineer run uses the agent as loaded, briefed the
  new way by the Lead; G2 says so, and the first change after it is the real trial.
- **This change: the table test ties the agent files to the guard.** A later guard change
  that allows a listed command fails the gate until the table changes. Likelihood low,
  impact low: that failure is the point, and the message names the command.

No risk outlives the change, so the register is unchanged.
