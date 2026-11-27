# Acceptance: add-repository-map

## Outcome

- **`STRUCTURE.md` in the repository root maps the whole repository.**
  - It covers every top-level entry, and every entry one level down in `.claude/`, `docs/`, `openspec/`, `qa/`, `scripts/`, `src/` and `tests/`. For each it says what the entry holds.
  - A "Kinds of record" table gives, for each record (behavior, changes, decisions, backlog, defects, QA runs, cost ledger, retros, tiers, conventions, real data), its source-of-truth file and who writes it.
  - A new session, a person or an agent can find anything without searching (B-33).
- **`tests/unit/test_structure_map.py` keeps the map complete and true.** It fails when:
  - a tracked or new, not ignored entry at those two levels is not described;
  - any path the map names does not exist. That covers bullets, prose and table cells alike.
- **Pointers.** `CLAUDE.md`, `README.md` and `docs/team/profile.md` point at the map.
- **One fix to an earlier change.** The add-builder-agents archive's acceptance report had a malformed `## Demo` heading. Its format check only runs on archived changes, so it first failed here.
- `tq` is unchanged.

## Demo

This was the first BUILD with the real builder agents (ADR-19).

```
fingerprint (everything outside tests/) -> test-engineer writes test_structure_map.py
fingerprint check (fresh listing): unchanged
red: FileNotFoundError: .../STRUCTURE.md            <- right reason, confirmed by the Lead
Lead writes STRUCTURE.md (docs: neither maker's lane) -> 9 passed
review F-01/F-02 -> test-engineer, again fenced and fingerprinted -> 13 passed
review N-01      -> test-engineer -> 14 passed; dropping the rule's "." half is caught
```

The test engineer raised one `spec-doubt` instead of weakening the test: under the new path rule, 23 values in the map were not root paths. The map was corrected, and the rule stayed.

## Gates

- `ruff check` and `ruff format --check` (`--no-cache`): clean.
- `mypy`: no issues in 55 source files.
- `pytest --cov`: **1550 passed**, 0 failed; branch coverage **100.00%**.
- `check_traceability.py`: OK. `openspec validate --all --strict`: 8 passed.
- Architecture: no structural trigger.
- QA (R-07): the whole pack ran (README changed). 56 scenarios, 52 passed, 4 known, 0 failed; defects 4 open, 0 blocking.
- Mutations: 3, all caught after the fixes:
  - a ghost path in the table survived before F-01;
  - an undescribed new folder survived before F-02;
  - dropping the "." half of the path rule (N-01) is now caught.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| test-engineer (3 runs) | sonnet / medium | 1 spec-doubt | 1 (map corrected) | 0 | 0 | 0 |
| ux-reviewer | opus / medium | 4 minor | 4 | 0 | 0 | 0 |
| code-reviewer, first pass | opus / high | 6 (2 major) + 1 seen in passing | 6 | 0 | 0 | 1 |
| code-reviewer, fixes pass | opus / high | 4 new minor | 4 | 0 | 0 | 0 |
| qa-engineer | sonnet / high | 0 | 0 | 0 | 0 | 0 |

## Findings

**UX reviewer, all fixed:**
- F-01: the map claimed a rule that B-36 has not delivered yet.
- F-02: `docs/` did not name its two parts.
- F-03: the map's own entry was in the wrong section.
- F-04: "the Lead" was not defined.

**Code review, first pass:**
- F-01 (major): only the first path of a bullet was checked. Fixed by the test engineer.
- F-02 (major): only committed files were listed, so a change could add an undescribed folder and pass its own gates. Fixed by the test engineer.
- F-03: archives before the lifecycle have no acceptance report. Fixed in the map.
- F-04: the same claim as the UX reviewer's F-01. Fixed.
- F-05: the archive fix was unrecorded. Now in tasks 2.3.
- F-06: design wording. Fixed.
- **Dismissed** (seen in passing): "`CLAUDE.md` still says 90%". It already says 100%.

**Code review, fixes pass, all fixed:**
- N-01: a sample test for a top-level file named in prose. The test engineer wrote it, and the mutation confirms it.
- N-02: profile wrapping.
- N-03: `__pycache__` rendered as bold text without backticks.
- N-04: design wording.

## Decisions for you

None. B-33 asked for this change. B-36's trigger ("with B-33") fires with this change, so B-36 is due next by its trigger, alongside B-30, which you chose at G1.

## Team cost

API list-price equivalents, from `agent_costs.py report --change add-repository-map`:

| Agent | Model | Effort | Runs | Cost |
|---|---|---|---|---|
| code-reviewer (2 passes) | opus | high | 2 | 1.11 |
| test-engineer | sonnet | medium | 3 | 0.43 |
| ux-reviewer | opus | medium | 1 | 0.28 |
| qa-engineer | sonnet | high | 1 | 0.13 |
| **Agents** | | | 7 | **1.95** |

**Lead:** this session's opus part was 55.40 at the last report and is 61.18 now, so about 5.80. That covers closing Stage 3 and this change. The builders did all the test work for 0.43 across three runs.

## Tier changes

None.

Reply "accept", or say what to change.
