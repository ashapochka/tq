# ADR-44 Code metrics come from radon's JSON reports and from coverage.py's JSON report of the gate's own data file, one dated row per area at every CLOSE
- status: accepted
- date: 2026-12-10
- origin: add-code-metrics

## Context

- B-186: the user asked to "regularly compute standard code metrics (LOC, complexity, number
  of files, % of coverage, etc.) using standard code analysis/metric computation tools", so
  growth and complexity show as trends.
- The user's answers at add-code-metrics' PROPOSE: a row at every CLOSE, named after the
  change; rows backfilled from git history, one per archived change, without coverage; the
  script in the team core; and, on the tools, "the reliable quality of metrics with
  reasonable speed of execution is a priority", with the recommended tool double-checked
  against its fallback and against non-Python tools on actual runs.
- Constraints (`drivers.md`): the runtime uses the standard library only, so a metrics tool
  is a `dev` dependency (ADR-01); modules stay at 200 lines or less; the team core names no
  project (QS-15).
- The gate fails under 100% branch coverage of `src/` and `scripts/` (`pyproject.toml`,
  `fail_under = 100`), so the coverage percentage reads 100 at every passing gate; its run
  leaves the combined data in `.coverage`. `tests/` is not measured.
- The stack evaluator's comparison (add-code-metrics, 2026-12-10) scored radon 53 of 65,
  the standard library's `ast` and `tokenize` 49, and lizard with pygount 48, with medium
  confidence. radon 6.0.1 was released on 2023-03-26 and is documented to Python 3.12 only.
- The trial on this repository (add-code-metrics, 2026-12-10; 430 files, 69,411 lines),
  measured against a count of our own made from the syntax tree:
  - radon `raw`: code and comment lines within 1% in every area, blank lines exact; no error
    or warning on Python 3.11, 3.13 and 3.14, `PYTHONWARNINGS=error` included; logical lines
    differ by 0.2% between 3.11 and 3.13, and the maintainability index in its second
    decimal, while 3.13 and 3.14 agree.
  - radon `cc` and lizard agree on 5,552 functions but for their definitions: radon counts
    `assert`, lizard counts `finally`; radon matched three hand counts. ruff's C901 counts
    neither comprehensions, boolean operators, ternaries nor asserts, and folds nested
    functions into their parent.
  - pygount, scc, tokei and cloc each classify docstrings or blank lines differently from the
    reference by more than 2% in at least one area; scc's blank lines are far off, and
    tokei's newest release has no binary.
  - Time for the whole tree: radon's three reports about 2.3 s, lizard 0.6 s, pygount 2.9 s,
    scc and tokei 0.01 s, cloc 0.3 s; `coverage json` 0.5 s. radon's `cc` output is not
    byte-stable from run to run, but its parsed content is.
  - An early and a middle archive commit were measured with every tool without error.

## Decision

1. **radon gives the static figures.** radon is a `dev` dependency. The metrics script runs
   its command line, `raw`, `cc` and `mi` with `-j`, as a subprocess of the project's own
   interpreter, and parses the JSON; it never compares raw output bytes.
2. **Lines** are radon's `loc`, `sloc`, `lloc`, `comments`, `multi` and `blank`, summed per
   area. **Complexity** is radon's cyclomatic complexity per function and method, as its
   mean and maximum per area; `assert` counts, as radon defines it. **Maintainability** is
   radon's index per file with its default settings, as the mean and the minimum per area.
3. **Coverage comes from coverage.py's JSON report of the gate's data file.** The script
   sums each file's `num_statements`, `covered_lines`, `num_branches` and
   `covered_branches` by area and computes the branch percentage itself. It runs no tests:
   it refuses when the data file is missing or older than a Python file of an area the
   coverage report measures, unless it is told to leave coverage out. The data file is
   coverage.py's `data_file` setting in `pyproject.toml`, `.coverage` by default; data that
   leaves out a file or an area of a full run (a narrowed gate run writes such data) is refused
   as partial.
4. **One row per area per run**, in a record under the run records: the run's time, the
   change, the commit and whether the tree had changes, the area's figures, and the Python,
   radon and coverage versions, so a step in a trend that comes from a tool or Python
   upgrade can be told from one that comes from the code.
5. **The areas come from the map**, by a key of their own, so the script names no project.
6. **A row is written at every CLOSE** and printed against the previous change's rows; the
   rows from before this decision are backfilled from git history, one per archived change
   at the commit that archived it, without coverage.

## Options considered

| Option | Why not |
|---|---|
| lizard and pygount | Maintained and tested to 3.14, but no maintainability index and no logical lines; pygount counts docstrings with their inner blank lines as comments and some f-string continuation lines as documentation, and is the slowest at 2.9 s; lizard's complexity agrees with radon's but for `assert` and `finally`. The fallback (Consequences). |
| scc, tokei or cloc, installed outside the lock | Fast native counters, but each classifies docstrings or blank lines more than 2% off the reference in at least one area (scc's blank lines far off; cloc counts other triple-quoted strings as comments and skips empty and duplicate files); none gives a per-function complexity; none is in `uv.lock`, so a copy of the core could not reproduce the figures. |
| Our own code on the standard library's `ast` and `tokenize` | No dependency, but about 150 to 250 lines of our own definitions to review and cover, not the standard tools the user asked for. |
| ruff C901 with its cap at 0 | Already locked, but its number is in the message text, it gives complexity only, and it counts less than the standard definition (no comprehensions, boolean operators, ternaries or asserts). |
| wily | Built on radon, with a cache from git history; classifiers end at 3.12, its 2.0 is a pre-release, it refuses a tree with changes, and it writes no JSON or CSV. |
| The metrics script runs the tests with coverage itself | Always fresh, but about 39 s and a green suite each time, where the gate's run has just written the same data. |

## Consequences

- Easier: one tool gives every static figure the user named, logical lines and the
  maintainability index included; coverage costs no test run; a row records the versions
  its figures depend on.
- Harder: a dev dependency (radon, with mando and colorama) with no release since 2023-03;
  the branch percentage of `src/` and `scripts/` stays at 100 at a passing gate, so the
  moving coverage figures are the counts; radon's logical lines are a heuristic; tests'
  complexity counts each `assert`.
- The trend holds for one Python version: a Python upgrade can move logical lines and the
  maintainability index slightly, which the version columns show.
- The complexity cap in the gate (ruff C901, 8) and these figures measure different things:
  a function under the cap can show a radon complexity far above 8.
- The code metrics figure is about 150 KB of PNG per notebook refresh, beyond ADR-33's
  30-80 KB per chart; split it or lower its size if the history's growth matters.
- Deferred, with trigger: move to lizard and pygount, dropping the maintainability index and
  logical lines, when radon fails or warns on the project's Python or its repository is
  archived (RK-52).
