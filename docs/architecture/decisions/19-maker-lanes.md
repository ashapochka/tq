# ADR-19 Two maker agents build in separate write lanes, and the Lead confirms red and checks the other lane between them
- status: accepted
- date: 2026-11-27
- origin: add-builder-agents

## Context

- **The Lead builds every change today.** The Lead (the main session) writes the tests,
  the code and the fixes, then triages the findings about its own work. The user's reading
  of G2 is the only independent check (ADR-15, Consequences). ADR-15 deferred two maker
  rules until maker agents arrive (Stage 3): the tested checker-above-maker guardrail, and
  a builder rerun one step up after two red gate loops.
- **The key rules are only text.** "Never edit a scenario or a feature file to make a test
  pass" and "see it fail for the right reason" live in the `tdd-red-green` skill. Nothing
  stops one writer from changing a test and its code in the same step.
- **There is a precedent for enforcing a lane with hooks.** The QA engineer's frontmatter
  runs the project guard script's `qa-bash` mode on Bash and its `qa-write` mode on Write
  and Edit. Its read limit (no source, no tests) is text only (ADR-12, ADR-17).
- **ADR-17 sets two limits.** A `hooks:` command line is the one place a core file may
  name an adapter script, and the hook script is adapter. The profile grants no tool and
  no write path.
- **Hooks are not a security boundary.** The guard calls itself "a safety net for
  accidents, not a security boundary" (ADR-12). For makers the limit is sharper: the test
  run imports and runs the code the makers write, so any file can be written through it.
  A Bash allowlist cannot stop that.
- **Measured on 2026-11-27:**
  - `scripts/claude_guard.py` had 159 lines, and scripts are held to 200.
  - The guardrail test treats tier as the model, and the QA engineer (a checker) is on
    sonnet.
  - The first maker run, a sonnet test writer, made 21 tests for $0.60, and review found
    all 21 sound (gate-script-coverage).

## Decision

1. **Two makers, one lane each.**
   - The *test engineer* writes only under the test path (profile: Paths, tests).
   - The *software engineer* writes only under the source path and the scripts path,
     except the guard scripts and the gate scripts. It never writes tests, specs, the
     change's artifacts, agent or skill files, or configuration.
   - The Lead keeps docs, configuration, agent and skill files, the guard and gate
     scripts, and every spec edit.
2. **Writes and Bash are enforced by agent-frontmatter PreToolUse hooks.** These are new
   modes of the project's guard script: `test-write`, `code-write` and `maker-bash`, in a
   module of their own (`scripts/guard_makers.py`).
   - The write modes resolve the real path and allow only paths inside the lane's roots.
   - `maker-bash` allows only the gates, each with an allow-list of reading options
     (selection, verbosity, terminal reports), and read-only `git`, with no shell
     operators. Any other option is denied, whatever its spelling: a deny-list of
     writing options missed equivalent spellings in review (`--override-ini` for `-o`,
     combined short flags).
   - The roots and the commands live in the guard (adapter), not in the profile. A test
     checks that the roots equal the profile's source, scripts and test paths.
   - Amended 2026-11-27 by speed-up-change-turnaround (the user's answer at its G2):
     `maker-bash` is split into `test-bash` and `code-bash`, so the guard knows each
     maker's lane. Both keep everything above, and also allow the gate command with no
     options and `git mv`, `git rm` and `rm` on paths inside the maker's own lane
     (`scripts/guard_moves.py`). Glob paths and standard-library module names in `scripts/`
     are refused. The decision is unchanged: two lanes, and the Lead checks the other lane.
3. **Reads are limited by instruction.**
   - The test engineer reads the specs, the change's proposal, delta specs and tasks, the
     interface part of the design, the existing tests, and the public signatures a unit
     test must call. It does not read the design's implementation notes.
   - The software engineer reads everything it needs.
4. **The Lead's other-lane check is the structural guarantee.**
   - Before each maker run, the Lead fingerprints everything that maker must not touch:
     every tracked or untracked, not ignored file outside its own lane, including
     configuration, docs and the guard and gate scripts. The fingerprint is a hash over
     the content of `git ls-files -co --exclude-standard` for that set, listed afresh
     after the run so that a file the run created is seen. The Lead also snapshots the
     set.
   - After the run, the Lead compares the fingerprint. A difference voids the run, and
     the paths are restored from the snapshot, never from git: earlier task groups' work
     is uncommitted until CLOSE.
   - The hooks catch accidents; the fingerprint catches the rest, including writes made
     through the test run.
5. **Handoff loop in BUILD, per task group:**
   a. The test engineer returns each new or changed test with the failure it expects, and
      each changed existing test with the delta-spec scenario that justifies it.
   b. The Lead confirms red itself: it runs those tests and compares each failure with
      the stated reason. Two kinds pass on the current code by design: a boundary guard,
      and a test that closes a coverage gap or fixes a weak test. For the second kind,
      red means the test fails under a mutation of the line it covers, which the Lead
      runs. The software engineer does not start until every test is red for the right
      reason or accepted as one of these.
   c. The software engineer writes the smallest code to green and runs the gates.
      - A coverage gap is closed by removing code or reported for a test; it is never
        excluded.
      - A test it believes wrong is reported as a `test-dispute` finding, never edited.
   d. The Lead checks the other lane and runs every gate itself.
   e. A `test-dispute`, or a red test that does not fail as stated, goes back to the test
      engineer when the test departs from its scenario, to the user when the scenario
      itself looks wrong (ADR-15), and back to the software engineer when the test matches
      its scenario. A `spec-doubt` from the test engineer is triaged like any finding, and
      its scenario gets no test while it is escalated. Lines the software engineer reports
      as needing a test go to the test engineer.
6. **Rerun one step up.**
   - A gate loop is one maker run ending in the Lead's check (5b or 5d).
   - After two red loops on one task group, that maker is rerun one step up. For the
     makers that step is effort only, from medium to high: makers never run above sonnet
     (the user's decision at G1).
   - The Lead may start a maker at high from the first run when the task group is evidently
     complex.
   - Still red after the raised run: escalate to the user.
7. **Fixes after VERIFY keep the lanes** (the user's decision at G1).
   - A test-weakness or behavior auto-fix goes to the test engineer (red first), then to
     the software engineer.
   - A pure code fix goes to the software engineer.
   - The Lead fixes only docs and configuration.
8. **Tiers.**
   - Both makers are `kind: maker`, on sonnet / medium, so the checker-above-maker
     guardrail is now tested.
   - The UX reviewer is a read-only checker on opus / medium. It runs in VERIFY when the
     diff touches the profile's user-visible text paths.

Out of reach: this record does not force the sequence of phases (ADR-15 keeps that a
procedure) and does not make the hooks a security boundary.

## Options considered

| Option | Why not |
|---|---|
| Keep the current choice: the Lead builds everything | One writer can change a test and its code together. The only independent check is G2 (ADR-15, Consequences). |
| Makers separated by instructions only | `tdd-red-green` already says it in text, and one Edit undoes it silently. The QA precedent shows hooks are cheap here. |
| Hooks on reads too (test engineer blind to source) | Grep and Glob search the whole project by default, so a read hook must deny searches without a path, which breaks normal use. Unit tests must also import real names. Read separation adds less than write separation. |
| No Bash for makers; the Lead runs every gate | Each red-green step would cost a round trip through the Lead, whose context is most of the measured cost (ADR-15, retro R-01). |
| Unrestricted Bash for makers | `ruff --fix`, `ruff format`, `uv add` and `sed -i` would cross lanes, or the stdlib-only rule (ADR-01), without any trace. |
| Hook write roots read from the profile | The profile grants no write path (ADR-17); it would become a permission file. |
| One maker that writes tests and code | The Lead's current state moved to a subagent; nothing structural changes. |

## Consequences

- **Easier:** "never edit a test to make it pass" and "red for the right reason" become a
  hook plus a Lead check with evidence: test ids, failure output and fingerprints.
- **Harder:**
  - BUILD has more round trips, and a coverage gap now costs a test-engineer run.
  - The Lead gives up quick edits to either lane.
  - The fingerprint command is a pipeline, so it may ask for permission once per session.
- **Changed with this record:**
  - the agents `test-engineer`, `software-engineer` and `ux-reviewer`, and the skill
    `cli-ux-heuristics`;
  - the guard module `scripts/guard_makers.py`;
  - the lifecycle's BUILD, fast lane, findings policy and VERIFY;
  - the roster's roles, skills, RASI, tiers and guardrails;
  - the profile's `scripts` and `user-visible text` paths;
  - the fitness tests `test_guard_makers.py` and `test_maker_lanes.py`.
- **Blind spot:** ignored paths are not fingerprinted, so a run could change the
  project's virtual environment unseen (backlog B-38).
- **Deferred:** a fingerprint helper script, if the hand command proves error-prone. The
  trigger is the first BUILD where the Lead misreads a fingerprint.
- **2026-11-28 (add-workflow-script, the user's request, L-41):** the maker Bash modes also
  allow one read-only search command (`scripts/guard_search.py`: grep, find without
  actions, ls, cat, head, tail without -f, wc, with shell characters only inside single
  quotes), since this Claude Code version has no Grep or Glob tool and the makers could not
  search at all. Reading crosses no lane, so both makers get the same search.
- **2026-12-02 (add-devops-engineer, ADR-31):** rules 1, 2, 4, 7 and 8 are amended by ADR-31.
  There are three makers: the software engineer writes `src/tq/` only, and the devops
  engineer writes `scripts/` except the guard scripts, plus `pyproject.toml` and
  `uv.lock`. The check scripts are in the devops lane and watched at G2. The Lead keeps
  the guard scripts.
- **2026-12-03 (delegate-lead-drafting, ADR-34):** rules 1 and 2 are amended by ADR-34.
  There are four makers: the drafter writes the change folders (not the archive) and the
  backlog, plan, estimates and retro-log files, in its own lane and guard
  (`scripts/guard_draft.py`). The Lead no longer writes every spec edit itself: it
  decides them and is accountable for them.
- **2026-12-08 (split-change-lifecycle, ADR-42):** the same kind of hook now guards the
  Lead's own session: the phase guard (`scripts/guard_phase.py`) holds lifecycle steps, not
  write paths, and like these hooks it catches accidents and is no security boundary.
