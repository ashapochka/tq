# Design

**G1 answers (the user, 2026-11-27, "apply" on the recommendations):**
1. The roster gains the guardrail "every checker except the QA engineer defaults to opus or
   above", checked by `tests/unit/test_team_docs.py`; the lessons record's entry for it is a
   user-correction, applied.
2. B-40 stays a separate change.
3. One change, one prompt audit.

Team tooling only; `tq` does not change. Five parts: three Lead commands (gates,
fingerprint, review diff), maker moves, diff-first reviews, lifecycle and design rules, and
the lessons record. Every new command's usage, output and exit statuses are given here in
full, so the test engineer needs no guess (part 4 of this design is the rule that says so).

## 1. The gate command: `scripts/run_gates.py`

A gate script (ADR-19): listed in `PROTECTED_SCRIPTS`, written by the Lead, tests by the test
engineer.

```
uv run python scripts/run_gates.py [--logs DIR]
```

- Runs `uv sync` first, alone; if it fails, the other gates do not run.
- Then runs the other six gates of the profile at the same time (one thread each, each in
  its own subprocess, `cwd` the project, the caller's environment). No gate writes a file
  another reads; pytest's coverage data is its own.
- `GATES` is a module constant: a tuple of `Gate(name, argv)`, in the profile's order. A unit
  test checks it equals the profile's Gates section, command for command (the same pattern as
  the guard's roots and the profile's paths).
- Full output (stdout and stderr together) goes to `<DIR>/<n>-<slug>.log`: `n` the gate's
  position from 1, the slug its name with every run of other characters than letters, digits,
  `.`, `+` and `-` replaced by `-` (F-04). Without `--logs` the directory is a new `tempfile.mkdtemp(prefix="gates-")`.

Output, one line per gate in the profile's order, then a total line:

```
ok    uv sync                     0.9s
ok    ruff check                  0.3s  All checks passed!
ok    ruff format --check         0.2s  137 files already formatted
ok    mypy                        6.0s  Success: no issues found in 88 source files
ok    pytest --cov               41.2s  1012 passed in 40.10s | TOTAL 3101 0 822 0 100.00%
ok    traceability                0.4s  traceability: 214 scenarios, all matched
ok    openspec validate           1.0s  Totals: 7 passed, 0 failed (7 items)
7 of 7 gates passed. Logs: /tmp/gates-abc123
```

- A gate line is `status.ljust(5) + " " + name.ljust(longest + 2) + f"{seconds:6.1f}s"`,
  then `"  " + summary` when there is one (build-time doubt F-01).
- **Summary per gate**: the last non-empty line of its output, with surrounding `=` and
  spaces stripped. For pytest, also the coverage `TOTAL` line with runs of spaces collapsed to
  one, after ` | `. If pytest printed no `TOTAL` line, nothing is added.
- Every failed gate then prints its last 30 lines under `--- <name> (last 30 lines) ---`,
  after all the gate lines and before the total line.
- Total line: `<k> of <n> gates passed. Logs: <dir>`. When `uv sync` failed, the six others
  show `skip` with no time or summary and count as not passed.
- Exit status: 0 when every gate passed, 1 otherwise, 2 on a usage error (argparse).

Makers may run it with no options (they need no log directory; the default is a fresh
temporary one). `--logs` is the Lead's.

Public functions (module under 200 lines):

```python
@dataclass(frozen=True)
class Gate:
    name: str
    argv: tuple[str, ...]


@dataclass(frozen=True)
class Result:
    gate: Gate
    status: str  # "ok", "FAIL" or "skip"
    seconds: float
    output: str


def run_gate(gate: Gate, cwd: Path, log: Path) -> Result: ...
def run_all(gates: Sequence[Gate], cwd: Path, logs: Path) -> list[Result]:
    """Run gates[0] alone, then the rest in parallel; results in the given order."""


def summary(result: Result) -> str: ...
def report(results: Sequence[Result], logs: Path) -> str: ...
def main(argv: Sequence[str] | None = None) -> int: ...
```

Tests give fake gates (small `python -c` commands) to `run_all` and `report`. `main` is
tested in-process with `GATES` replaced by monkeypatch; the real `GATES` is never run by the
tests, and one test checks that its commands equal the profile's, in order. The values in
the output example above are illustrative.

## 2. The fingerprint command: `scripts/lane_fingerprint.py`

A guard script (ADR-19): protected, written by the Lead. It replaces the shell steps of the
lifecycle's BUILD step 1 and 4, and reads the lanes from `guard_makers` (`TEST_ROOTS`,
`CODE_ROOTS`, `PROTECTED_SCRIPTS`), so a lane is defined once.

```
uv run python scripts/lane_fingerprint.py save    <lane> <dir>
uv run python scripts/lane_fingerprint.py check   <lane> <dir>
uv run python scripts/lane_fingerprint.py restore <lane> <dir>
```

`<lane>` is `test` or `code`: the maker about to run. The project is the current directory
(F-03). The guarded set is everything that
maker must not touch:

- `git ls-files -co --exclude-standard -z -- . ':!<root>'...` for the lane's roots;
- for `code`, plus the protected scripts (inside its roots, but not its to write);
- plus the Python start-up files under `.venv/` (B-38): every `*.pth`, `sitecustomize.py`
  and `usercustomize.py`, found with `Path.rglob`. These are ignored by git, so the listing
  above misses them, and code run by the tests could plant one that changes the Lead's own
  later gate runs.

Files in `<dir>` (the Lead passes a scratchpad folder; one folder per maker run):

- `<lane>.sums`: one `<sha256>  <path>` line per guarded file, sorted by path (the
  `sha256sum` format, so a person can check it by hand);
- `<lane>.tar`: a snapshot of those files.

Output and exit statuses:

```
$ ... save code /s/g1
saved 412 files outside the code lane: 3f9a2c1b07de
$ ... check code /s/g1
unchanged: 3f9a2c1b07de
$ ... check code /s/g1          # after a run that touched the other lane
CHANGED outside the code lane:
  modified  docs/team/profile.md
  added     tests/unit/test_new.py
  removed   README.md
$ ... restore code /s/g1
restored 3 files outside the code lane: 3f9a2c1b07de
```

- The 12-character value is the first 12 hex digits of the sha256 of the `.sums` file.
- `check` exits 0 when unchanged, 1 when changed (lines sorted by path; kinds `modified`,
  `added`, `removed`, padded to 9).
- `restore` prints the number of differences it repaired (0 for an unchanged project, F-03),
  deletes every guarded file that is now present but was not saved, extracts the
  tar over the project, checks again, and exits 0 if the fingerprint matches, 1 if not (then
  it prints the `CHANGED` list).
- `save` refuses an existing `<lane>.sums` in `<dir>` (exit 2, `<dir> already holds a code
  fingerprint`), so a snapshot from before an earlier run is never overwritten by accident.
- `check` or `restore` without a saved fingerprint: exit 2,
  `no code fingerprint in <dir>`.
- A file that is present but unreadable counts as `modified`.

Public functions:

```python
def guarded_paths(lane: str, project: Path) -> list[str]: ...  # sorted, relative
def sums(paths: Sequence[str], project: Path) -> dict[str, str]: ...
def differences(saved: Mapping[str, str], now: Mapping[str, str]) -> list[tuple[str, str]]:
    """(kind, path) pairs sorted by path; kind is modified, added or removed."""


def main(argv: Sequence[str] | None = None) -> int: ...
```

Tests build a throwaway git repository in `tmp_path` with a `tests/`, `src/tq/`, `scripts/`,
a doc and a `.venv/lib/site.pth`, and run the commands as a subprocess (keeping
`**os.environ` for coverage).

## 3. The review-diff command: `scripts/review_diff.py`

Lifecycle tooling in the software engineer's lane (listed at G2 when a maker edits it, B-37).

```
uv run python scripts/review_diff.py full  <base> <out> <snapshot>
uv run python scripts/review_diff.py since <snapshot> <out>
```

Both build a git tree of the working tree without touching the real index: they set
`GIT_INDEX_FILE` to a temporary file, run `git add -A` (which honors `.gitignore`) and
`git write-tree`. A tree id names exactly what was reviewed, new files included.

- `full` writes `git diff <base> <tree> -- . ':!openspec/changes'` to `<out>` and the tree id
  to `<snapshot>`. This replaces the lifecycle's tracked-plus-`--no-index` steps.
- `since` writes `git diff <saved tree> <tree> -- . ':!openspec/changes'` to `<out>`: only
  what changed after the snapshot, which is the fix diff for the code reviewer's second pass.
  It does not update the snapshot.

Output: one line, `wrote <out>: <n> files, +<a> -<d>` (from `git diff --numstat` on the same
trees; a binary file counts as a file with no lines). Exit 0; exit 2 on a usage error, an
unknown base, or a missing or malformed snapshot (`<snapshot> holds no tree id`).

Public functions:

```python
def snapshot_tree(project: Path) -> str: ...
def write_diff(project: Path, old: str, new: str, out: Path) -> tuple[int, int, int]:
    """Write the diff; return (files, added, deleted)."""


def main(argv: Sequence[str] | None = None) -> int: ...
```

## 4. Makers move and delete in their lane (B-43)

`maker-bash` splits into `test-bash` and `code-bash`, so the guard knows whose lane a path
must be in. Both keep everything `maker-bash` allows today, and add:

- `uv run python scripts/run_gates.py` with no options;
- `git mv <src> <dst>` and `git rm [-q] [-r] [-f] [--] <path>...`, when every path named is
  inside the maker's lane by the same rule as its writes (`_inside`: real path, inside a
  root, not the root itself, not a protected script); a relative path resolves against the
  project directory (F-02), and for `-r`, not a lane root;
- `rm <path>...` with no options, for an untracked file in the lane.

Any other option, a path outside the lane, or a shell operator is denied, as now. The move
rules go in a new module `scripts/guard_moves.py` (protected, so `guard_makers.py` stays under
200 lines). The two maker agents' hook lines change to the new mode names; `MAKER_MODES`
becomes `("test-write", "code-write", "test-bash", "code-bash")`; `test_maker_lanes.py`
checks each maker's hook names its own mode.

The fingerprint sees a move as one file `removed` and one `added` inside the lane, so
neither appears in `check` (both are in the maker's own lane, which is not guarded).

## 4b. The real-database guard asks only when `tq` is a command (user request in BUILD)

The user, during BUILD on 2026-11-27: "stop asking me with pre tool use confirmations
everytime". Cause: the real-database hook (`guard_shell.runs_tq_without_sandbox`) reads a
command it cannot split (an unbalanced quote, which every multi-line heredoc with an
apostrophe has once newlines become `;`) as running `tq` if the word appears anywhere,
`re.search(r"\btq\b", command)`. A path such as `src/tq/cli` matches, so nearly every
Lead edit made through a Bash heredoc asked the user.

New fallback for a command that cannot be split: it counts as running `tq` when, on any
line, `tq` is a command word, that is when it matches

```text
(?:^|[;&|(`]|\$\()\s*(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)*(?:\S*/)?tq(?=\s|$|[;&|)`])
```

with `re.MULTILINE`, or when the text contains `tq.cli` or `-m tq` (a word boundary after
`tq`). It does not when `tq` appears only inside a path (`src/tq/x.py`, `src/tq`), a word
(`tqdm`), or prose after the first word of a line (`see tq add`). A command that can be split
is judged as now. `XDG_DATA_HOME=...` set anywhere still means no ask, as now.

Function contract unchanged: `runs_tq_without_sandbox(command: str) -> bool`.

## 5. Diff-first reviews (B-41)

A new core skill, `.claude/skills/diff-first-reading/SKILL.md` (no project facts, no
`allowed-tools`, ADR-17):

1. Read the diff you were given in full, first.
2. Go beyond it only to answer a question a hunk raises, and name the reason: a caller or
   callee whose contract the hunk changes; the scenario, decision or rule the hunk
   implements (read that section, not the whole file); a test the hunk depends on or that
   should cover it; a name whose meaning the diff does not show.
3. Read the smallest part that answers the question (a function, a section). Read a whole
   file only when the question is about the file itself (its size, cohesion or imports).
4. Do not read files the diff neither touches nor cites "for background".
5. A fixes pass is given the fix diff and the findings it fixes: check that each fix resolves
   its finding and adds no new problem; widen by the same rule.
6. End the findings with `Widened to:` and one line per file or section read beyond the diff,
   with its reason, or `Widened to: nothing`. The retro uses it to see whether widening paid.

Who loads it: `code-reviewer`, `spec-reviewer` (for a change's delta; an all-specs review
still reads every spec), `ux-reviewer`, `solution-architect` (in `review` mode only; `audit`
reads widely and `decide` keeps its reading list). The prompt audit is a general-purpose run
without skills: its brief gives the diff of the agent, skill and command files, their paths,
and says to follow the skill's file.

Reading sections change:

- `code-reviewer`: "the diff file in full, then each touched file in full where a finding
  needs context" becomes the skill.
- `solution-architect`, review mode: read the decision index; read in full only the ADRs the
  changed files fall under or the candidates output names; then the diff, widening by the
  skill. Audit and decide are unchanged.
- **Separate remits for rules**: the code reviewer reports a `rule-violation` of a
  convention about code inside a module (names, comments, tests, error wording); the
  architect reports one about structure across modules (layers, module size, where things
  live, decisions). Each sends the other kind to "Seen in passing".

## 6. Lifecycle, design and task rules (B-39, B-37)

`change-lifecycle` (core):

- **Starting a change** (new, short): start each change in a fresh Lead session. G2's
  `report --run` shows the session's first-call context; when it exceeds about 50,000 tokens,
  look at what the session loads before any work (lessons record, L-02).
- **PROPOSE reading**: read in full only the files the change will edit. For anything wider
  (where a name is used, how a module works), use a read-only search agent and keep its
  conclusion, not the files.
- **Design-ready check before BUILD** (new, first step of BUILD): for every task a test
  engineer will write, the design names the public functions with their signatures, the exact
  output, error and help text, and the files. If not, fix the design (Lead's lane) first.
- **Task groups**: group by who makes the code green (software engineer or Lead). Merge
  small groups with the same implementer whose tests need none of each other's code; split
  only when one group's tests need another's code first, or one maker run would grow past
  about five test files.
- **BUILD step 1, 4**: `lane_fingerprint.py save|check|restore` replaces the shell steps;
  the Lead uses one scratchpad folder per maker run. The rule not to restore with
  `git checkout` stays.
- **Gates**: `run_gates.py` wherever the skill says "run every gate"; exact counts come from
  its summary lines, a failure from its log.
- **VERIFY code review**: `review_diff.py full <base> <out> <snapshot>`. The rerun after
  fixes gets `review_diff.py since` and the list of findings fixed.
- **Prompt audit** (new bullet): when the change edits agent, skill or command files, a
  general-purpose run on opus / high, given the diff of those files and the diff-first skill.
- **G2**: a new section "Maker edits to watched paths" with
  `git diff --stat <base> -- <watched paths>` and, for new files,
  `git ls-files --others --exclude-standard -- <watched paths>` (profile: Paths), or "None"
  (prompt audit PA-01). Lanes make every
  change there a maker's edit: the Lead writes no tests and no lifecycle tooling (B-37).
- **LEARN**: a new step keeps the lessons record (part 7).
- **Starting a change** also says to edit files with the file tools, not shell heredocs
  (L-20; corrected during apply, after the user's request in BUILD).
- **Workflow corrections**: when the user corrects how the team works, at a gate or
  anywhere, the Lead records it in the lessons record in the same turn.

`openspec/config.yaml` (adapter): a design rule (give each new public function's signature
and each new output's exact text, labels and order) and a tasks rule (the grouping rule above).

`docs/team/profile.md`: Scripts gains the three commands; Paths' guard and gate scripts gain
`run_gates.py`, `lane_fingerprint.py` and `guard_moves.py`; Paths gains
`watched at G2 (maker edits listed, B-37)`:

- gate and fitness tests: `tests/unit/test_architecture.py`,
  `tests/unit/test_architecture_rules.py`, `tests/unit/test_coverage_gate.py`,
  `tests/unit/test_maker_lanes.py`, `tests/unit/test_guard_makers.py`,
  `tests/unit/test_claude_guard.py`, `tests/unit/test_team_docs.py`,
  `tests/unit/test_team_profile.py`, `tests/unit/test_traceability.py`,
  `tests/unit/test_arch_docs.py`, `tests/unit/test_backlog.py`, `tests/unit/test_qa_files.py`
  and the new script tests of this change;
- lifecycle tooling in the software engineer's lane: `scripts/architecture_candidates.py`,
  `scripts/arch_lib/`, `scripts/spec_review_candidates.py`, `scripts/qa_run.py`,
  `scripts/qa_lib/`, `scripts/agent_costs.py`, `scripts/team_lib/`,
  `scripts/review_diff.py`.

`test_team_profile.py` already checks that every path exists.

## 7. The lessons record (ADR-20)

`docs/team/lessons.md`, a core file in the shape ADR-20 gives: `## L-nn <title>`, then
`kind`, `status`, `since`, `evidence`, `applied in` (each path marked `core` or `adapter`;
an `adapter` line adds `on a new project:` and how to reproduce and measure it). It is core,
so the project-term check applies: it names adapter scripts by their profile role
("profile: Scripts, gate command"), never by file name, as the agents do. The same holds for
the lifecycle skill's new text. ADR-17's text is not edited; ADR-20 adds the file to the
core, and the roster's opening lines and `STRUCTURE.md` list it.

**Exact format** (what `tests/unit/test_team_docs.py` checks):

```text
# Team lessons

<intro paragraphs: purpose, format, what becomes an entry; free text>

## L-01 Start each change in a fresh Lead session
- kind: lesson
- status: applied
- since: 2026-11-27, R-02
- evidence: <one line of free text>
- applied in:
  - core: `.claude/skills/change-lifecycle/SKILL.md` (Starting a change)
  - adapter: `docs/team/profile.md` (Scripts: agent costs); on a new project: <how to reproduce and measure it>
```

- An entry starts at a line matching `^## L-(\d\d) (.+)$`; numbers are unique and increase
  by file order (gaps allowed). Lines before the first entry are free text.
- The entry's lines are exactly five fields in this order, each `- <key>: ...` at column 0:
  `kind`, `status`, `since`, `evidence`, `applied in`; `applied in:` has nothing after the
  colon, and is followed by one or more sub-items `  - core: ...` or `  - adapter: ...`.
  Blank lines between entries are allowed.
- `kind` is one of `lesson`, `practice`, `user-correction`.
- `status` matches `applied`, `trial until R-(\d\d)`, or `retired at R-(\d\d): .+`.
- A trial's retro number must be greater than the highest `## R-nn` heading in
  `docs/team/retro-log.md` (an overdue trial fails).
- `since` matches `\d{4}-\d{2}-\d{2}, .+`.
- Each sub-item's first backticked text is a path relative to the repository root, and
  that path exists. An `adapter` sub-item contains `; on a new project: ` followed by text.
- The file is one of the core files the project-term check reads (`core_files()` in
  `tests/unit/test_team_profile.py`).

The checker is a function in the test module that takes the record's text and the last
retro number and returns a list of problem strings, so each rule gets a breaking sample (as
`maker_problems` does in `test_maker_lanes.py`).

**The reviewers guardrail** (G1 answer 1): in the roster's Tiers table, every row whose
Kind is `checker`, except `qa-engineer`, has Model `opus` or `fable`; the same holds for the
agents' frontmatter `model:`. A sample roster with a sonnet checker breaks it.

**The watched paths key** (B-37): in the profile's Paths, a line
`- watched at G2 (maker edits listed, B-37): ` followed by backticked paths separated by
`, `; `test_team_profile.py`'s existing path check covers it once the key is read like the
other Paths lines.

Seed entries (the ADR-20 draft's list, confirmed against the evidence):

| Title | Kind | Status | Evidence | Applied in |
|---|---|---|---|---|
| Start each change in a fresh Lead session | lesson | applied | R-01 to R-02: the Lead's share 83% to 64%, about 10 USD per change | lifecycle, Starting a change (core) |
| Measure the Lead's first call and turn off what the project does not use | practice | applied | B-44: 106,000 to 42,363 tokens on the first call | lifecycle (core); cost report `--run` (adapter; on a new project: the same keys in the personal local settings, then measure) |
| Checkers on stronger models, makers on cheaper ones | user-correction | applied | the user, 2026-11-26/27, R-01 | roster, Tiers and Guardrails (core) |
| Reviewers stay on the stronger models | user-correction | applied | R-02: decided the ux-reviewer escalation; written nowhere until now | roster, Guardrails (core), scope per the G1 answer |
| No top-tier model for code review or `decide` | user-correction | applied | a top-tier `decide` 4.16 USD and code review 3.62 USD judged not worth it | roster, Tiers (core) |
| The stack evaluator stays at high effort | lesson | applied | its one medium run mis-added its score totals | roster, Tiers (core) |
| A maker's escape is a defect found after G2 | user-correction | applied | the user at R-02 | roster, Retro rules (core) |
| Bound a `decide` with a reading list | lesson | applied | an unbounded `decide` took 66 tool calls | the architect command (adapter) |
| A THEN that only says something is absent passes before the code exists | lesson | applied | inherited (early spec work) | `spec-writing` (core); `CLAUDE.md` (adapter) |
| Tests pin the time zone and the data directory | lesson | applied | inherited | testing rule, `CLAUDE.md` (adapter) |
| No lint or type suppression without a written reason | lesson | applied | inherited | `CLAUDE.md` (adapter) |
| Do not narrow specified behavior to make a task fit; raise it | lesson | applied | inherited | `CLAUDE.md` (adapter) |
| A maker's lane includes moving and deleting its files | lesson | applied | split-cli-service-store: the user deleted a moved file by hand | the guard (adapter) |
| Reviews start from the diff | practice | trial until R-03 | add-work-records: a 1.01 USD first pass that read six whole modules | `diff-first-reading` (core) |
| The fixes pass reviews the fix diff | practice | trial until R-03 | R-02: the fixes pass cost as much as the first (0.92 and 0.92) | lifecycle, VERIFY (core) |
| State signatures and exact outputs before BUILD | practice | trial until R-03 | add-work-records: 9 spec-doubts, 3 of 4 test groups went back | lifecycle, BUILD (core); design rule (adapter) |
| One command per Lead check (gates, fingerprint, review diff) | practice | trial until R-03 | R-02: about 10 minutes of Lead-only work between BUILD and VERIFY | lifecycle (core); the three commands (adapter) |
| Keep summaries in the Lead's context, not raw files | practice | trial until R-03 | about 20,000 tokens of raw reading re-read on about 90 later calls | lifecycle, PROPOSE (core) |
| Record the user's workflow corrections in the core | user-correction | applied | the user, 2026-11-27: "make sure the lessons learnt, best practices, and workflow corrections are properly recorded to be reproduced" | lifecycle (core); ADR-20 |

The trial entries carry the baseline for R-03: split-cli-service-store's Lead 9.42 USD over
116 calls (about 7.4 adjusted for the trim), code reviewer 1.84 USD for two passes,
architect 1.20 USD for two runs, 3 of 4 test groups bounced (add-work-records), G1 to G2 27
minutes.

The lifecycle (core) gains: in LEARN, ADR-20's step 4; in CLOSE, record the user's
workflow corrections from this change; and the general rule that a correction is recorded
in the same turn it is given.

## 8. The cost report's first call

`agent_costs.py report --run <id>` adds one line under its table:
`First call: 42,363 tokens of context.` It is read from the run's transcript (the first
assistant message's input plus cache-read plus cache-write tokens). If the transcript is gone:
`First call: unknown (transcript not found).` The function goes in
`scripts/team_lib/transcripts.py`:

```python
def first_call_tokens(path: Path) -> int | None: ...
```

## Package tree and layers

```
scripts/
  run_gates.py          # new, gate script (protected)
  lane_fingerprint.py   # new, guard script (protected); imports guard_makers' lane roots
  guard_moves.py        # new, guard script (protected); used by guard_makers
  guard_makers.py       # changed: per-lane Bash modes, new protected scripts
  review_diff.py        # new, lifecycle tooling (software engineer)
  agent_costs.py        # changed: first call in report --run
  team_lib/transcripts.py  # changed: first_call_tokens
.claude/skills/diff-first-reading/SKILL.md   # new core skill
docs/team/lessons.md    # new core record (ADR-20)
```

The scripts depend only on the standard library and git. No new abstraction: `Gate` and
`Result` are records with one use each and replace tuples; `guard_moves` is a split forced by
the module size limit, with one caller.

## Test strategy

Unit tests only: nothing in `tq` changes, so there are no behavior or end-to-end tests. The
script tests run the commands as subprocesses in throwaway git repositories under `tmp_path`,
with `**os.environ` kept so coverage follows them (ADR-18). Lint: ruff (check and format,
`--no-cache`); types: mypy strict on the scripts; coverage stays at 100% branch of `src/tq`
and `scripts/` together. The team-docs and profile tests cover the skill, the agents, the
roster, the profile and the lessons record.

## ADR candidates

- ADR-20, the lessons record: drafted by `/architect decide` at PROPOSE and written as
  `docs/architecture/decisions/20-lessons-record.md`, `proposed` until G2.
- The new scripts extend ADR-19 (guard and gate scripts, the fingerprint) without changing
  it; the reading rule is a skill under ADR-17.

## Fixes from VERIFY (corrected during apply)

The code review (F-01 to F-09) and the prompt audit (PA-01 to PA-16) of this change. The
behavior each fix adds, exactly:

- **F-01, glob paths (guard_moves).** `move_allowed` returns False when any path word
  contains `*`, `?`, `[`, `]` or `\`: bash or git would expand it after the check.
- **F-02, wrapped `tq` in an unsplittable command (guard_shell).** Between the anchor and
  `tq`, the fallback also accepts any number of wrapper words, each followed by its option
  words (`-x`, `--y`): the words of `_WRAPPERS` (`env`, `sudo`, `time`, `nice`, `nohup`,
  `command`, `exec`, `builtin`), `uvx`, and `uv run`. The alternation is built from
  `_WRAPPERS`, so the two readings stay equal. Still asks:
  `cat <<'EOF' > n.txt\nit's\nEOF\nuv run tq list`, `echo it's; sudo tq list`,
  `echo it's\nuvx tq list`, `echo it's; env FOO=1 tq list`.
- **F-03, standard-library names in `scripts/` (guard_makers, guard_moves).** The guard and
  gate scripts run with `scripts/` first on `sys.path`, so a file there named like a
  standard-library module would replace it in the Lead's own runs. `_inside` (writes) and
  `_in_lane` (moves, deletes) return False for a path whose first part under `scripts/` is
  `<name>.py` or a folder `<name>` with `<name>` in `sys.stdlib_module_names`
  (`scripts/hashlib.py`, `scripts/json/x.py`). Other roots are unaffected.
- **F-04, a gate that cannot start (run_gates).** `run_gate` catches `OSError`: the result is
  `FAIL`, its output `cannot run <argv[0]>: <error>\n`, written to its log. Output is decoded
  with `errors="replace"`. When it is not the first gate, the other gates still report.
- **F-05, a save that cannot finish (lane_fingerprint).** `save` writes the tar first and the
  `.sums` file last, so `.sums` exists only after a complete snapshot. `main` catches
  `OSError` and `subprocess.CalledProcessError`, prints `cannot <command>: <error>` to
  stderr and exits 2, with no traceback. Test: a guarded file with mode 0 before `save` gives
  exit 2 and no `.sums`.
- **F-06, tracked but ignored files (review_diff).** `snapshot_tree` seeds its temporary
  index with a copy of the real index (its path from `git rev-parse --git-path index`) when
  that file exists, so a force-added file that matches `.gitignore` stays in the tree. Test:
  a force-added ignored file and no edits give an empty diff.
- **F-07, a folder that holds a protected script (guard_moves).** A direct test:
  `move_allowed(["git", "rm", "-r", "scripts/lib"], project, CODE_ROOTS,
  ("scripts/lib/guard.py",))` is False. The mutation `is_relative_to(target)` to
  `== target` survived all 445 guard tests before it.
- **F-09.** `_line` builds the gate line as part 1 states it.
- **F-08.** Lessons-record pointers corrected (L-13 and L-20 name the guards through the
  profile's Paths; L-19 and L-20 point to "Starting a change"); part 6 notes the heredoc
  bullet.
- **PA-01 to PA-16, PB-01 to PB-10.** Lifecycle, agent, skill, command and lessons-record
  wording. The core files and the lessons record hold the final wording; parts 5 to 7 above
  describe the first version (for example, part 7's table ends before L-20 to L-24).

