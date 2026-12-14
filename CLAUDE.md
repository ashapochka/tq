# tq: minimalist CLI task tracker

Python (stdlib-only at runtime), SQLite in WAL mode, managed with uv, run
mainly under WSL. The user reviews the Python code and is not a low-level
specialist: prefer plain, readable code over clever code.

User docs and the package tree live in `README.md`. Behavior lives in the
OpenSpec specs under `openspec/specs/`. Detailed conventions are in
`.claude/rules/` and load when you touch the matching files. Where everything in
the repository lives, and which file is the source of truth for each record:
`STRUCTURE.md`.

## Gates (all must pass before a change is done)

```
uv sync
uv run ruff check --no-cache
uv run ruff format --check --no-cache
uv run mypy                    # src/ and scripts/, strict
uv run python scripts/secret_scan.py
                               # gitleaks over the files a commit could carry (ADR-46)
uv run pytest --cov --numprocesses=auto --dist=loadfile
                               # parallel workers (ADR-36); fails under 100% branch
                               # coverage of src/ and scripts/
uv run python scripts/check_traceability.py
openspec validate --all --strict
```

Always use `--no-cache` for ruff: a stale cache once reported clean code that
failed on a fresh checkout. Report test results with exact counts.

## Workflow

- Specs are the contract. Changes go through OpenSpec and the `change-lifecycle` skill: ask the
  user only at the start choice when they name no change, in the PROPOSE interview, at G1 (approve a proposal), at G2 (accept) and to approve the plan at a
  grooming. After "accept", commit, archive,
  commit and push; fix in-scope findings yourself, escalate the rest. Minor findings are fixed before
  acceptance, in every review round, unless the fix belongs to another module or a later
  change; ask about one only when its fix needs the contract changed, on serious doubt
  whether or how to fix it, or when it is really major or worse (L-38, `change-lifecycle`,
  Findings policy). Any acceptance (G2, a grooming plan, a review's decisions) is the
  request to commit and push (L-57, L-64). A light-lane fix needs no acceptance: when it
  ends with nothing for the user (full gate passed, every finding settled by the findings
  policy, nothing waiting for an answer), commit it, close it and push it by default, as a
  plain push of the current branch to its remote that carries only its own commits, never
  with force and never to another branch or remote (L-72, `change-lifecycle`, Light lane);
  when something waits for the user, commit and close it and push on their answer. In a
  run of several changes the user picked at a start that names no change (L-73,
  `change-lifecycle`, Choosing what to start), the Lead's acceptance of each one commits,
  archives and commits it, and pushes it when the run's first interview said so. Any
  other commit or push waits for a request.
- Contract-first and test-first: see each test fail for the right reason before the code. Never
  edit a scenario to make a test pass; if the contract looks wrong, stop and ask.
- Three test layers: unit, behavior (Gherkin), end-to-end. See `.claude/rules/testing.md`.
- Spec quality: run `/spec-review <change-name>` on a change's delta before writing its
  tests, and `/spec-review` (all specs) when the report's "archives since the last
  review" reaches 8, or before modifying a large spec. Findings are proposals only.
- Rituals (the lifecycle's Rituals table): after every CLOSE, run what is due. Plan:
  `PLAN.md` is the working plan; start the change the user names or picks from it
  (`change-lifecycle`, Choosing what to start), and keep it current at
  every CLOSE and grooming. Grooming: after every retro, when the plan runs out of planned
  changes, when 3 items wait unplaced, or on request; it ends with a plan the user approves.
- Backlog: when the user postpones something ("later", "not now"), add it to
  `BACKLOG.md` with a trigger and an estimate (size, cost, time; L-39) before the turn
  ends and report its ID. A backlog or plan edit made at the user's request is committed
  and pushed (L-65; `change-lifecycle`, Starting a change). Every planned change in `PLAN.md` carries an estimate too. Check it when
  proposing a change.
- QA: run `/qa` after each feature, defect fix or refactoring and before archive. Fix open
  crash defects (`qa/DEFECTS.md`) first: failing automated test, then the fix, then QA verifies.
- Architecture: decisions are ADRs in `docs/architecture/`. Before archive run `/architect review`
  when `scripts/architecture_candidates.py` prints `TRIGGER`; findings are proposals only.
- Notices (ADR-29, L-58): when a request starts work that runs without the user (a
  lifecycle go-ahead, a start the user chose, a fix to make, any task that starts an agent, a gate
  run or a QA pass, or takes more than about 5 minutes; the full list is in
  `change-lifecycle`, Starting a change), start the watchdog first
  (`uv run python scripts/team/notify.py watch` in the background); end that work with
  `uv run python scripts/team/notify.py send --title '<what>: <change-name, or adhoc outside a change>' --text '<at most 5 lines:
  the outcome, or what you need and your recommendation>'` whether it finished, waits at
  a gate or is blocked.
- "Show me the notebook" means a link to it running (L-59): refresh it, serve it in the
  background with the command `notebooks/README.md` (Open it) gives, check that the page
  answers and that the server's environment runs the notebook (`uv run --with jupyterlab
  python scripts/team/run_notebooks.py --out <a scratchpad folder>`, which leaves the committed
  file alone), and give the link the server prints (or `jupyter server list`), with `/lab`
  replaced by `/lab/tree/<name>.ipynb`.
- Do not change settings, hooks or permissions unless asked. Temporary files go in the scratchpad.

## Safety: the real database

`~/.local/share/tq/tq.db` holds the user's real tasks. No hook guards it: the user turned
the real-data hook off on 2026-11-29 (L-47), so this rule is the protection. Every command
that runs `tq` names its data home in front: `XDG_DATA_HOME=$HOME/.local/share/tq-test tq
...` for the test database (`~/.local/share/tq-test/tq/tq.db`, kept between sessions), or
`XDG_DATA_HOME=$(mktemp -d) tq ...` for a throwaway one. The value must be an absolute
path: `tq` uses the real data for an empty or relative value. Run `tq` against the real
database only when the user asks: every command opens the file, and the first run after
an upgrade changes its schema, even `tq list`. The real data home also holds
`google-calendar.json` once the user connects: agents never run `tq calendar connect` or
`disconnect` (nor `sync` later) unless the user asks (the gate's tests and the QA runner,
on their own throwaway data homes with a fake client, are not such a run), and the test
data home is never connected. Agents never read, print or copy any `google-calendar.json`, the
real one or a test's (nor a `.tmp` copy a crash leaves), or a downloaded `client_secret*.json` unless the user asks: the settings'
deny rules miss a command that does not name them (ADR-49 rule 9).

## Lessons learned

What the team learned lives in the skills that apply it; its evidence is in
`docs/team/lessons.md` (ADR-20, ADR-30).
