# Design

## Context

Tooling only: the Lead's commands, the two guards and the records checks. No `src/tq/`
code, spec or user doc changes. Three task groups: the software engineer's scripts (D1,
D2), the Lead's guard and gate scripts (D3 to D7), and the records checks that live in the
tests themselves (D8 to D10), with their docs (D11).

## Interview

At PROPOSE (2026-11-27) the user chose:

- **Defect link (B-36):** checked at every gate, in two forms: an open defect names
  `deferred: B-nn` or `fixing: <change in progress>`; a fixed defect whose change is
  archived names `deferred: B-nn`. The Lead fills it in at triage, since the QA engineer
  writes nothing outside `qa/`.
- **Backlog listing (B-14):** dropped; `PLAN.md` groups the items and the plan test keeps
  it true.
- **Real-data guard:** quoted text and here-documents are data unless that text is run
  (a shell's `-c`, `eval`, `python -c`, a here-document fed to a shell or Python); double-
  quoted text is data unless it holds a command substitution.

Assumptions (no question asked): ruff's writing forms must name at least one path, each in
the lane; `xargs`, `timeout` and `find -exec` count as running their command (the "and the
like" of the user's answer); the fingerprint and harvest messages below.

## Decisions

### D1 Review diff path filter (software engineer)

Usage, in the module docstring and argparse:

```
uv run python scripts/review_diff.py full  <base> <out> <snapshot> [-- <path>...]
uv run python scripts/review_diff.py since <snapshot> <out> [-- <path>...]
```

- New positional `paths` (`nargs="*"`, metavar `path`, help `limit the diff to these
  paths`) on both subcommands. With no paths the pathspec stays `-- . :!openspec/changes`;
  with paths it is `-- <path>... :!openspec/changes`, for both the diff and `--numstat`.
- `full` still snapshots the whole working tree: the snapshot does not depend on the
  paths, so a later `since` may use other paths or none.
- A path that matches nothing gives an empty diff, `wrote <out>: 0 files, +0 -0`, exit 0.
- `write_diff(project: Path, old: str, new: str, out: Path, paths: Sequence[str] = ()) ->
  tuple[int, int, int]`; a new `pathspec(paths: Sequence[str]) -> tuple[str, ...]` returns
  the pathspec above. `EXCLUDE` goes.

### D2 Harvest finishes or says what it left (software engineer)

In `scripts/agent_costs.py` `harvest`, each write is guarded separately; on `OSError` it
prints to standard output (as harvest's other messages) and returns 3:

- ledger write fails: `cannot write the ledger: <error>; nothing was written`
- work-records write fails: `cannot write the work records: <error>; the ledger was
  written, so run harvest again to finish`

`<error>` is `str(error)` (it names the file). The summary line is printed only after both
writes succeed.

### D3 Real-data guard: quoted text and here-documents are data (Lead)

`runs_tq_without_sandbox(command: str) -> bool` keeps its signature and its
`XDG_DATA_HOME` rule. The reading becomes three steps:

1. **Here-documents.** For each `<<WORD`, `<<-WORD`, `<<'WORD'` or `<<"WORD"` on a line, the
   lines after it up to the line `WORD` (leading tabs stripped for `<<-`) are its body. The
   body is removed from the command text. If the command the here-document is given to is
   a shell (`sh`, `bash`, `dash`, `zsh`, `ksh`, after wrappers and `uv run`), the body is
   read as commands (this function, recursively); if it is Python (`python...` words,
   `uv run python`), the body is read as Python code (step 3's code rule); otherwise it
   is data.
2. **Command substitutions.** Outside single quotes, the text of every `$( ... )` (with
   nested parentheses balanced) and every backtick span is also read as a command line,
   double quotes notwithstanding.
3. **Simple commands**, as today, plus: a shell with `-c` reads its next word as commands;
   `eval` reads its other words joined by spaces as commands; `python -c` reads its next
   word as Python code, which runs tq when it holds `tq` as a word not inside a path
   (`(?<![\w/.-])tq(?![\w/-])`, so `"tq"` and `tq.cli` count, `src/tq/x` does not);
   `xargs` (after its options) and `timeout` (after its options and one duration) are
   wrappers; `find ... -exec` and `-execdir` and `-ok` read the words after them as a
   command.

A command that still cannot be split (an unbalanced quote) falls back to today's line
patterns, applied after step 1 removed here-document bodies.

Examples the tests pin (true means the guard asks):

| Command | Runs tq |
|---|---|
| `cat > notes.md <<'EOF'` / `tq add milk` / `it's here` / `EOF` | false |
| `cat > notes.md <<EOF` / `tq list` / `EOF` / `tq list` | true (the line after the body) |
| `bash <<'EOF'` / `tq list` / `EOF` | true |
| `uv run python - <<'EOF'` / `import subprocess; subprocess.run(["tq", "list"])` / `EOF` | true |
| `git commit -m "$(cat <<'EOF'` / `Run tq list to see it` / `EOF` / `)"` | false |
| `echo 'tq list'` | false |
| `echo "tq list"` | false |
| `grep -n 'tq add' README.md` | false |
| `bash -c 'tq list'` | true |
| `sh -c "cd /x && tq list"` | true |
| `eval 'tq list'` | true |
| `python3 -c 'import subprocess; subprocess.run(["tq"])'` | true |
| `python3 -c 'print("src/tq/x.py")'` | false |
| `echo "$(tq list)"` | true |
| `echo '$(tq list)'` | false |
| ``echo "today: `tq list`"`` (real backticks, no backslashes) | true |
| ``echo "today: \`tq list\`"`` (escaped backticks are literal text in bash) | false |
| `ls \| xargs -n1 tq rm` | true |
| `timeout 5 tq list` | true |
| `find . -name x -exec tq list \;` | true |
| `XDG_DATA_HOME=/tmp/x bash -c 'tq list'` | false |

Every example that is true today stays true (the existing guard tests are kept).

Edge rows (added in BUILD, for the branches the table leaves open):

| Command | Runs tq |
|---|---|
| `cat <<EOF "unclosed` / `tq list` / `EOF` (a marker line that cannot be split counts as a shell) | true |
| `cat > f <<-EOF` / tab `tq list` / tab `EOF` / `echo done` | false |
| `echo "a <<EOF"` / `tq list` (a `<<` inside quotes opens nothing) | true |
| `echo "$( (tq list) )"` | true |
| `echo "$(tq list"` (never closed) | true |
| ``echo "`tq list"`` (never closed) | true |
| `FOO=1` | false |
| `bash -x script.sh` | false |
| `bash -x -c 'tq list'` | true |
| `bash -lc 'tq list'` | true |
| `bash -c` | false |
| `timeout 5` | false |
| `xargs -n 1 tq rm` | true |
| `timeout -s KILL 5 tq list` | true |

Corrected during apply (code review F-01 to F-04):

- An **unquoted** here-document marker (`<<EOF`, `<<-EOF`) still expands `$(...)` and
  backticks in its body, so every command substitution in such a body is read as a
  command, whatever the here-document is given to. A quoted marker (`<<'EOF'`, `<<"EOF"`)
  keeps its body data. `split_here_documents` returns each body as
  `(line, body, quoted)`: `-> tuple[str, list[tuple[str, str, bool]]]`.
- A `#` is not read as the start of a comment (`shlex`'s comment reading is turned off),
  so a `tq` after a `#` word or on the next line is still seen.
- Wrappers' options that take a separate value, short and long: `xargs` (`-a -d -E -I -L
  -n -P -s`, `--arg-file --delimiter --eof --replace --max-lines --max-args --max-procs
  --max-chars`), `timeout` (`-k -s`, `--kill-after --signal`), `nice` (`-n`,
  `--adjustment`), `sudo` (`-u -g -p -C -D -r -t -U`, `--user --group --prompt
  --close-from --chdir --role --type --other-user`), `env` (`-u -C`, `--unset --chdir`),
  `exec` (`-a`). `env -S` (a command given as one string) is not read: it is one of RK-06's
  unlisted runners. A value given after `=` is one word and needs nothing.

Corrected again after the G2 report (code review F-10 and F-11, the user's "fix"):

- Inside an unquoted here-document body, quote characters are plain text: its command
  substitutions are found with `substitutions(body, quotes=False)` (signature
  `substitutions(text: str, quotes: bool = True) -> list[str]`), which keeps only the
  backslash-escape rule. An apostrophe in the body no longer hides what follows it.
- The `XDG_DATA_HOME` check ignores comment words: from a word that starts with `#` up to
  the next operator token. Only a real assignment makes a command sandboxed.

| Command | Runs tq |
|---|---|
| `cat > notes.md <<EOF` / `It's done: $(tq list)` / `EOF` | true |
| `cat > f <<EOF` / `echo '$(tq list)'` / `EOF` | true |
| `cat > f <<EOF` / `It's done: \$(tq list)` / `EOF` (escaped: plain text) | false |
| `tq list  # not XDG_DATA_HOME=/tmp/x` | true |
| `XDG_DATA_HOME=/tmp/x tq list  # sandboxed` | false |

| Command | Runs tq |
|---|---|
| `cat > f <<EOF` / `today: $(tq list)` / `EOF` | true |
| ``cat > f <<EOF`` / ``today: `tq list` `` / `EOF` | true |
| `cat > f <<'EOF'` / `today: $(tq list)` / `EOF` | false |
| `cat > f <<"EOF"` / `today: $(tq list)` / `EOF` | false |
| `# note` / `tq list` | true |
| `echo a#b; tq list` | true |
| `timeout --signal KILL 5 tq list` | true |
| `xargs --max-args 1 tq rm` | true |
| `nice -n 10 tq list` | true |
| `sudo -u me tq list` | true |
| `env -u HOME tq list` | true |
| `exec -a name tq list` | true |
| `find . -execdir tq list \;` | true |
| `find . -ok tq rm {} \;` | true |
| `find . -okdir tq rm {} \;` | true |

Module split (BUILD): `guard_shell.py` would pass the 200-line module limit, so the text
reading moves to a new guard script, `scripts/guard_embedded.py`, with
`quote_states(text: str, quote: str = "") -> list[str]` (one entry per character, then the
quote still open), `split_here_documents(command: str) -> tuple[str, list[tuple[str, str, bool]]]`
(the command without bodies; each body with the line that opened it and whether its marker
was quoted) and
`substitutions(text: str) -> list[str]`; in the fixes pass (corrected during apply) also
`command_words(segment: list[str]) -> list[str]` and the `WRAPPERS` table. `guard_shell`
decides what runs each body. The new
script joins `PROTECTED_SCRIPTS` and the profile's guard and gate scripts.

### D4 Maker guard: ruff's writing forms on the maker's own paths (Lead)

In `scripts/guard_makers.py`, two forms are added for `test-bash` and `code-bash`:

- `uv run ruff check --fix [option...] <path>...`, options from `--no-cache`,
  `--show-fixes`, `--statistics` and the prefix `--select=`; `--unsafe-fixes` and every
  other option stay denied;
- `uv run ruff format [--no-cache] <path>...` without `--check` or `--diff`.

Each needs at least one path, and every path must pass the move guard's lane rule (inside
a root and not the root itself, holding no protected script, no glob character, not
shadowing a standard-library module). The forms with `--check` or `--diff` are unchanged.
`guard_moves._in_lane` becomes public as `path_in_lane(path: str, project: Path, roots:
tuple[str, ...], protected: tuple[str, ...]) -> bool` (two uses: moves and ruff), and the
glob check moves into it. The `_BASH` reason text gains, after `uv run mypy;`:
` uv run ruff check --fix or uv run ruff format on paths inside the lane;`.

### D5 Move guard: any extension counts (Lead)

`shadows_standard_library`'s docstring gains: "The name's stem counts, whatever follows its
first dot: `scripts/json.py`, `scripts/json.pyc`, `scripts/json.cpython-311-x86_64-linux-gnu.so`
and a folder `scripts/json/` are all refused, since Python imports each of them as
`json`." Tests pin `.pyc`, `.so` and a stem with no extension; the mutation
`first.split(".", 1)[0]` to `first.removesuffix(".py")` must fail them.

### D6 Gate command: UTF-8 and two lines (Lead)

`run_gate` passes `encoding="utf-8"` (with `errors="replace"`) to `subprocess.run`, and
the status and output are assigned on two lines:

```python
status = "ok" if done.returncode == 0 else "FAIL"
output = done.stdout
```

The test: a gate that prints `✓ é` keeps it in its log and result while the locale's
preferred encoding is patched to ASCII.

### D7 Fingerprint command: git's own reason (Lead)

`main` catches `subprocess.CalledProcessError` separately and prints
`cannot <command>: git failed (exit <code>): <git's standard error, decoded as UTF-8 with
errors replaced, stripped>`, exit 2. Other `OSError`s keep `cannot <command>: <error>`.

### D8 Estimates checker exact-list test (test only)

In `tests/unit/test_team_docs.py`: a sample whose Archived cell is `26 Nov` gives exactly
`["a-change: Archived must be a date"]`. Red by mutation: dropping either `_is_date` guard
must fail it.

### D9 Plan test (test only)

A new `tests/unit/test_plan.py` with
`plan_problems(plan: str, open_ids: set[str], closed_ids: set[str]) -> list[str]`, checked
on samples and on the real `PLAN.md` and `BACKLOG.md`. An ID is "in the plan" when it is
in the Items cell of a row of a `## Wave n: ...` table whose Status does not start with
`done`, in the Item cell of a `## Parked` row, or the first `B-nn` of a bullet under
`## Not yet placed`. Problems, in this order:

- `<B-nn> is open but not in the plan`
- `<B-nn> is in the plan <n> times`
- `<B-nn> is closed but still in the plan`
- `<n> changes are next or in progress; exactly one must be` (Status `next` or starting
  `in progress (`)

Red: the sample tests fail when the checker's matching line is mutated (the Lead runs it);
the real-file test is a boundary guard.

### D10 Every outstanding defect names its work (test only, B-36)

In `tests/unit/test_qa_files.py`, `check_defects`'s `open_backlog` becomes
`Mapping[str, str]` (each open item's ID to its text), and `open_backlog_items()` returns
it. New problems:

- open with neither field: `<D-nn>: an open defect needs 'deferred: B-nn' or 'fixing: <change in progress>' (B-36)`
- open with both: `<D-nn>: an open defect has 'deferred' or 'fixing', not both`
- `fixing` naming no change in progress: `<D-nn>: 'fixing' must name a change in progress, not '<value>'`
- `fixing` on another status: `<D-nn>: 'fixing' belongs on an open defect, not '<status>'`
- fixed, its `fixed-in` change archived, no `deferred`: `<D-nn>: a fixed defect of an archived change waits for QA and needs 'deferred: B-nn' (B-36)`
- `deferred` naming an open item that does not mention the ID: `<D-nn>: backlog item <B-nn> does not mention <D-nn>`

`fixing` joins the known fields. `--check-defects` is unchanged: an open crash defect with
only `fixing` still blocks archive.

### D11 Docs (Lead)

- Lifecycle VERIFY: the prompt audit's rerun diff is "the review-diff command's diff since
  the snapshot, with the paths of those files"; its first diff is `full` with those paths.
  Triage: "give each new defect `deferred` or `fixing` (B-36)".
- Profile Scripts: `review diff: ... (full BASE OUT SNAPSHOT; since SNAPSHOT OUT; either
  with -- PATH... to limit it)`.
- `qa/README.md` defect format: the `fixing` line and the rule of D10, and that the QA
  engineer logs a defect without either field and the Lead adds one at triage.
- `STRUCTURE.md`: the new test file, if it lists test files.

## Test strategy

- Unit only (`tests/unit/`): these are scripts and records checks; no behavior or
  end-to-end layer is touched, and no scenario exists for tooling.
- Lint and types: ruff with `--no-cache` and strict mypy on the scripts, as every change.
- Coverage: 100% branch of `src/tq` and `scripts/`; the new branches (D1 to D7) need tests.

## Package tree

Corrected during apply: a new guard script, `scripts/guard_embedded.py` (D3's module split),
and new tests `tests/unit/test_plan.py` and `tests/unit/test_guard_embedded.py`. New public
functions in the scripts: `pathspec`, `path_in_lane`, and in `guard_embedded`
`quote_states`, `split_here_documents`, `substitutions` and `command_words` (with the
`WRAPPERS` table); each has two callers or callers in two modes, or is the module's
interface to `guard_shell`.

## Estimate

- Task groups 3; maker runs 4 (test engineer for groups 1 and 3, test engineer for group 2,
  software engineer for group 1; the Lead builds group 2's code itself).
- Files about 22: 7 scripts, 8 test files, 7 docs and records.
- Scenarios: none. New public functions: 3 (`pathspec`, `path_in_lane`, `plan_problems`);
  corrected during apply: 7, with `guard_embedded`'s four.
- Reviewers: code, prompt audit, QA; architecture if the candidates script triggers; no UX
  (no user-visible text path).
- Decision draft: none. Risks rated high: none.
- Size: **large** (more than 20 files).
- Comparable: speed-up-change-turnaround (tooling, $19.52), route-external-reads-through-storage
  ($32.98, 57 min), settle-add-and-due-behavior ($33.92, 67 min). Only two have times, so
  the time range is widened by half.
- Range: **$18-35**, **45-100 min** from G1 to G2. The Lead building the guard code itself
  pushes toward the top.

## Risks

- **This change:** the real-data guard becomes more lenient about quoted text and
  here-documents; a missed way of running text would let a real `tq` run through.
  Likelihood low, impact high. Mitigation: D3's examples, the existing guard tests kept,
  and the change also closes `bash -c`, `eval`, `xargs`, `timeout`, `find -exec` and
  `"$(...)"`, which pass today.
- **RK-06 (new, outlives the change):** the real-data guard reads a fixed list of ways a
  command runs another (wrappers, shells, `eval`, `xargs`, `find -exec`); one not on the
  list (`parallel`, `watch`, `ssh localhost`) passes. Likelihood low, impact high.
  Mitigation: the guard catches accidents; CLAUDE.md's rule and the throwaway data
  directory are the real protection. Owner: the Lead. Review trigger: any new way of
  running a command seen in a session, or a near miss against the real database.
