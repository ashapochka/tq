# Tasks

Backlog items: B-121, B-133, B-138. Three test-engineer runs, in order: run A (group 1), run B
(task 2.1) and run C (tasks 2.2 and 3.1, merged: group 3's test needs none of group 2's code).
The devops engineer makes group 1 green; the Lead makes groups 2 and 3 green. The readers'
switch (2.2) belongs to group 2, because they read the profile's Paths, which group 2 removes.

## 1. The reader and the report task (design D3, D4)

- [x] 1.1 Run A: the test engineer writes the tests; the devops engineer (`tdd-red-green`) makes
  them green.
  - Tests: `tests/tooling/unit/team/test_repo_map.py` (new);
    `tests/tooling/unit/test_flow.py` (the `report` task's cases: key missing, key with no
    path, a tag that does not parse, a good map).
  - Reuse: the `report` cases and the `tmp_path` repositories of `test_flow.py`; the sample
    helpers of the other tests in `tests/tooling/unit/team/`. The test engineer names in its
    report the helpers it reused.
  - Design: D3, D4.
  - Signatures: `repo_map.MAP_PATH: Path`;
    `repo_map.map_keys(text: str) -> dict[str, tuple[str, ...]]`; the `flow.py report` messages
    and exit status 2 of D4; `flow_steps.watched_paths` removed.
  - Red: the new tests fail (no module, no message) before the code.
  - Code: `scripts/team_lib/repo_map.py` (new), `scripts/flow.py`, `scripts/flow_steps.py`.
  - Run: `uv run pytest tests/tooling/unit/team/test_repo_map.py tests/tooling/unit/test_flow.py
    -q --tb=line -rf`.

## 2. The map, the profile and their readers (design D1, D2, D5, D6, D7)

- [x] 2.1 Run B: the test engineer writes the map and profile checks of D7.
  - Tests: `tests/support/structure_checks.py` (the key-table, key and citation checks, calling
    `map_keys`); `tests/shared/unit/test_structure_map_shared.py` (FT-1, FT-2, the profile
    complete and true, the minimum watched set, the risk-register and estimates-record keys);
    `tests/support/profile_checks.py` (`sections` and `profile_problems` with the seven
    sections; `WATCHED_KEY` and `watched_paths` go); `tests/records/unit/test_team_profile.py`
    (the term, skill and findings checks and the profile-section samples);
    `tests/shared/unit/test_team_profile_shared.py` (deleted, its checks moved);
    `tests/records/unit/test_team_docs.py` (the project-instructions test moves out) and
    `tests/shared/unit/test_team_docs_shared.py` (new, with it).
  - Reuse: the checks of the files deleted or edited; `map_keys` from group 1.
  - Design: D2, D5, D6, D7.
  - Signatures: `structure_checks.key_table(text: str) -> dict[str, str]`;
    `structure_checks.key_problems(text: str, root: Path) -> list[str]`;
    `structure_checks.citation_problems(text: str, keys: set[str]) -> list[str]`;
    `profile_checks.sections`, `profile_checks.profile_problems` (kept).
  - Red: the real-repository checks fail on the current `STRUCTURE.md` (no `## Keys`, no tags),
    on the profile (it still has Paths) and on the core files (they cite the profile's Paths);
    the samples of the new checks fail before the checks exist.
  - Run: `uv run pytest tests/shared/unit/test_structure_map_shared.py
    tests/shared/unit/test_team_docs_shared.py tests/records/unit/test_team_profile.py
    tests/records/unit/test_team_docs.py -q --tb=line -rf`.
- [x] 2.2 Run C: the test engineer switches the readers to `map_keys`.
  - Tests: `tests/support/maker_checks.py`; `tests/shared/unit/test_maker_lanes_shared.py`;
    `tests/tooling/unit/test_maker_lanes.py`; `tests/shared/unit/test_lane_ops_shared.py`;
    `tests/shared/unit/test_flow_shared.py` (each reads keys with `map_keys` and compares
    sets, not order; `test_the_draft_guard_is_the_last_guard_script_in_the_profile` is
    dropped).
  - Reuse: `map_keys` from group 1.
  - Design: D7.
  - Signatures: none new.
  - Red: the shared readers fail on the current `STRUCTURE.md`, which has no key tags.
  - Run: `uv run pytest tests/shared/unit/test_maker_lanes_shared.py
    tests/tooling/unit/test_maker_lanes.py tests/shared/unit/test_lane_ops_shared.py
    tests/shared/unit/test_flow_shared.py -q --tb=line -rf`.
- [x] 2.3 The Lead makes 2.1 and 2.2 green: `STRUCTURE.md` (the `## Keys` table of D2, a key
  tag on each entry, sub-entries), `docs/team/profile.md` (D5), the 81 citations in 21 core
  files (D6) with one prompt audit over their diff, the Consequences lines of ADR-17, ADR-20
  and ADR-30 (D1), the guard docstrings of `scripts/guard_makers.py` and
  `scripts/guard_draft.py`, and RK-26's mitigation text.
  - Tests: those of 2.1 and 2.2.
  - Design: D1, D2, D5, D6.
  - Run: the commands of 2.1 and 2.2, then `uv run python scripts/run_gates.py --changed`.

## 3. The report names (design D8)

- [x] 3.1 Run C (merged with 2.2): the test engineer writes D8's cases.
  - Tests: `tests/records/unit/test_spec_review_records.py` (`REPORT_NAME` takes
    `(?:-r\d+)?`; the sample `2026-11-28-all-r2.md`; a sample that a scope ending in `-2` is
    accepted).
  - Reuse: the samples of `test_spec_review_records.py`.
  - Design: D8.
  - Signatures: none new.
  - Red: the report-name check of the real reports fails on the 9 numbered reports (`-2`,
    `-3`), and on the title of `2026-12-04-close-spec-review-findings-2.md`.
  - Run: `uv run pytest tests/records/unit/test_spec_review_records.py -q --tb=line -rf`.
- [x] 3.2 The Lead makes them green: renames the 9 numbered reports in
  `docs/reviews/spec-review/` with `git mv` (`-2` to `-r2`, `-3` to `-r3`), retitles
  `2026-12-04-close-spec-review-findings-2.md` with its real scope, and edits step 4 of
  `.claude/commands/spec-review.md`.
  - Tests: those of 3.1.
  - Design: D8.
  - Run: the command of 3.1, then `uv run python scripts/run_gates.py --changed`.
