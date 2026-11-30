# Acceptance: improve-qa-runner

## Outcome

The QA runner can now test what B-92 said it could not. Each feature is documented in
`qa/README.md`:

- `@tty`: a terminal on standard input, with typed `@stdin` text, where `\x04` at the start
  of a line is Ctrl-D.
- `@db tasks N`: N active tasks, #1 to #N; 1000 take well under a second.
- `@db damaged`: a database `tq` made, with a damaged page.
- `@noenter`: a data folder that cannot be entered.
- `@data-link-to-mnt`: a data location linked to `/mnt`.
- `@fake-powershell [fail]`
- `<DIGITS:n>` in a command.

A failing set-up now fails one scenario instead of stopping the run. A bad token is
refused when the file is read, with its file and line.

QA used the features at once: 23 new scenarios (QA-157 to QA-179) cover purge's question at
a terminal, exactly 1000 IDs, a 4400-digit ID, the toast paths, a damaged database, a folder
that cannot be entered and a link to `/mnt`. All pass, and no defect was found.

## Demo

```
$ uv run python scripts/qa_run.py --ids QA-157,QA-166,QA-174,QA-176
4 scenarios: 4 passed, 0 known, 0 failed, 0 fixed?
# QA-157 purge at a terminal (y), QA-166 exactly 1000 IDs, QA-174 the toast with the fake
# powershell.exe, QA-176 a damaged database
$ ls /mnt
c  wsl  wslg
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.41ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  545 files already formatted
ok    mypy                    0.2s  Success: no issues found in 97 source files
ok    pytest --cov           26.4s  3496 passed in 25.61s | TOTAL 4082 0 988 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA: the `fixes` task's scripted pass, 174 scenarios: 174 passed, 0 known, 0 failed;
`--check-defects`: 0 open, 0 blocking. That pass now takes about 540 s (it was 400 s):
QA-174 and QA-175 wait 62 s each on the real clock (B-101).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (3 runs, one cut short by an API error) | opus / high | 17 (2 major, 15 minor) | 16 | 0 | 0 | 1 (F-06) |
| prompt-auditor (2 runs) | opus / high | 7 (4 major, 3 minor) | 7 | 0 | 0 | 0 |
| qa-engineer (2 runs, one cut short by an API error) | haiku / high | 0 defects, 9 observations | 0 | 2 items extended (B-99, B-101) | 0 | 3 (as specified, or no action) |

## Findings

- code review F-01 error-path major: a failing set-up `tq add` crashed the whole run.
  Fixed: a `SandboxError` and a FAIL (red, then green). Round 2 (F-15) added the exit status
  and a set-up timeout.
- code review F-02 test-weakness major: the `@db tasks` test did not check IDs. Fixed (the
  ids+1000 mutation is caught).
- F-03, F-04, F-07, F-13, F-16 test-weakness and rule minors: fixed, each proven by its
  mutation. For F-04, the simpler old clean-up loop survived the strengthened tests, so it
  was put back, as the review proposed.
- F-05 error-path minor: bad tokens are refused at read time with file and line. Fixed.
- F-06 error-path minor: dismissed. A 100,000-character `@tty` text to a command that never
  reads ends at the timeout on the code as built: a canonical-mode terminal drops input
  past its line limit instead of blocking. The test stays as a guard.
- F-08 to F-12, F-14, F-17 rule, readability and simplification minors: fixed.
- prompt audit round 1 F-01 major: the `@tty` input-ending rule was missing from the README.
  Fixed before QA's rerun, so QA would not log a false hang. F-02 minor: fixed.
- prompt audit round 2, F-01 to F-03 major and F-04, F-05 minor: all on the new L-52 text.
  They were the QA agent's own step still asking for exploration, a raise the roster does not
  allow, and the core/adapter label. Fixed as proposed, taken under L-51.
- QA R-30 observations: 1, 2 and 9 (the toast text is not visible to a scenario, no
  digit-run token for output, 62 s waits) went to B-101. 3, 4, 5 and 7 (the watch loop's
  start line under a damaged database, spaces around answers, Ctrl-D on the prompt's line,
  the `/mnt`-link wording) went to B-99. 6 (a blank line after Ctrl-C) is as already pinned.
  8 (`--explore` refuses a whole file on one bad line) needs no action.
- Process finding, the user's correction (L-52): the haiku QA engineer was briefed with
  open exploration in every change of the wave. R-30 took about 109 minutes and 242 tool
  calls against a 20-minute box, and the Lead extended its box instead of stopping it. Now
  `/qa` step 2 names the gaps and forbids open exploration on haiku. The QA agent's step 2
  covers only the named gaps; that edit takes effect from the next session (L-37).
- Process finding, minor: the first code-review run and the first QA run stopped on an API
  error (HTTP 403, subscription refused). Both were rerun after you said to keep going.
- Overruns: QA R-30 (above). No other run passed its box.

## Maker edits to watched paths

By the software engineer, in its lane (`scripts/qa_lib/` is watched): `directives.py`,
`expand.py`, `explore.py`, `model.py`, `process.py`, `runner.py`, `sandbox.py`,
`transcript.py`; new: `spawn.py`, `seeding.py`, `fake_powershell.py`.

## Decisions for you

None.

## Decisions made for you

Taken under the wave-4 authorization (L-51), each reversible:

- **B-92 was scoped.** The seven features were built. Moving the clock and
  `XDG_DATA_HOME` values are parked as B-101, because they need a product hook or a
  safety decision. The padding token was dropped as no longer needed.
- **The L-52 wording follows the prompt audit.** Exploration is asked for only on a tier
  the roster already allows (today: opus for a pre-release audit). If you want a regular
  sonnet tier for exploratory QA, that is a roster change for you to decide at the retro.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 3 | 1,858,675 | 2.52 | 0.84 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 911,162 | 1.01 | 0.51 |
| qa-engineer | claude-haiku-5-5 | high | 2 | 52,291,490 | 3.30 | 1.65 |
| software-engineer | claude-sonnet-5-5 | medium | 4 | 2,157,544 | 0.93 | 0.23 |
| test-engineer | claude-sonnet-5-5 | low | 4 | 1,025,265 | 0.66 | 0.16 |

Total 8.42 over 15 runs. The work report counts 15 runs; the round-2 runs came after it and
are in the ledger at CLOSE. The QA engineer cost more than the rest of the agents together
(52 million tokens). The Lead's session went from 25.04 to 39.70 USD, about 14.66 for this
change; it carries the whole wave (L-01).

Estimate against actuals: size large (as revised at PROPOSE); cost about $23.08 against
$18-32, inside; time about 195 min from G1 (about 17:20) to G2 (20:36) against 45-90, far
over. The causes were the QA run of about 109 minutes, the API stop and restart of two
runs, and two fix rounds.

## Tier changes

None.

Accepted by the Lead under L-51.
