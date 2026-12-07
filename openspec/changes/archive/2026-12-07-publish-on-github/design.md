# Design

## Interview (2026-12-07)

- Visibility? The user: public.
- License? The user: MIT.
- Order? The user: push first, then rename. The user runs the folder rename from a shell outside
  Claude Code, since the Lead session runs inside the folder.
- Old personal paths? Nine tracked files (old spec-review reports, two archived acceptance
  reports, `records/team/test-times.csv`) name `/home/asher/prj/openspectest`. The user: publish
  as is, history unchanged (a username and a folder name are no secret; rewriting 177 commits is
  risky).
- CI (GitHub Actions running the gates)? The user: not now; it is backlog item B-142.
- Repository description? The user: "A minimalist command-line task tracker (Python, SQLite),
  built by a Claude Code agent team through OpenSpec".

## Context

- `gh` is logged in as `ashapochka` (protocol ssh); the name `ashapochka/tq` is free; the
  repository has no remote.
- All 177 commits use the author `ashapochka <535904+ashapochka@users.noreply.github.com>`; no
  tracked file holds the user's email.
- No `LICENSE` file; `pyproject.toml` has no license field.
- `.gitignore` already covers `*.db`, `.env`, `.claude/settings.local.json`, `.codegraph/` and
  `.venv/`.
- `scripts/team/team_lib/transcripts.py` derives the Claude project folder from the repository's
  path; that folder holds the session transcripts (the cost ledger's source) and the auto-memory.
- The `tq` command is a uv tool installed editable from `/home/asher/prj/openspectest`; the
  `.venv` scripts carry the old absolute path; the `.codegraph/` index is per machine.

## Decisions

### D1 The pre-publication check (the Lead, commands, no new script)

No new script: the product comes first and harness work stays small (L-46). Over the working
tree and the whole history (`git log -p --all`; `git log --all --format` for the metadata):

- Secret patterns: GitHub tokens `gh[pousr]_[A-Za-z0-9]{30,}`, Anthropic and OpenAI-style keys
  `\bsk-(ant-)?[A-Za-z0-9_-]{20,}` (a bare `sk-` matches words such as `task-`), a Telegram bot
  token `[0-9]{8,10}:[A-Za-z0-9_-]{35}`, healthchecks ping URLs `hc-ping.com/`,
  `BEGIN .*PRIVATE KEY`, AWS `AKIA[0-9A-Z]{16}`. A match that is a test sample or a pattern
  (such as `tests/shared/unit/test_no_secrets.py`'s) is recorded as such, not as a finding.
- Files ever tracked: any `*.db`, `*.sqlite`, `notifier.toml`, `.env` or `settings.local.json`
  (`git log --all --name-only`).
- The user's non-noreply email anywhere in the files or the metadata.
- A clean clone of HEAD into the scratchpad passes the full gate command
  (`uv run python scripts/run_gates.py`), so the published tree depends on no untracked file.

Each finding is recorded in `acceptance.md`. A real secret or real task data stops the change
and goes to the user (escalate).

### D2 The files (the Lead)

- `LICENSE`: the MIT license text, `Copyright (c) 2026 Andriy Shapochka` (the user's answer at G1).
- `README.md`, two additions:
  - After the opening paragraph (the one ending "`tq` needs Python 3.11 or newer."), a new
    paragraph, exactly:
    `Install from GitHub with `uv tool install git+https://github.com/ashapochka/tq`, or from a
    checkout with `uv tool install .`.`
  - A new last section, after "Architecture", exactly: `## License` and below it
    `MIT, see [LICENSE](LICENSE).`
- `STRUCTURE.md`: under "Configuration", beside `.gitignore`, the entry
  `- `LICENSE`: the MIT license text.` (no key).
- `pyproject.toml` is not changed (proposal, Assumptions).

### D3 The publication (the Lead, outward; each step on the user's go-ahead at that time)

1. Commit the change's work, on the user's request (CLOSE step 2 allows an earlier commit).
2. `gh repo create ashapochka/tq --public --description "A minimalist command-line task tracker
   (Python, SQLite), built by a Claude Code agent team through OpenSpec" --source . --remote
   origin --push`.
3. `gh repo view ashapochka/tq --json visibility,licenseInfo,defaultBranchRef` shows public, MIT
   and `main`.

### D4 The rename (the user, from a shell outside Claude Code, after the Lead session ends)

Exactly these commands, in this order:

```
mv ~/prj/openspectest ~/prj/tq
mv ~/.claude/projects/-home-asher-prj-openspectest ~/.claude/projects/-home-asher-prj-tq
cd ~/prj/tq && rm -rf .venv && uv sync
uv tool install --reinstall --editable .
codegraph index .
claude
```

The old `~/.claude.json` project entry stays and is harmless; `.claude/settings.local.json`
moves with the folder.

### D5 The checks in the new session (the Lead)

- `git remote -v` names `origin`.
- The full gate command passes in `~/prj/tq`.
- `uv run python scripts/team/agent_costs.py report --change publish-on-github` finds the first
  session's runs (the history moved).
- `XDG_DATA_HOME=$(mktemp -d) tq --version` runs the reinstalled command.
- The auto-memory index loads (`MEMORY.md` is present under the new project folder).

## Package tree

No product code changes. New: `LICENSE`. Changed: `README.md`, `STRUCTURE.md`,
`tests/shared/unit/test_no_secrets.py` (task 2.2, corrected during apply). New abstractions:
none.

## Test strategy

- **Unit, behavior, end-to-end:** none new; no product behavior changes and no product code
  is added.
- **Shared (real repository):** the existing `tests/shared/unit/test_structure_map_shared.py`
  fails while `LICENSE` has no map entry (group 1's red) and passes with the entry;
  `tests/shared/unit/test_no_secrets.py` checks every tracked file for D1's secret patterns
  (task 2.2, corrected during apply), each pattern proved by a mutation that drops it.
- **The check (D1) and the new session's checks (D5):** commands, with their results in
  `acceptance.md`.
- **Lint and types:** unchanged (ruff `--no-cache`, mypy strict over `src/` and `scripts/`, the
  100% branch coverage floor of `src/` and `scripts/` in the full gate).
- **QA:** none; no product behavior changes (VERIFY's reason).

## Reviews at VERIFY

- The code-reviewer on the diff.
- No architecture review unless `scripts/architecture_candidates.py` prints `TRIGGER`.
- The UX reviewer on the README additions (README.md is a user-visible text path in the map).
- No prompt audit: the map gains one descriptive row with no key, and no agent, skill,
  command, project-instruction or convention file changes.

## Estimate

Medium, $10-20, 40-90 min from G1 to G2 (two sessions; the clean-clone gate run; the user's
rename in between). B-113's estimate was $8-18, 30-60 min.

## Risks

- (a) This change, low/high: a secret or real task data is pushed and cannot be taken back.
  Mitigation: D1 before the push; the push only on the user's go-ahead.
- (b) This change, low/medium: the rename loses the cost ledger's history or the memory.
  Mitigation: D4 moves the project folder; D5 checks that the report finds the first session.
- (c) Outlives the change: RK-41 in the register, low/high, which holds its statement and
  mitigation word for word (corrected during apply: the code review found the first wording
  claimed more protection than the repository had). In short: `.gitignore`, the notifier secret
  outside the repository, `tests/shared/unit/test_no_secrets.py` extended to D1's patterns
  (task 2.2), the code review of each change's diff, and every push on the user's request.

## Changes during apply

- Task 2.2 (the code review's F-01): `tests/shared/unit/test_no_secrets.py` checks every tracked
  file for D1's secret patterns, not only the Telegram bot token, so that the guard RK-41 relies
  on covers the credentials this team handles. The healthchecks.io pattern needs a UUID after
  `hc-ping.com/`, since ADR-27 and a test name the host with a placeholder.
- Two more patterns differ from D1's list, on purpose: the private key is
  `BEGIN [A-Z ]*PRIVATE KEY` (D1's `.*` would also match prose that names the words), and the
  Telegram bot token keeps ADR-27's shape with its look-behinds (`(?<!\d)(?<!sha)\d+:` and 35
  characters), which the guard used before and which skips `sha256:` digests in `uv.lock`.
