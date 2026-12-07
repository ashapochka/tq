# Tasks

Backlog items: B-113. No maker; the Lead does every group except task 2.2 (the test engineer,
added during apply); group 4's second half runs in a new Lead session started in
`~/prj/tq`.

Order: group 1 adds the files; group 2 checks what will be published; group 3 publishes; group 4
renames and checks the result. The change spans two sessions: G1 to the push in this one, the
rename, its checks and G2 in the next.

## 1. The files (design D2)

- [x] 1.1 The Lead adds `LICENSE`, the two `README.md` additions and the `STRUCTURE.md` entry
  for `LICENSE`. Note the G1 time here when the user approves, so the next session can pass it to
  the `report` task as `--g1`: G1 at 2026-12-07T08:43Z.
  - Tests: `tests/shared/unit/test_structure_map_shared.py` (existing; red when `LICENSE` is
    added without its map entry).
  - Reuse: none.
  - Design: D2.
  - Signatures: none.
  - Run: `uv run pytest tests/shared/unit/test_structure_map_shared.py -q --tb=line -rf`.

## 2. The pre-publication check (design D1)

- [x] 2.1 The Lead runs the checks of D1 over the working tree and the history, then the full
  gate command in a clean clone of HEAD in the scratchpad; each finding goes to `acceptance.md`.
  A real secret or real task data stops the change (escalate to the user).
  - Tests: none (commands; results in `acceptance.md`).
  - Reuse: none.
  - Design: D1.
  - Signatures: none.
  - Run: `uv run python scripts/run_gates.py` in the clean clone.

- [x] 2.2 The test engineer extends `tests/shared/unit/test_no_secrets.py` to D1's patterns
  (added during apply from the code review's F-01; design "Changes during apply"). Its
  checker tests fail on the current checker; the repository-wide test passes by design (a
  boundary guard).
  - Tests: `tests/shared/unit/test_no_secrets.py`.
  - Reuse: `support.repo_files.tracked_files`, `support.team_files.ROOT`,
    `team_support.notifier_files.fake_token`.
  - Design: D1, "Changes during apply".
  - Signatures: `files_holding_a_secret(root: Path, names: list[str]) -> list[str]`.
  - Run: `uv run pytest tests/shared/unit/test_no_secrets.py -q --tb=line -rf --no-cov`.

## 3. The publication (design D3)

- [x] 3.1 The Lead commits the change's work on the user's request.
  - Tests: none.
  - Reuse: none.
  - Design: D3.
  - Signatures: none.
  - Run: `git status` and `git log -1`.
- [x] 3.2 The Lead runs `gh repo create` with the first push, on the user's go-ahead at that
  time, then checks the repository with `gh repo view`.
  - Tests: none.
  - Reuse: none.
  - Design: D3.
  - Signatures: none.
  - Run: `gh repo view ashapochka/tq --json visibility,licenseInfo,defaultBranchRef`.

## 4. The rename and the new session's checks (design D4, D5)

- [x] 4.1 The user runs the commands of D4 from a shell outside Claude Code and starts a new
  session in `~/prj/tq`.
  - Tests: none.
  - Reuse: none.
  - Design: D4.
  - Signatures: none.
  - Run: the commands listed in D4.
- [x] 4.2 The Lead runs the checks of D5 in the new session and records the results in
  `acceptance.md`.
  - Tests: none (the gate command is the check).
  - Reuse: none.
  - Design: D5.
  - Signatures: none.
  - Run: `git remote -v`, then `uv run python scripts/run_gates.py`, then
    `uv run python scripts/team/agent_costs.py report --change publish-on-github`, then
    `XDG_DATA_HOME=$(mktemp -d) tq --version`.
