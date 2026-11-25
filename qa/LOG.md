# Run log

One entry per QA run, oldest first. Heading shape:
`## R-01 2026-11-26 | trigger: <what changed> | commit: <short sha or working-tree>`.

## R-01 2026-11-26 | trigger: add-qa-engineer | commit: working-tree
- scope: all areas (first run; the QA tooling itself was just built on top of edcd3fe)
- scripted pass before exploring: 12 seed scenarios, 12 passed, 0 known, 0 failed, 0 fixed?
- explored (qa/scratch, `--explore`): titles, due forms and edges (leap days, year end,
  24:00, 9999, DST gap in Europe/Berlin, odd and unknown TZ), every priority spelling,
  ID forms and sizes, state combinations across the three views, usage errors, v1/v2/new/
  corrupt databases, read-only data directory, LANG=C, TERM=dumb
- defects: D-01 (crash, IDs beyond 64 bits), D-02 (crash, read-only data directory),
  D-03 (crash, corrupt database file), D-04 (wrong, 9999-12-31 "not a real date"),
  D-05 (wrong, due value starting with a dash reported as missing), D-06 (rough,
  abbreviated options accepted)
- not reproduced in this run: more than ~32000 IDs in one command (not tried: the runner
  has no way to build such a command short of a 200 KB hand-written line); closed output
  pipe (`tq list | head -0`; the runner runs without a shell and cannot close stdout)
- added: QA-013 to QA-023 (10-sessions.md), QA-024 to QA-035 (20-errors.md), QA-036 to
  QA-045 (30-storage.md); 33 scenarios
- final `--all`: 45 scenarios, 38 passed, 7 known (QA-031, QA-033, QA-034, QA-035, QA-043,
  QA-044, QA-045), 0 failed, 0 fixed?; concurrency scenarios QA-012 and QA-039 to QA-042
  passed on three further runs each

## R-02 2026-11-26 | trigger: add-qa-engineer runner extensions | commit: working-tree
- scope: follow-up to R-01 by the main session, not an exploration run
- verified by hand in a sandbox: D-04, D-05, D-06 reproduce as logged; two suspicions the stand-in
  could not test also reproduce (more than ~32000 IDs; a closed output pipe)
- runner extended so those could be written down: `<RANGE:a-b>`, `@stdout-closed`, `[exit any]`
- defects: D-07 (crash, a very long list of IDs), D-08 (rough, closed output pipe)
- added: QA-046, QA-047 (40-limits.md)
- the real qa-engineer agent's hooks were probed once: the runner was allowed, `tq --help` and a
  write outside qa/ were blocked, a write inside qa/ was allowed
- final `--all`: 47 scenarios, 38 passed, 9 known (QA-031, QA-033 to QA-035, QA-043 to QA-047), 0 failed, 0 fixed?

