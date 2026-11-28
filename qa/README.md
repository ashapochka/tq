# QA

How `tq` is tested as a user would use it: the installed command, in a throwaway
sandbox, from outside. The QA engineer (`.claude/agents/qa-engineer.md`, run with
`/qa`) keeps this folder up to date; you can also run the scenarios yourself.

```
uv run python scripts/qa_run.py --all                 # every scenario
uv run python scripts/qa_run.py --since HEAD~1        # what covers files changed since a commit
uv run python scripts/qa_run.py --ids QA-001,QA-007   # chosen scenarios
uv run python scripts/qa_run.py --explore qa/scratch/try.md   # try commands, no checks
uv run python scripts/qa_run.py --check-defects       # fail on an open, undeferred crash defect
```

Every scenario runs in a new temporary data directory with its own `HOME` and `TZ`;
your real tasks are never touched.

## Files

| File | What it holds |
|---|---|
| `scenarios/*.md` | executable transcripts (format below) |
| `charters.md` | exploration missions and the corner-case classes to sweep |
| `areas.json` | which source paths and spec capabilities belong to which areas (scenario tags) |
| `DEFECTS.md` | every defect, from discovery to verified fix |
| `LOG.md` | one entry per run |
| `scratch/` | throwaway trials (not committed) |

## Scenario format

```
## QA-012 Title of the scenario [tag, tag]
- origin: where it came from (a change, a defect, a session)
@db v2                         starting database: v1, v2, new, corrupt
@readonly                      no write permission on the data directory
@env TZ=Asia/Tokyo             an environment variable (not PATH, HOME, XDG_*, UV_*, PYTHON*)
@known D-03                    expected to fail until that defect is fixed
@stdin buy milk                input for the next command (\n for a new line)
@parallel 4                    run the next 4 commands at the same time (only exit status is checked)
@stdout-closed                 run the next command with its output already closed, as in `tq list | head -0`
$ tq add buy milk              a command: it must be tq, and it runs without a shell
added #1  buy milk             expected standard output, one line each
! tq: some error               expected standard error ("!" and a space)
[exit 1]                       expected exit status (default 0; `[exit any]` accepts any status)
```

In a command, `<RANGE:1-5>` stands for `1 2 3 4 5`. An empty output line is written `<BLANK>` (blank lines in the file are ignored). In expected
text, `<TIME>` matches a displayed date and time such as `Wed 25 Nov 09:00`,
`<ANY>` matches any text, `<version>` is the version that `src/tq/config.toml` names, and a
line `...` matches any number of lines. Nothing printed
means nothing expected: an unlisted line on standard output or error is a failure.

Results: PASS, FAIL, KNOWN (fails, as its `@known` defect says it should) and FIXED?
(a known scenario passes: remove `@known` and mark the defect fixed). Exit status 1 for FAIL
or FIXED?.

## Run log

`LOG.md` has one entry per QA run, newest last, headed
`## R-nn YYYY-MM-DD | trigger: <what changed> | commit: <short sha or working-tree>`,
then what ran, the results and what was added. `tests/unit/test_qa_files.py` checks the
heading.

## Defects

`DEFECTS.md` has one block per defect:

```
### D-01 Short title
- severity: crash | wrong | rough
- status: open | fixed | verified | wontfix
- found: <commit> or pre-existing
- repro: tq done 99999999999999999999
- expected: what should happen
- actual: what happens
- scenario: QA-031
- fixed-in: <change name>              (fixed or verified; archived, or in progress)
- commits: <hash>[, <hash>]            (fixed or verified: the full 40-character hashes of the commits with the fix, added at the change's CLOSE; required once that change is archived)
- fixing: <change name>                (an open defect being fixed in a change in progress; replaced by fixed-in once fixed)
- deferred: B-18                       (an open defect knowingly postponed, or a fixed one whose change is archived and which QA has not verified: an open backlog item that names this defect)
- reason: why                          (wontfix)
```

`crash` is a traceback, data loss or corruption; `wrong` is a wrong result or a misleading
message; `rough` is cosmetic or ergonomic. IDs are never reused. An open or wontfix defect's
scenario carries `@known D-nn`; once fixed, the tag is removed. A fix starts with a failing
automated test in the project's test layers; QA verifies it on the installed command.
An open `crash` defect that is not deferred blocks archive (`--check-defects`).

Every outstanding defect names where its work is (B-36): an open one has `deferred` or
`fixing` (not both), and a fixed one whose change is archived has `deferred` while it
waits for QA. The QA engineer logs a new defect with neither; the Lead adds one when it
triages QA's report. When QA verifies a fix, it sets `verified` and removes the
`deferred` line; the Lead then closes that backlog item, or drops the defect from it, when
it reads QA's report. `tests/unit/test_qa_files.py` checks these fields, and
that the backlog item each `deferred` names mentions the defect.

## What the QA engineer does and does not do

Does: learn behavior from the README and specs, run scenarios and exploration through
`qa_run.py`, add scenarios for new features, log defects with an exact repro, write a run
entry, report. Does not: read `src/`, run `tq` any other way, fix defects, or write
outside `qa/`.
