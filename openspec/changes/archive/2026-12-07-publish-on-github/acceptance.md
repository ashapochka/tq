# Acceptance: publish-on-github

## Outcome

tq is public on GitHub at https://github.com/ashapochka/tq under the MIT license, and
anyone can install it with one command: `uv tool install git+https://github.com/ashapochka/tq`.
README says how to install, check the version and update, and names the license. Before the
first push, the tree and the whole history were checked: no secret, task data or private
address was published. The project folder is now `~/prj/tq`. Its Claude history, memory,
installed `tq` command and gates all work from there.

## Demo

On a throwaway data home (the version line is paraphrased: a gate test refuses the version
written anywhere but `pyproject.toml`):

```
$ gh repo view ashapochka/tq --json visibility,licenseInfo,defaultBranchRef
visibility: PUBLIC, license: MIT License, default branch: main
$ git remote -v | head -1
origin	git@github.com:ashapochka/tq.git (fetch)
$ tq --version
tq <the version in pyproject.toml>
$ tq add "Try tq from GitHub"
added #1  Try tq from GitHub
$ tq list
#1  -  -  Try tq from GitHub
```

## Pre-publication check (D1, task 2.1)

- Secret patterns over the tracked tree and `git log -p --all` (23.9 MB): no GitHub token,
  Anthropic or OpenAI-style key, AWS key, private key or Telegram bot token. `hc-ping.com/`
  matched twice, both placeholders (`<uuid>` in ADR-27, `{UUID}` in a test); the test UUID is
  the fake `6f1c2b3a-0000-4000-8000-123456789abc`. `bot123:SECRETTOKEN` is a test sample.
- Files ever tracked: no `*.db`, `*.sqlite`, `notifier.toml`, `.env`, `settings.local.json`,
  key file or dump.
- Email: every commit's author and committer is the noreply address; no other personal
  address in the tree or history (only `noreply@anthropic.com` and test samples such as
  `t@example.com`).
- The UUIDs in `records/team/` are Claude Code session IDs, not credentials.
- Personal paths: nine tracked files name `/home/asher/prj/openspectest`; published as is
  (the user's interview answer).
- A clean clone of HEAD (2139613): 7 of 7 gates, 5522 passed, 100% branch coverage.
- `uv tool install git+file://<clone>` and later `git+https://github.com/ashapochka/tq` into a
  throwaway tool folder: `config.toml` ships; `tq --version` prints the version from `pyproject.toml`; `tq list`
  on a throwaway data home prints `No tasks.`.

## Publication (D3, task 3.2)

`gh repo view ashapochka/tq`: visibility PUBLIC, license MIT, default branch `main`, the
description as decided.

## The new session's checks (D5, task 4.2)

Second Lead session 72254d18-2eaa-43c1-b7d2-1568ade3a747, in `~/prj/tq`, 2026-12-07 from
09:00Z. The handoff first named the session 6a720a90 by mistake (a session of 2026-12-05);
the transcripts show 25efd267 ran the change (07:50Z to 09:00Z, all six of its agent runs).

- `git remote -v`: `origin` is `git@github.com:ashapochka/tq.git` (fetch and push).
- The full gate command in `~/prj/tq`: the first run had 6 of 7 gates and 5540 passed, 1
  failed. The handoff itself wrote the product's version literally, which
  `test_the_version_is_written_literally_in_no_other_file` refuses. The Lead reworded that
  line, and the run under Gates below passes.
- `agent_costs.py harvest`, then `report --change publish-on-github`: the first session's 6
  runs ($1.50), read from the moved history folder.
- `XDG_DATA_HOME=<throwaway> tq --version` prints the version from `pyproject.toml`. The
  command is the `uv tool` editable install from `/home/asher/prj/tq`.
- The auto-memory index `MEMORY.md` is present under `~/.claude/projects/-home-asher-prj-tq/`
  and loaded at the start of this session. The old project folder is gone.

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.63ms
ok    ruff check              0.2s  All checks passed!
ok    ruff format --check     0.2s  913 files already formatted
ok    mypy                    0.5s  Success: no issues found in 151 source files
ok    pytest --cov           64.9s  5541 passed in 63.46s (0:01:03) | TOTAL 6885 0 1760 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

Earlier runs. First session: verify (round 1), plain gate: 7 of 7, 5522 passed, 100% branch
coverage, `openspec validate` 16 passed, architecture candidates: no TRIGGER (a first verify
run failed 3 record checks: the plan's status form `in progress (date)`, RK-41 linking a risk,
`qa/areas.json` missing `LICENSE`; the Lead fixed them before the run above). Fixes: 7 of 7,
5536 passed; QA pack 211 of 211 passed in 130 s; defect check 0 open. Final before commit:
7 of 7, 5541 passed, 100% branch coverage. The clean clone's run: 7 of 7, 5522 passed, 100%
branch coverage. Second session, first run: 6 of 7, 5540 passed, 1 failed (the version written
literally in the handoff); fixed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | claude-opus-5-5 / high | 5 minor | 5 | 0 | 0 | 0 |
| ux-reviewer | claude-opus-5-5 / medium | 2 minor | 2 | 0 | 0 | 0 |

No architecture review (no TRIGGER), no QA pass of its own (no product behavior changes; the
fixes task ran the QA pack), no prompt audit (no instruction file changed).

## Findings

- code-reviewer R1 F-01 security, minor, auto-fixed: RK-41 claimed the no-secrets test caught
  more than the Telegram token; `tests/shared/unit/test_no_secrets.py` extended to D1's
  patterns (task 2.2, test engineer), six drop-a-pattern mutations each killed by its sample.
- code-reviewer R1 F-02 security, minor, auto-fixed: RK-41 said the review reads every diff;
  reworded (the Lead's direct commits rely on the test).
- code-reviewer R1 F-03 rule-violation, minor, auto-fixed: the plan's header and change log.
- ux-reviewer F-01 consistency, minor, auto-fixed: README's reinstall advice covered only a
  checkout.
- ux-reviewer F-02 discoverability, minor, auto-fixed: the install paragraph links uv and names
  `tq --version` and the update.
- code-reviewer R2 F-01 test-weakness, minor, auto-fixed: near misses one short of each length
  limit and `12:short` (test engineer); four mutations (`{5,35}`, `{25,}`, `{15,}`,
  `{12,16}`) each killed.
- code-reviewer R2 F-02 docs-sync, minor, auto-fixed: design's package tree, test strategy and
  pattern notes, the tasks header.
- code-reviewer R2 seen in passing, auto-fixed: README install commands split across lines;
  each is now a code block of its own.
- Process, minor, fixed by the Lead in the second session: the handoff named the wrong
  first-session ID (6a720a90, a session of 2026-12-05); corrected to 25efd267 from the
  transcripts.
- Process, minor, fixed by the Lead in the second session: the handoff wrote the product's
  version literally, which failed `test_the_version_is_written_literally_in_no_other_file` in
  the second session's first gate run; reworded.
- Process: the watchdog ran for each unattended stretch of both sessions; no notice failed.
- Reinstalls: none by a devops run (no devops run; the editable reinstall of D4 was the user's,
  and the git installs of D1 went to throwaway tool folders).

## Maker edits to watched paths

None (the `report` task's two watched-paths steps printed nothing).

## Decisions for you

- Pushing the CLOSE commits (the archive, the records and this report) waits for your
  request, as design D3 says. I recommend saying "push" with "accept", because otherwise
  the public repository shows the change as still open until the next push.

No ADR and no risk register entry is proposed (RK-41 was added and committed in part 1).

## Team cost

G1 2026-12-07T08:43Z. Base 2139613 (the commit before the change). Part 1 commit
24e71916b656f65199a5539c0181b4c411d915c5, pushed as the first push of
https://github.com/ashapochka/tq. Lead sessions: 25efd267-99c6-4af3-9d86-413c0be12cff (first,
`~/prj/openspectest`) and 72254d18-2eaa-43c1-b7d2-1568ade3a747 (second, `~/prj/tq`).

Agent cost, change publish-on-github (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 632,087 | 0.90 | 0.45 |
| drafter | claude-sonnet-5-5 | medium | 1 | 227,095 | 0.25 | 0.25 |
| test-engineer | claude-sonnet-5-5 | low | 2 | 162,268 | 0.17 | 0.08 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 94,939 | 0.17 | 0.17 |

Total 1.50 over 6 runs

Agent cost, run 72254d18-2eaa-43c1-b7d2-1568ade3a747, the second Lead session (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 2,240,340 | 1.13 | 1.13 |

Total 1.13 over 1 runs. First call: 34,775 tokens of context.

Agent cost, run 25efd267-99c6-4af3-9d86-413c0be12cff, the first Lead session (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 12,394,654 | 4.80 | 4.80 |

Total 4.80 over 1 runs. First call: 45,837 tokens of context.

change KPIs:

- Turnaround: 25 min from G1, estimate 40-90: met
- Cost per change: $2.63 (agents $1.50, Lead session $1.13), estimate $10-20: met
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass
- QA engineer time: no QA engineer run
- Lead's share of cost: 43%: met (≤ 50%)
- Time-box overruns: 0%, 0 of 6 runs: met (≤ 10%)

Agent work, change publish-on-github (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-113 | code-reviewer | 2 | 0.90 | - | 5 (5 minor) | 0 |
| B-113 | drafter | 1 | 0.25 | - | - | 0 |
| B-113 | test-engineer | 2 | 0.17 | 2.2 | - | 0 |
| B-113 | ux-reviewer | 1 | 0.17 | - | 2 (2 minor) | 0 |

Total 1.50 over 6 runs. The footer counts no run without a record.

Correction: the printed cost and Lead share count only the second session. Over both sessions
the cost is $1.50 agents + $4.80 + $1.13 Lead = $7.43 up to the report, and the Lead's share is
80%: not met (≤ 50%). Its cause: the design gives every task group to the Lead except task 2.2
(the D1 check, the publication and the D5 checks across two sessions), and the change has no
maker. This session's drafter run (the draft of this report, about 30 s) came after the
harvest, so the tables leave it out; CLOSE's harvest adds it.

Estimate against the actuals (design.md, "## Estimate": medium, $10-20, 40-90 min from G1 to
G2): size medium, as estimated; cost $7.43 against $10-20, outside the range (below); time 25
min from G1 to the report against 40-90 min, outside the range (below). The cause: the rename
between the sessions took minutes and no QA pass ran.

## Tier changes

None.

Reply "accept", or say what to change.
