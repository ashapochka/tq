# Design

## Context

See proposal.md. Measured on 2026-11-27:
- **Tracked entries:** `git ls-files` lists 13 top-level entries (14 with `STRUCTURE.md`): `.claude`, `.gitignore`, `BACKLOG.md`, `CLAUDE.md`, `README.md`, `docs`, `openspec`, `pyproject.toml`, `qa`, `scripts`, `src`, `tests` and `uv.lock`.
- **The container folders** hold the records:
  - `.claude/` holds agents, commands, rules, `settings.json` and skills;
  - `docs/` holds `architecture` and `team`;
  - `openspec/` holds `.spec-review`, `changes`, `config.yaml` and `specs`;
  - `qa/` holds the QA files;
  - `scripts/` holds 11 entries;
  - `src/` holds `tq`;
  - `tests/` holds `conftest.py`, `e2e`, `features`, `fixtures`, `support` and `unit`.
- **Ignored, untracked folders** (`.venv`, caches, `.coverage`) are not part of the map. The map says so in one line.

## Goals / Non-Goals

**Goals:**
- One file answers "where is X kept, and which file is its truth", for every tracked entry down to the second level in the container folders.
- A test keeps it complete and true.

**Non-Goals:**
- Describing every file deeper down: the package tree stays in `README.md`, the paths the agents need stay in the profile, and the map points at both.
- Changing any folder.

## Decisions

**Format of `STRUCTURE.md`.**
- `##` sections by area: Product, Behavior and changes, Decisions, Planning, Quality, Team, Tooling, Configuration, and a closing line on ignored folders.
- Each described entry is a Markdown bullet that starts with its backticked path, folders with a trailing slash: ``- `docs/team/`: ...``. That makes it machine-readable.
- Each bullet says what the entry holds, and for records, which file is the source of truth and who writes it (the user, the Lead, an agent or a script).
- A short "Kinds of record" table maps each record to its file and its writer.

**Test (`tests/unit/test_structure_map.py`).**
- **Reading the map:** a path is described when a line starts with `` - `<path>` ``; a trailing slash is ignored when comparing.
- **Required entries:** every first path component of the files git lists as tracked or new and not ignored (`git ls-files -z --cached --others --exclude-standard`, corrected during apply after code review: tracked-only files let a change pass its own gates with an undescribed new folder), plus, for the container folders `.claude`, `docs`, `openspec`, `qa`, `scripts`, `src` and `tests`, every second component.
- **Problems reported:**
  - a required entry is not described;
  - a path the map names does not exist: every backticked value anywhere in the map that looks like a repository path (it contains `/` or `.` and no space, `<`, `*` or `~`), in bullets and table cells alike (corrected during apply after code review: only the first path of a bullet was checked).
- **Shape:** the checker is a pure function over the map text, the tracked paths and the root, tested first on samples that break it, then on the repository. The repository test reads the tracked and new, not ignored paths with `git ls-files --cached --others --exclude-standard` (corrected during apply).

**Pointers.**
- `CLAUDE.md`, the profile header and `README.md` (next to its package tree) each get one
  sentence naming `STRUCTURE.md` as the map of where everything lives (corrected during
  apply: the wording differs slightly per file).

**Test strategy.**
- Unit only: `tq` is unchanged, and the test runs on documentation.
- The gates are as ADR-18 sets them.

**Build (ADR-19).**
- Task 1: the test engineer writes the test, red because `STRUCTURE.md` does not exist. The Lead confirms red.
- Task 2: the Lead writes `STRUCTURE.md` and the pointers. Docs are outside both lanes, and for code in neither lane the Lead does the green steps.

## Risks / Trade-offs

- **The map can drift.** The test catches new and missing entries at the two levels it checks, but not a description that has become wrong. `docs-sync` and code review catch that.
- **The test depends on git.** The repository test calls `git ls-files`, and the project is always a git checkout. The sample tests need no git.
