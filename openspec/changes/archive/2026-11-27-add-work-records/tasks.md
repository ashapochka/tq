# Tasks

Backlog item for every task group: B-30. The test engineer writes the tests, the
software engineer the scripts; the Lead writes the skill, the agent files and the docs.

## 1. Transcripts: final report and files written

- [x] 1.1 Tests in `tests/unit/test_agent_costs.py` (test engineer): `read_run` returns the last `SubagentHandback` message as `report`; falls back to the last assistant text; `""` with neither; `files` lists Write, Edit and NotebookEdit paths relative to the repository, deduplicated and sorted, and leaves out paths outside it; a malformed tool block is skipped and counted. See them fail (no such fields). Run: `uv run pytest tests/unit/test_agent_costs.py`.
- [x] 1.2 Extend `scripts/team_lib/transcripts.py` (software engineer). Makes 1.1 pass at 100% branch coverage. Run: `uv run pytest --cov tests/unit/test_agent_costs.py` and `uv run mypy`.

## 2. Work records: parsing, rows and the shared CSV helper

- [x] 2.1 Tests in `tests/unit/test_work_records.py` (test engineer): `parse_record` (well-formed, missing, malformed: missing line, unknown key, block not last; `none` values); `row_for`; `merge`; `read_records` and `write_records` (missing file, wrong header, short row); `by_item` (grouping, a run in two items counted once in the total, runs without an item under "no item"). See them fail (no module). Run: `uv run pytest tests/unit/test_work_records.py`.
- [x] 2.2 Write `scripts/team_lib/csvfile.py` and `scripts/team_lib/work.py` (corrected during apply: the record grammar and the report cells moved to `work_parse.py` and `work_report.py` after the code review, to stay under 200 lines), and move `ledger.py`'s CSV reading and writing onto `csvfile` (software engineer). Makes 2.1 pass and keeps the ledger tests green. Run: `uv run pytest --cov tests/unit/test_work_records.py tests/unit/test_agent_costs.py` and `uv run mypy`.

## 3. Harvest and the `work` report

- [x] 3.1 Tests in `tests/unit/test_agent_costs.py` (test engineer): harvest writes `work-records.csv` beside the ledger, one row per subagent run and none for Lead sessions; a second harvest replaces a run's row and keeps rows whose transcript is gone; `work` prints the table and total of the design, honours `--change`, `--since` and `--item`, and exits 3 on an unreadable records file. See them fail. Run: `uv run pytest tests/unit/test_agent_costs.py`.
- [x] 3.2 Extend `scripts/agent_costs.py` (software engineer), under 200 lines. Makes 3.1 pass. Run: `uv run pytest --cov tests/unit/test_agent_costs.py` and `uv run mypy`.

## 4. Skill, agents, lifecycle and docs

- [x] 4.1 Test in `tests/unit/test_team_docs.py` (test engineer): every agent's `skills:` includes `work-record`, and the roster Skills table lists it for every agent. See it fail. Run: `uv run pytest tests/unit/test_team_docs.py`.
- [x] 4.2 Write `.claude/skills/work-record/SKILL.md`; add the skill and the closing line to all eight agent files; update the roster Skills table (Lead). Makes 4.1 pass. Run: `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py`.
- [x] 4.3 Update `change-lifecycle` (starting agents, G2 Team cost, retro step 2), `STRUCTURE.md`, `docs/team/profile.md` (Scripts) and the docstring of `agent_costs.py` usage (Lead; the docstring by the software engineer if it is out of the Lead's lane). Run: `uv run pytest tests/unit/test_structure_map.py tests/unit/test_team_profile.py`.
- [x] 4.4 Prompt audit (ADR-13, ADR-17) on the new skill, the eight agent files and the lifecycle edits; apply the fixes, rerun the team tests and every gate in `CLAUDE.md`.

## 5. Verify

- [x] 5.1 Harvest for real and run `work --change add-work-records`: the BUILD runs of this change show under B-30 with their tasks, findings and files. Record the output for G2.
- [x] 5.2 Code review on the diff (`code-reviewer`), triage, and the proposed mutations.
- [x] 5.3 `/architect review add-work-records`, which stops by itself when nothing structural changed, and its report if it ran.
- [x] 5.4 `/qa add-work-records`: scripted pass and an exact report. `tq` is unchanged.
- [x] 5.5 Write `acceptance.md`.
