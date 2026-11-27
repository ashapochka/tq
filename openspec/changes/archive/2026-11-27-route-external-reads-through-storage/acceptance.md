# Acceptance: route-external-reads-through-storage

## Outcome

- `tq` reads its surroundings (environment variables, the time zone database, its configuration
  file) only in the storage layer, through three plain classes: `Environment`, `ZoneDatabase`
  and `ConfigurationFile`. Fitness tests keep it so, and keep the one allowed exception (the
  implicit local-zone `.astimezone()`) to `domain` and `render`.
- One file, `src/tq/config.toml`, installed with `tq`, holds the version, the names (command,
  data folder, database file) and the tuning values (busy timeout, default due time, ID
  limit). `tq` reads it once per start into a frozen `Settings` value passed down every layer;
  no module keeps these values as constants. `pyproject.toml` takes the version from it.
- The version is written `<version>` in the specs, README and QA scenarios; a test fails when
  any other file names it. The other values stay readable in the docs, checked against the
  file by anchored-copy tests.
- A missing or damaged configuration file ends every command with one line and exit 1.
- Python 3.11 is the floor (mypy is pinned to it too).
- Start-up: `tq list` median 31 ms before, 37 ms after (p95 up to 43 ms), against QS-06's
  assumed 50 ms.

## Demo

Throwaway data directory, installed command, `TZ=Europe/Berlin`:

```
$ tq --version
tq <version>                      (the version config.toml names)
$ tq add call dentist -p high --due "2099-11-25 09:00"
added #1  call dentist  [high]  (due Wed 25 Nov 2099 09:00)
$ tq list
#1  high  Wed 25 Nov 2099 09:00  call dentist
$ TZ=Nowhere/Land tq when 2099-11-25
tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
Wed 25 Nov 2099 09:00
$ tq list   # configuration file pointed at a missing path (in-process, cli.run)
tq: cannot use the configuration file /tmp/…/missing/config.toml: it does not exist. Reinstall tq.
[exit 1]
```

## Gates

```
ok    uv sync                 Checked 22 packages
ok    ruff check              All checks passed!
ok    ruff format --check     389 files already formatted
ok    mypy                    Success: no issues found in 77 source files
ok    pytest --cov            2763 passed | TOTAL 3081 0 776 0 100%
ok    traceability            every checked spec scenario has a Gherkin scenario
ok    openspec validate       Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA: `qa_run.py --all` 79 scenarios, 79 passed; `--check-defects` 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 5 | 5 | 0 | 0 | 0 |
| solution-architect decide, review (3 runs) | opus / medium | 10 | 8 | 0 | 2 (second round) | 0 |
| code-reviewer (2 runs) | opus / high | 12 | 9 | 0 | 3 (second round) | 0 |
| ux-reviewer (2 runs) | opus / medium | 7 | 5 | 0 | 2 (second round) | 0 |
| prompt audit, general-purpose (2 runs) | opus / high | 7 | 5 | 0 | 2 (second round) | 0 |
| qa-engineer | sonnet / medium | 0 defects, 1 observation | – | – | 1 (attached `-p`) | – |
| test-engineer | sonnet / medium | 1 (spec-doubt) | 1 | 0 | 0 | 0 |
| software-engineer | sonnet / medium | 2 (test-disputes) | 2 | 0 | 0 | 0 |

## Findings

First round, all fixed (design D12 records each fix):

- spec-reviewer F-01..F-05 minor: Purpose, one name for the file, the unparsable-file
  scenario, "nothing created" on every scenario, implementation wording. Fixed in the deltas.
- architect (decide) F-01..F-03 minor: consequence lines on ADR-01/04/09/10, the
  `.astimezone()` fitness check, the hatch-pattern check. Fixed.
- test-engineer F-01 (spec-doubt, major): `exits._silence` also calls `os.close`; the design's
  allowance missed it. Design D10 and ADR-22 rule 4 corrected; no code change.
- software-engineer F-01 (test-dispute, major): two tests still called `data_directory` with
  `Settings`; the test engineer fixed them. Group 2 also: the boundary allow-list and the
  README tree followed the new modules.
- Lead (BUILD): the ADR-16 command-hint checker no longer recognized `{command} restore`
  after `COMMAND_NAME` went; widened, with samples.
- code-reviewer F-01..F-09 minor: reinstall advice and empty program name, `inf`/`nan` busy
  timeout, not-UTF-8 test (mutation run: killed), duplicate step, pinned values, `program`
  rename, docstring, `World.db_path`, testing rule.
- architect (review) F-01 major: a zone path the user may not enter raised `PermissionError`
  and every command failed with "cannot write the output" (reproduced on 3.13); fixed.
  F-02..F-05 minor: ADR-22 rule 6 and `data_directory`, settings-flow fitness tests, mypy
  floor, ADR-14/16/22 wording. Fixed.
- ux-reviewer F-01..F-05 minor: README wording and a "Configuration file" paragraph,
  "cannot use", the TOML wording, the reinstall name. Fixed.
- prompt audit F-01 major (storage rule named too few readers), F-02..F-05 minor. Fixed.

Second round (reruns after the fixes), not acted on, as the lifecycle says:

- code-reviewer F-01 **major**, confirmed by the Lead: a configuration file with an integer
  over 4300 digits raises a plain `ValueError` from `tomllib` that the narrowed TOML clause no
  longer catches: a traceback, against "SHALL print no program traceback". A regression of
  this change's own fix pass (D12.2).
- code-reviewer F-02 **major**, confirmed by the Lead: `busy_timeout_seconds = 1` followed by
  400 zeros raises `OverflowError` in `math.isfinite`: a traceback.
- code-reviewer F-03 minor: `domain/due` `_too_far(shown, command)` missed the `program` rename.
- architect F-01 minor: ADR-22 rule 9 does not name the three settings-flow fitness tests and
  what they cannot see (aliased imports, hand-made caches).
- architect F-02 minor (hypothesis): `zoneinfo.ZoneInfo(name)` may raise `PermissionError` for
  an unreadable zone file under the zone path.
- ux-reviewer F-01 minor: the unreadable-file problem shows the system text (`Permission
  denied`) unlike the other "it …" problems; F-02 minor: "it is not valid TOML, it is not UTF-8
  text" stutters.
- prompt audit F-01 minor: `.claude/rules/dates.md` still shows `parse_due(text, now)`;
  F-02 minor: storage.md does not name `failures.py`'s write-permission check among the
  readers.

QA observation (R-13): `tq add i -p3`, `-phigh`, `-p=high` and `-pp` are usage errors with the
title hint. This came with settle-add-and-due-behavior (commit 369e591, the dash-title rule),
after that change's last QA run, not with this change: the code at HEAD behaves the same. The
README already says "written with a space: `-p high`, not `-phigh`"; no spec covers the
attached form. QA rewrote QA-021 and QA-026 to the README and added QA-077.

Dismissed: none.

## Maker edits to watched paths

```
 scripts/qa_lib/matching.py            |  26 ++-   (software engineer, group 4: the <version> placeholder)
 tests/unit/test_architecture_rules.py | 343 ++++++-- (test engineer: the boundary allow-list, the
                                                       command-hint checker widened, the D10 and
                                                       D12.9 fitness tests, the probe of --version)
 tests/unit/test_coverage_gate.py      |   7 +-     (test engineer: the tomli fallback removed)
```

No new files on the watched paths.

## Decisions for you

1. **Fix the two second-round majors before accepting?** I recommend yes: one test-engineer
   and one software-engineer run (about 2 USD): catch `ValueError` in the TOML clause (with
   the digit-limit test), convert the busy timeout with `float()` under `except
   OverflowError` before `math.isfinite` (with the 400-zero test), and the `_too_far` rename.
   Both majors break the failure-reporting SHALL ("no program traceback"), and the first is
   a regression this change made. The other second-round minors (ADR-22 rule 9 wording,
   dates.md and storage.md wording, the two UX wordings, the `ZoneInfo` hypothesis) I would
   fix in the same pass: the docs ones are mine, the rest are one line each. Reply "fix" for
   this, or "accept" to take the change as it is and put them in the backlog.
2. **Attached priority (`-p3`, `-phigh`, `-p=high`, `-pp`).** I recommend keeping today's
   behavior (usage error and the title hint), which the README documents, and accepting QA's
   rewrite of QA-021/QA-026 and QA-077; a spec scenario for it belongs with close-spec-gaps
   (B-52). Process gap behind it: the previous change's review fixes changed code after its
   last QA run. I recommend that VERIFY reruns the scripted QA pass after the fixes (this
   change did, 79/79) and that the lifecycle says so (a lesson at CLOSE).
3. **ADR-22** (proposed): "Only storage reads the process's surroundings; the configuration
   is one packaged file read into a Settings value; Python 3.11 is the floor". "accept"
   accepts it.
4. **Register** (from the architecture review): RK-04's trigger ("requires-python rises")
   fired: add to its mitigation "checked at route-external-reads-through-storage: the floor
   rose to 3.11 and `tests/unit/test_cli_dash_words.py` passes". Proposed new RK-06 "The gates
   may not check code against the Python floor": I recommend not adding it, because this
   change already pins mypy to the floor with a test (D12.10), which removes the condition.
   Already applied at PROPOSE (in the change's diff): RK-05 added, and ADR-22 linked from
   RK-01, RK-03, with B-65 on RK-02; RK-01's mitigation and QS-06's measure record the
   start-up figures.

## Team cost

Agents (`report --change route-external-reads-through-storage`):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 3,699,891 | 2.83 | 1.41 |
| general-purpose | claude-opus-5-5 | high | 2 | 1,096,470 | 1.24 | 0.62 |
| qa-engineer | claude-sonnet-5-5 | medium | 1 | 985,806 | 0.36 | 0.36 |
| software-engineer | claude-sonnet-5-5 | medium | 4 | 3,377,758 | 1.50 | 0.38 |
| solution-architect | claude-opus-5-5 | medium | 3 | 1,809,735 | 2.47 | 0.82 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 55,049 | 0.21 | 0.21 |
| test-engineer | claude-sonnet-5-5 | medium | 4 | 20,174,074 | 5.82 | 1.46 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 504,238 | 0.92 | 0.46 |

Total 15.35 over 19 runs (resumed runs count once).

Lead (`report --run 72385c8b-d526-4b33-9444-0e68cce86178`): 14.45 USD, 41.9 M tokens; first
call 43,311 tokens of context. The session also did the rituals edit (b4976c1) and B-66
before this change, so the figure slightly overstates the change.

Work (`work --change`): every run has a work record; all serve B-64. Test engineer 4 runs,
tasks 2.1, 3.1, 4.1, 5.1, 6.1, 89 files; software engineer 4 runs, tasks 2.2, 3.2, 4.2,
6.2, 42 files; reviewers 12 major-or-minor findings (code), 10 (architect), 7 (UX),
7 (prompt audit), 5 (spec).

Estimate against actuals:
- Size: estimated large; actual large (6 groups, about 110 files): inside.
- Cost: estimated 25–50 USD; actual 29.80 USD (15.35 agents + 14.45 Lead): inside.
- Time: estimated 70–160 min from G1 to G2; actual 57 min (18:53 to 19:50): below the range.
  The driver: the makers ran in large merged groups and the review fixes took one pair of
  runs; the estimate's time range came from changes with more escalations.

## Tier changes

None.

## After G2: the user's decisions and the fix pass

The user answered: 1 fix, 2 ok, 3 accept, 4 ok; afterwards accept.

- Fix pass (design D12, items 11–16; one test-engineer and one software-engineer run, both
  resumed): a parse failure of any kind, including `int`'s digit limit, is one line; a huge
  busy timeout is refused; `it cannot be read, <reason>`; `its bytes are not UTF-8 text`; an
  `OSError` from `zoneinfo.ZoneInfo` means an unknown zone; the `_too_far` rename. The Lead
  fixed the second-round wording findings: ADR-22 rule 9 names the three settings-flow tests
  and what they cannot see, `.claude/rules/dates.md` shows `parse_due(text, now, settings)`,
  `storage.md` names `failures` among the readers, `architecture.md` points to its tests.
  No reviewer reran on this pass, by the user's "afterwards accept".
- Gates after the fix pass: 7 of 7; pytest 2766 passed, TOTAL 3089 statements, 778
  branches, 100%. The Lead's probes of the two crashes (5000-digit integer, 400-zero busy
  timeout) now give the one-line `ConfigurationError`. QA scripted pass `--all`: 79 of 79;
  `--check-defects`: 0 open, 0 blocking.
- Decision 2: the attached-priority behavior stays; a spec scenario for it is added to B-52;
  the scripted QA rerun after code-changing fixes is now in the lifecycle (L-34, trial).
- Decision 3: ADR-22 accepted.
- Decision 4: RK-04's mitigation records the checked trigger; RK-06 not added.

- Final cost after the fix pass and CLOSE harvest: agents 15.99 USD over 19 runs, Lead
  16.99 USD (whole session): 32.98 USD, inside the 25–50 estimate.

Accepted by the user.
