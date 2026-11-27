# Tasks

## 1. The completeness test (test engineer)

- [x] 1.1 Write `tests/unit/test_structure_map.py` as the design describes:
  - a pure checker over the map text, the tracked paths and the root, tested first on samples that break it (an undescribed top-level entry, an undescribed second-level entry in a container folder, a described path that does not exist, and a trailing slash on a folder);
  - then the repository test.

  The Lead confirms red: the map file does not exist yet. Run: `uv run pytest tests/unit/test_structure_map.py`.

## 2. The map and the pointers (Lead: docs)

- [x] 2.1 Write `STRUCTURE.md` as the design describes. Makes 1.1 pass. Run: `uv run pytest tests/unit/test_structure_map.py`.
- [x] 2.2 Add the pointer lines to `CLAUDE.md`, `README.md` and the profile header. Run every gate in `CLAUDE.md`.

## 2b. Added during apply

- [x] 2.3 Fix the add-builder-agents archive: its `acceptance.md` had `## Demo: the smoke run`, where the acceptance format requires `## Demo`. The format test checks only archived changes, so it first failed after that change was archived (commit fbb8bbd); found by this change's first full gate run.
- [x] 2.4 Code review F-01 and F-02, in the test engineer's lane: check every path the map names (table cells and bullet text too), and require new, not ignored files as well as tracked ones. Run: `uv run pytest tests/unit/test_structure_map.py`.

- [x] 2.5 Second code review N-01, in the test engineer's lane: a sample for a missing top-level file named in prose (a `.` but no `/`). Run: `uv run pytest tests/unit/test_structure_map.py`.

## 3. Verify

- [x] 3.1 Code review on the diff (`code-reviewer`), triage, and the proposed mutations.
- [x] 3.2 `/architect review add-repository-map`, which stops by itself when nothing structural changed.
- [x] 3.3 `/qa add-repository-map`: the scripted pass and an exact report. `tq` is unchanged.
- [x] 3.4 Write `acceptance.md`.
