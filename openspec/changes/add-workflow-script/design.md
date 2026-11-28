# Design

## Context

ADR-23 chooses no engine: one standard-library script runs the lifecycle's scripted steps as
named sequences, and the Lead still starts every agent and confirms red. This change builds
it (B-72). The user asked to run it in the same session as choose-workflow-engine, since the
two are closely related.

## Interview

- **Who builds it (2026-11-28):** "Engineer, then protect". The software engineer writes the
  script while it is still an ordinary file in its lane. Then the Lead adds it to
  `PROTECTED_SCRIPTS` in the next task group.
- **The lifecycle:** "Require the tasks". BUILD, VERIFY, the QA command and G2 name the
  tasks in place of the separate commands. The commands stay in the profile for a rerun or
  a restore.

## Decisions

### D1 Files and layering

- `scripts/flow.py`: the command line and the seven task builders.
- `scripts/flow_steps.py`: `Step`, `Verdict` and `Result`, running steps in order, the
  general judges and the report. Corrected during apply: `first_commit_scope`,
  `watched_paths` and `newest_session` (D4) live here too, because `flow.py` reached 237
  lines with them. `flow.py` imports them, so they can still be imported from `flow`.
- `scripts/flow_red.py`: the red-run judge, which reads pytest's short summary.

Each file stays at 200 lines or less (`.claude/rules/architecture.md`). `flow.py` imports
the other two, `flow_red.py` imports `flow_steps.py`, and `flow.py` imports
`team_lib.transcripts.project_dir`. They import nothing from `src/tq`. They are scripts, not
product, so the layer tests do not cover them.

The three modules have two uses each and so need no further abstraction: every task builds
`Step` values, and every step goes through the same runner and report.

Under ADR-17 they are adapter: they name this project's scripts. The core lifecycle names
the tasks only through the profile's Scripts line "workflow tasks". The `report` task runs
`scripts/agent_costs.py`, a core tool, but only through its command line, so the sequence
stays adapter.

### D2 `scripts/flow_steps.py`

```python
Judge = Callable[[int, str], "Verdict"]


@dataclass(frozen=True)
class Verdict:
    """How a step's result reads: ``ok``, a one-line summary, and lines shown under it."""

    ok: bool
    summary: str
    details: tuple[str, ...] = ()


@dataclass(frozen=True)
class Step:
    """One step: the name the report shows, the command it runs, and how its result is judged."""

    name: str
    argv: tuple[str, ...]
    judge: Judge
    env: tuple[tuple[str, str], ...] = ()  # variables added to the caller's environment
    stop: bool = True  # False: a step that is not ok shows FAIL, and the next steps still run


@dataclass(frozen=True)
class Result:
    """What one step did: ``status`` is ``ok``, ``FAIL`` or ``skip``."""

    step: Step
    status: str
    seconds: float
    verdict: Verdict


Runner = Callable[..., subprocess.CompletedProcess[str]]  # subprocess.run's signature


def run_steps(
    steps: Sequence[Step], cwd: Path, logs: Path, runner: Runner = subprocess.run
) -> list[Result]:
    """Run the steps in order; after a step that is not ok and stops, the rest are ``skip``."""


def exit_zero(code: int, output: str) -> Verdict:
    """ok when the exit status is 0; the summary is the last non-empty line; on failure the last 30 lines."""


def show_all(code: int, output: str) -> Verdict:
    """As ``exit_zero``, and every output line is shown under the step."""


def save_to(path: Path) -> Judge:
    """A judge that writes the output to ``path``: ok when the exit status is 0."""


def same_as(path: Path) -> Judge:
    """A judge that compares the output with ``path``'s text: ok when they are equal."""


def triggers(code: int, output: str) -> Verdict:
    """ok when the exit status is 0; the ``TRIGGER:`` lines are counted and shown."""


def report(results: Sequence[Result], logs: Path) -> str:
    """One line per step, its detail lines indented, then the total line."""
```

How `run_steps` runs a step: `runner(step.argv, cwd=cwd, env={**os.environ, **dict(step.env)},
stdout=PIPE, stderr=STDOUT, text=True, encoding="utf-8", errors="replace", check=False)`.
The output goes to `logs/<n>-<slug>.log`, named as `run_gates.py` names its logs. An
`OSError` gives the output `cannot run <argv[0]>: <error>` and the exit status 127. The
verdict is `step.judge(returncode, output)`. A step whose verdict is not ok is `FAIL`, and
every later step is `skip` with `Verdict(False, "")`, unless the step has `stop=False`
(corrected during apply, prompt audit F-02): then the next steps still run. The QA runner's
full pass in `fixes` and `qa-end` has `stop=False`, since a known defect fixed by the change
fails it and the defect check and the diff must still come.

The report format is `run_gates.py`'s:

```
<status padded to 5> <name padded to the longest name + 2><seconds, 6.1f>s  <summary>
      <detail line>                      (six spaces, each detail line)
skip  <name>                             (a skipped step: status and name only)
<passed> of <n> steps passed. Logs: <logs>
```

Summaries and detail lines, exactly:

- `exit_zero`: the summary is the last non-empty line, stripped of spaces and `=`; for an
  empty output, an empty summary. When not ok, the details are the output's last 30 lines.
- `show_all`: the same summary; the details are every output line, kept as they are
  (trailing spaces removed).
- `save_to`: when ok, the summary is `saved <n> lines to <path>`; when not, as `exit_zero`. It
  creates the file's folder first (corrected during apply, code review F-02: the QA command
  names a new folder).
- `same_as`:
  - when equal: `unchanged since the baseline`;
  - when different: `changed since the baseline`, with each line only in the output as
    `+ <line>` and each line only in the baseline as `- <line>`, in sorted order;
  - when the file is missing: not ok, `no baseline: run qa-start first (<path>)`.
- `triggers`: when the exit status is 0, `no TRIGGER`, or `<n> TRIGGER lines` with those
  lines as details. Otherwise as `exit_zero`.

### D3 `scripts/flow_red.py`

```python
RED_ARGV = ("uv", "run", "pytest", "-q", "-rA")
RED_ENV = (("COLUMNS", "250"),)  # pytest cuts summary lines to the terminal width


def red_step(ids: Sequence[str], passing: Sequence[str]) -> Step:
    """The red run: ``RED_ARGV`` with every id (``ids`` then ``passing``), judged by ``red_judge``."""


def red_judge(ids: Sequence[str], passing: Sequence[str]) -> Judge:
    """ok when each test failed, or passed if a ``passing`` id covers it, and every id ran."""


def covers(given: str, test_id: str) -> bool:
    """Whether ``test_id`` is the given id, a test in it (``given::``), or one of its parameters (``given[``)."""
```

Corrected during apply (code review F-05): `covers` also takes a folder id: `tests/unit` or
`tests/unit/` covers every test whose id starts with `tests/unit/`. Corrected during apply
(code review F-04): the folder arguments of `red` and `green` are the fingerprint folders
(where `lane_fingerprint.py` keeps `<lane>.sums` and `<lane>.tar`), named `test_fp` and
`code_fp`, not the lanes' roots. `verify` creates its out-dir before the steps run (code
review F-02).


The judge reads the lines that match
`^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S+)(?: - (.*))?$` in pytest's `-rA` short
summary. Corrected during apply: pytest prints a test outside the current folder with a
relative path (`../../tmp/x/test_a.py::test_b`). A reported id that starts with `..` is
made absolute against the current folder before it is matched and shown.

- **Expected outcome per test:** `PASSED` when a `passing` id covers it, `FAILED` otherwise.
  Every other outcome is unexpected.
- **One detail line per test, in the order pytest printed them:**
  `<outcome padded to 7> <test id>  <message>`. The message is the text after ` - `, or
  empty. An unexpected outcome adds `  (unexpected: expected to fail)` or
  `  (unexpected: expected to pass)`.
- **A given id that covers no test:** the detail line `MISSING <id>  (no test ran)`.
- **The summary, when no test ran:** `no test ran (pytest exit <code>)`, with the output's
  last 30 lines as details.
- **The summary otherwise:** `<k> of <n> tests as expected`.
- **ok:** at least one test ran, none was unexpected, and no id is missing.

### D4 `scripts/flow.py`: the command line and the tasks

```
uv run python scripts/flow.py [--logs DIR] <task> ...
  red <test-fp-dir> <code-fp-dir> [--passing ID]... ID...
  green <code-fp-dir> [--save-test TEST-FP-DIR]
  verify <base> <out-dir>
  fixes <snapshot> <out>
  qa-start <dir> [--all | --since REV | --change NAME]
  qa-end <dir>
  report <change> <base> [--session ID]
```

- **Exit status:** 0 when every step is ok, 1 when a step is not, 2 on a usage error
  (argparse).
- **Logs:** `--logs` defaults to a new `tempfile.mkdtemp(prefix="flow-")`.
- **The docstring** gives this usage and says: "A guard script: only the Lead edits it."
- **`main`:** `def main(argv: Sequence[str] | None = None, runner: Runner = subprocess.run) -> int`.
  It builds the task's steps, runs them in the current directory, prints `report(...)` and
  returns the exit status.

One builder per task, each returning `tuple[Step, ...]`. `PY = ("uv", "run", "python")`.

| Task | Steps, in order (name: command; judge) |
|---|---|
| `red_steps(test_fp, code_fp, ids, passing)` | `fingerprint check test`: `PY scripts/lane_fingerprint.py check test <test-fp-dir>`; `exit_zero` · `red run`: D3 · `fingerprint save code`: `PY scripts/lane_fingerprint.py save code <code-fp-dir>`; `exit_zero` |
| `green_steps(code_fp, save_test)` | `fingerprint check code`: `... check code <code-fp-dir>`; `exit_zero` · `gates`: `PY scripts/run_gates.py`; `exit_zero` · with `--save-test DIR`: `fingerprint save test`: `... save test DIR`; `exit_zero` |
| `verify_steps(base, out_dir)` | `review diff`: `PY scripts/review_diff.py full <base> <out-dir>/review.diff <out-dir>/review.snap`; `exit_zero` · `architecture candidates`: `PY scripts/architecture_candidates.py`; `triggers` |
| `fixes_steps(snapshot, out)` | `gates`: as above · `qa scripted pass`: `PY scripts/qa_run.py --all`; `exit_zero` · `qa defect check`: `PY scripts/qa_run.py --check-defects`; `show_all` · `review diff since`: `PY scripts/review_diff.py since <snapshot> <out>`; `exit_zero` |
| `qa_start_steps(dir, scope)` | `qa baseline`: `git status --short -- . :!qa`; `save_to(<dir>/qa-baseline.txt)` · `qa scripted pass`: `PY scripts/qa_run.py <scope>`; `show_all` |
| `qa_end_steps(dir)` | `qa baseline check`: `git status --short -- . :!qa`; `same_as(<dir>/qa-baseline.txt)` · `qa scripted pass`: `PY scripts/qa_run.py --all`; `exit_zero` · `qa defect check`: as above |
| `report_steps(change, base, session, watched)` | `harvest`: `PY scripts/agent_costs.py harvest`; `exit_zero` · `change cost`: `... report --change <change>`; `show_all` · `Lead session cost`: `... report --run <session>`; `show_all` · `work records`: `... work --change <change>`; `show_all` · `watched paths changed`: `git diff --stat <base> -- <watched...>`; `show_all` · `watched paths new`: `git ls-files --others --exclude-standard -- <watched...>`; `show_all` |

The `qa-start` scope is passed to `qa_run.py` as follows:

- `--all` stays `--all`.
- `--since REV` stays `--since REV`.
- With no option, it is `--since HEAD`.
- `--change NAME` becomes `--since <first>~1`, where `<first>` is the first line of
  `git log --reverse --format=%h -- openspec/changes/NAME 'openspec/changes/archive/*-NAME'`
  (run through `runner` before the steps). With no commit, it is `--since HEAD`.

```python
def first_commit_scope(name: str, runner: Runner) -> tuple[str, ...]:
    """``("--since", "<hash>~1")`` for the change's first commit, or ``("--since", "HEAD")``."""


def watched_paths(profile_text: str) -> tuple[str, ...]:
    """The backticked paths of the profile's ``- watched at G2`` line."""


def newest_session(folder: Path) -> str | None:
    """The stem of the newest ``*.jsonl`` in ``folder`` by modification time, or None."""
```

The watched paths are read from `docs/team/profile.md`. Without `--session`, `report` uses
`newest_session(project_dir(Path.cwd(), Path.home()))`. When that is None, it prints
`flow: no session transcript in <folder>; give --session ID` on standard error and exits 2.

### D5 Protection (Lead, task group 2)

`scripts/flow.py`, `scripts/flow_steps.py` and `scripts/flow_red.py` join `PROTECTED_SCRIPTS`
in `scripts/guard_makers.py`, after the existing entries in that order. They also join the
profile's "guard and gate scripts" line, in the same order (`tests/unit/test_maker_lanes.py`
pins the two equal). The test engineer adds the three to the list of scripts
`tests/unit/test_guard_makers.py` checks are protected. That test is red until the Lead's
edit.

### D6 The lifecycle and the QA command (Lead, task group 3)

- **The profile's Scripts** gain a line:
  `- workflow tasks: \`uv run python scripts/flow.py\` (\`red\`, \`green\`, \`verify\`,
  \`fixes\`, \`qa-start\`, \`qa-end\`, \`report\`; ADR-23)`.
  The guard list gains the three files (D5).
- **`change-lifecycle`, in core terms:** it names "the workflow tasks (profile: Scripts)" and
  the task names, and no paths.
  - BUILD step 1: the first guard save stays the fingerprint command.
  - Step 2: after the test engineer, one `red` task checks its fingerprint, runs the red
    ids, and saves the code lane for the next maker. The Lead compares each failure line
    with the stated reason. A test that passes by design is named with `--passing`, and its
    mutation is still run.
  - Step 3: after the software engineer, one `green` task checks its fingerprint, runs the
    gates and, with `--save-test`, saves the test lane for the next group's test engineer.
  - Step 4: a changed fingerprint still means the fingerprint command's `restore`.
  - CLOSE is unchanged: its harvest is one call, so no task fuses it (corrected during apply,
    code review F-08; ADR-23 listed CLOSE among the steps to change).
- **VERIFY:**
  - the code review's diff and the candidates come from one `verify` task;
  - after fixes that change code, one `fixes` task runs the gates, QA's scripted pass, the
    defect check and the diff since the snapshot.
- **G2 Team cost:** one `report` task gives the harvest, the cost and work tables and the
  watched-path lists.
- **The QA command (`.claude/commands/qa.md`):**
  - steps 1 and 2 become `qa-start <dir>` with the scope option;
  - steps 4 and 5 become `qa-end <dir>`;
  - its `allowed-tools` line is left as it is (a permission change, only on the user's
    request).
- **`STRUCTURE.md`** gains the three files.
- **The lessons record** gains L-42, "Run the scripted steps through the workflow tasks"
  (practice, trial until R-05). Its evidence is the baseline in D7. Its `applied in` lines
  are the lifecycle (core) and the profile and the QA command (adapter).

### D7 The baseline for the measure

Counted from the Lead's transcripts of the R-04 changes: each Bash call whose command names
one of these is a scripted call:

- `run_gates`, `lane_fingerprint`, `review_diff`, `agent_costs`, `qa_run` or
  `architecture_candidates`;
- `pytest`.

| Change | Groups | Bash calls | Scripted calls | Fingerprint, pytest and gate calls per group |
|---|---|---|---|---|
| use-sqlite-error-codes | 1 | 59 | 25 | 26 |
| fix-lead-commands | 3 | 99 | 50 | 17 |
| improve-review-tooling | 3 | 97 | 37 | 11 |
| close-qa-runner-gaps | 5 | 122 | 56 | 9 |

Retro R-05 repeats the count, which feeds L-42 and B-73's trigger. Level 1's floor per task
group is four Lead calls: two agent starts, one `red` and one `green`.

### D8 Test strategy, lint and coverage

- **Unit tests** (`tests/unit/test_flow.py`, `tests/unit/test_flow_red.py`):
  - every judge, with sample outputs;
  - `run_steps` with a fake runner: order, stop and skip, logs, `OSError`, environment;
  - `report`'s exact lines;
  - each task builder's exact steps;
  - `first_commit_scope`, `watched_paths`, `newest_session`;
  - `main`'s exit statuses and its usage error for a missing session.
- **One test runs the real `uv run pytest -q -rA`** on a temporary test file, with one
  failing and one passing test, through `red_step`. It pins pytest's summary format.
- **No behavior or end-to-end test:** `tq`'s behavior is unchanged.
- **Gates:** ruff (with `--no-cache`, a stale cache once hid a failure), mypy strict, and
  100% branch coverage of the scripts. The coverage counts subprocess runs, so the unit
  tests stub the runner, apart from the one real pytest run.

### D9 Reviews

- **Code review:** yes.
- **Prompt audit:** yes. The lifecycle skill, the QA command and the profile are edited.
- **QA:** yes, a confirmation run, with no product change. Its own steps run through
  `qa-start` and `qa-end` as the first real use.
- **Architecture:** `/architect review` if the candidates print a TRIGGER.
- **UX review:** none (no user-visible text path).

### D10 Read-only search for the makers (task group 5, added during BUILD)

**Why.** The user asked for this during BUILD (L-41). This Claude Code version has no Grep
or Glob tool, so a search goes through Bash. The maker guard refused every command except
the gates, read-only git and moves inside the lane. It also refused any command holding a
shell character such as `|`, `(` or `$`. So a maker could not search at all.

**A new guard script, `scripts/guard_search.py`**, protected like the others (D5 order:
after `scripts/flow_red.py`):

```python
SEARCH_COMMANDS = ("grep", "find", "ls", "cat", "head", "tail", "wc")
SEARCH_REASON = (
    "one read-only search (grep, find without -exec, -delete or -fprint, ls, cat, head, "
    "tail without -f, wc), with shell characters only inside single quotes"
)


def is_read_only_search(command: object) -> bool:
    """Whether a raw command is one read-only search that cannot act, write or wait."""
```

`is_read_only_search` is True only when every condition holds:

1. **A string with balanced single quotes.** The command is a string. With every
   single-quoted span (`'[^']*'`) removed, the rest holds no `'`, no `"`, no `\` and no
   character of `guard_shell.SHELL_OPERATORS`. Corrected during apply (code review F-01): a
   `'` inside double quotes, or an escaped `\'`, is no shell quote, so stripping it as one
   let `grep "x'$(touch y)'z" f` and `grep \'$(touch y)\' f` run their substitution; double
   quotes and backslashes are now refused outside single quotes.
2. **Splits cleanly.** `shlex.split` succeeds, and the first word is one of
   `SEARCH_COMMANDS`, as a bare name with no path.
3. **For `find`:** no word is `-exec`, `-execdir`, `-ok`, `-okdir`, `-delete`, `-fprint`,
   `-fprint0`, `-fprintf` or `-fls`.
4. **For `tail`:** no option word (one starting with `-`) contains `f` or `F`. Corrected
   during apply (code review F-03): GNU `tail` takes any prefix of `--follow`, such as
   `--f` or `--fo=name`, and no other long option of `tail` holds an `f`.

Double quotes give no shelter, since `$` and a backtick expand inside them. A pattern with
`|` or `(` must be single-quoted, as in `grep -n 'def \|class' scripts/flow.py`. `rg` is not
listed: it is not installed, and its `--pre` runs a program.

**In `scripts/guard_makers.py`** (Lead):

- `maker_allows` returns True first for a `-bash` mode when `is_read_only_search` holds for
  the command, before the lane checks (corrected during apply: `_command_allowed` passed the
  complexity limit with it). The module docstring names the search.
- The `test-bash` and `code-bash` reasons end `..., as one plain command without shell
  operators; or {SEARCH_REASON}.` in place of `..., as one plain command without shell
  operators.`
- Both test and code makers get the same search, since reading crosses no lane.

**ADR-19** gains a dated amendment under Consequences: "2026-11-28 (add-workflow-script, the
user's request): the maker Bash modes also allow one read-only search command
(`scripts/guard_search.py`), since this Claude Code version has no Grep or Glob tool."

**Tests** (test engineer):

- `tests/unit/test_guard_search.py` gets one row per rule:
  - allowed: `grep -rn 'a|b' src`, `find tests -name '*.py'`, `ls scripts`, `cat x`,
    `head -n 5 x`, `tail -n 5 x`, `wc -l x`;
  - denied:
    - `grep a | head`, `grep "$(x)" f`, `grep a > f`, `grep 'a`;
    - `find . -delete`, `find . -exec rm {} ;`, `find . -fprint f`;
    - `tail -f x`, `tail -nf 5 x`, `tail --follow=name x`;
    - `/usr/bin/grep a f`, `sed -n 1p f`, `rg a`, and a non-string.
- `tests/unit/test_guard_makers.py` checks:
  - `test-bash` and `code-bash` allow a search and deny a piped one;
  - the reasons end with the search text;
  - `scripts/guard_search.py` is protected.
- The I001 import order in `tests/unit/test_flow.py` and `tests/unit/test_flow_red.py` is
  fixed in the same run. Ruff counts `flow` as first-party once the modules exist.

### D11 The QA engineer searches too (task group 6, added at G2)

At G2 the user accepted the change and asked that every agent can search ("there is no extra
security risk, since all the agents are still the same claude code on my box"). The only other
agent whose Bash is hooked is the QA engineer (`qa-bash` in `scripts/claude_guard.py`); the
read-only reviewers have no Bash hook.

- `_check_qa_bash` returns `Decision("allow", "a read-only search")` first when
  `is_read_only_search(command)` holds, before its shell-operator check.
- `QA_BASH_REASON` becomes: `The QA engineer may only run 'uv run python scripts/qa_run.py ...'
  and read-only git commands (diff, log, show, status), without shell operators; or
  {SEARCH_REASON}.`
- `.claude/agents/qa-engineer.md` describes the search and says it never reaches the source or
  the tests (the black-box rule, ADR-12, stays an instruction; its Read tool was never hooked).
- ADR-12 gains a dated amendment; L-41 records the user's words.
- Tests (test engineer), in `tests/unit/test_claude_guard.py`: `qa-bash` allows
  `grep -rn 'x|y' qa` and `ls qa`, denies `grep a | head`, and its reason ends with the
  search text; the existing rows that use `ls` as a denied example move to a command that is
  still denied (`sed -i s/a/b/ x`).
- A search may read where the Read tool already reads, the real data directory included:
  reading cannot change the database, and the real-database guard still stops every `tq` run
  without a throwaway data directory (CLAUDE.md, Safety). The `qa-bash` row that denied
  `cat ~/.local/share/tq/tq.db` becomes a write to it, which stays denied
  (`sed -i s/a/b/ ~/.local/share/tq/tq.db`).

### D12 The real-data guard reads Python code by its tokens (task group 7, added at G2)

**Why.** At G2 the user asked to stop the confirmation prompts that come "where it should go by
default" (L-43). In this session the real-data guard asked three times, each time for a Lead
`python3 - <<'EOF'` edit whose string text mentioned `tq` in prose (`every \`tq\` run`): the
guard counts any `tq` word in Python code (`_TQ_IN_CODE`) as running tq.

**`scripts/guard_embedded.py`** gains:

```python
TQ_IN_CODE = re.compile(r"(?<![\w/.-])tq(?![\w/-])")  # moved from guard_shell


def python_code_runs_tq(code: str) -> bool:
    """Whether Python code may run tq: ``tq`` as a name, or a string that starts with tq."""
```

`python_code_runs_tq` tokenizes the code (`tokenize.generate_tokens`) and is True when:

1. a `NAME` token is `tq` (`import tq`, `from tq.cli import run`, `tq.cli.main()`);
2. a string token (`STRING`, or an f-string's `FSTRING_MIDDLE`) whose text, after its prefix
   and opening quote, starts with tq as a command word: optional spaces, an optional path
   ending in `/`, then `tq` followed by a space, a quote or the end. Examples: `"tq"`,
   `"tq list"`, `'/usr/bin/tq'`, `"tq add milk"`. `"every tq run"` and `"tq.db"` do not count.

Code that cannot be tokenized (`tokenize.TokenError` or `SyntaxError`) falls back to
`TQ_IN_CODE`, so an unreadable program still asks.

**`scripts/guard_shell.py`:**
- imports `TQ_IN_CODE` from `guard_embedded` in place of its own `_TQ_IN_CODE`;
- the Python here-document bodies and `python -c` code are checked with
  `python_code_runs_tq`.

The `tq.cli` and `-m tq` checks on the command words stay as they are.

**Corrected during apply (code review F-01 of groups 6 and 7, major).** Rule 2 was narrower
than the word pattern it replaced. Strings that do run tq passed with no ask:
`os.system("uv run tq list")`, `subprocess.run("cd /x && tq list", shell=True)` and
`runpy.run_module("tq.cli")`. The rules are now:

- **The module.** The tq patterns move out of `guard_shell.py` into a new protected guard
  script, `scripts/guard_python.py`. They are `TQ_COMMAND` (with its wrapper and assignment
  parts), `TQ_MODULE` and `TQ_IN_CODE`. The module also holds `python_code_runs_tq`, so it
  leaves `guard_embedded.py`. `guard_shell.py` imports the patterns and the function from it.
- **What counts as running tq:**
  1. a `NAME` token `tq`;
  2. a string text (a `STRING` token's text without its prefix and quotes, or one f-string's
     text with each field written as `{}`) in which `TQ_IN_TEXT` finds tq as a command word;
  3. a string text in which `TQ_MODULE` finds `tq.cli` or `-m tq`, or `import tq` appears.
- **`TQ_IN_TEXT`** is `TQ_COMMAND` without the backtick as an anchor, so a prose code span
  such as every \`tq\` run still passes. tq counts as a command word at the string's start or
  a line's start, or after `;`, `&`, `|`, `(` or `$(`, optionally after assignments and
  wrappers (`uv run`, `env`, `sudo`, `timeout`...).
- **The rest is unchanged.** Text in which tq comes later in a sentence (`"every tq run"`),
  `"tq.db"` and `"src/tq/x.py"` still do not count. Code that cannot be tokenized falls back
  to `TQ_IN_CODE`. An extra ask is the safe failure.

**Corrected during apply again (code review R-01, the user chose "fix it now").** More
Python strings that run tq were still let through. The five rules below each only add asks:

- **Wrappers.** In `TQ_IN_TEXT` a wrapper may be followed by any words of the same command
  before tq, not only options: `timeout 60 tq`, `uv run --directory /x tq`, `sudo -u me tq`.
  The span is lazy and stops at a line end or at `;`, `&` or `|`.
- **Escapes.** Before matching, a string's `\n` becomes a newline and `\t` a space.
- **Imports.** `_IMPORT_TQ` takes `from tq` as well as `import tq`.
- **Nested f-strings.** These keep a stack, so the outer string's text is still checked.
- **Redirection.** The lookahead after tq also accepts `<` and `>`.

R-02: `tests/unit/test_guard_makers.py` names `scripts/guard_python.py` among the protected
scripts.

The f-string branch needs Python 3.12 or later, which the gates run on (the uv environment
is 3.13). The 3.11 floor is the product's. Under 3.11, f-strings are `STRING` tokens and take
rule 2 directly.

**Tests** (test engineer):
- `tests/unit/test_guard_embedded.py`: one row per rule, plus the fallback.
- `tests/unit/test_claude_guard.py`:
  - asks for `uv run python - <<'EOF'` with `subprocess.run(["tq", "list"])`;
  - does not ask for a heredoc that only prints `"every tq run"`;
  - does not ask for `python3 -c 'x = "see tq here"'`;
  - asks for `python3 -c 'import tq'`.

## Estimate

- **Counts:**
  - 3 task groups and one integration group;
  - maker runs: 1 test engineer (groups 1 and 2), 1 software engineer (group 1);
  - about 18 files: 3 scripts, 3 test files, 1 guard script, 4 instruction files, 4 records
    and 4 change files.
- **Reviewers:** the code reviewer, the prompt auditor and QA.
- **Size:** medium, since a guard script change without a decision draft does not make it
  large, and it has 3 task groups and fewer than 20 files. B-72's "large" was made before
  this design.
- **Comparables:**
  - fix-lead-commands: 3 groups, 26 files, $17.85, 24 min;
  - improve-review-tooling: 3 groups, 26 files, $15.32, 18 min;
  - add-architecture-method-skills: 2 groups, 30 files, $15.49, 21 min.

  Widened for the prompt audit and the real pytest test.
- **Estimate: medium, $15-25, 20-50 min from G1 to G2.**

## Risks

- **RK-07 (new, outlives the change): the red judge reads pytest's summary format.**
  - If a pytest upgrade changes the `-rA` short-summary lines, then the `red` task reports
    MISSING or unexpected for correct red tests. Or worse, it reads a wrong outcome, and
    the Lead relies on it to confirm red (ADR-19).
  - Likelihood low, impact medium.
  - Mitigation, reduce: the real-pytest unit test fails on a format change. The detail
    lines always show pytest's own text, and the log keeps the full output.
  - Owner: the Lead.
  - Review: when `pytest` is upgraded in `uv.lock`.
  - Links: ADR-19, ADR-23, B-72.
- **This change: the script checks the lane that wrote it.** While the software engineer
  writes `flow*.py`, those files are in its lane. Likelihood low, impact low:
  - the Lead protects them in group 2, before any maker runs under them;
  - the Lead reads the whole diff once, after the last group;
  - the code reviewer and the prompt auditor read it too.
- **This change: the Lead keeps using the separate commands.** Likelihood medium, impact
  low. Mitigation: the lifecycle requires the tasks, and R-05's count shows whether they
  are used (L-42).
