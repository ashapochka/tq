# Acceptance: add-work-records

## Outcome

Every agent now ends its report with a three-line work record: the backlog items its run
served, the tasks it did, and the findings it raised. Harvest collects the records into
`docs/team/work-records.csv`, together with the files each run wrote, which it reads from
the run's own Write and Edit calls. `agent_costs.py work` shows, per backlog item and
agent, the runs, cost, tasks, findings raised and files written, filtered by `--change`,
`--since` or `--item`. G2 and the retro now include it.

`tq` is unchanged.

## Demo

This change's own runs, after the final harvest (the cost ledger, not the task database):

```
$ uv run python scripts/agent_costs.py work --change add-work-records
| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-30 | code-reviewer | 2 | 1.90 | - | 13 (2 major, 11 minor) | 0 |
| B-30 | general-purpose | 1 | 1.65 | 4.4 | 7 (4 major, 3 minor) | 0 |
| B-30 | qa-engineer | 1 | 0.21 | - | - | 1 |
| B-30 | software-engineer | 2 | 0.74 | - | 1 (1 major) | 7 |
| B-30 | test-engineer | 2 | 0.60 | - | - | 3 |
| no item | software-engineer | 3 | 0.85 | - | - | 8 |
| no item | test-engineer | 4 | 1.14 | - | - | 3 |

Total 7.09 over 15 runs; 7 runs without a record
```

The 7 runs without a record are this change's first BUILD runs, started before the
`work-record` skill existed; their files are still counted. Every run started after it
ended with a well-formed record (8 of 8).

## Gates

- `uv sync`: 22 packages, in sync
- `uv run ruff check --no-cache`: all checks passed
- `uv run ruff format --check --no-cache`: 299 files already formatted
- `uv run mypy`: no issues in 59 source files
- `uv run pytest --cov`: 1648 passed, 0 failed, 0 skipped; branch coverage 100.00%
- `uv run python scripts/check_traceability.py`: OK
- `openspec validate --all --strict`: 8 passed, 0 failed
- `qa_run.py --check-defects`: 4 open (D-04, D-05, D-06, D-10, all deferred to B-19), 0 blocking

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| test-engineer (4 groups, 2 fixes) | sonnet / medium | 9 spec-doubts (design gaps) | 9 (design settled) | 0 | 0 | 0 |
| software-engineer (3 groups, 2 fixes) | sonnet / medium, high for the review fixes | 1 test-dispute + 2 gaps | 3 | 0 | 0 | 0 |
| prompt audit (general-purpose, ADR-13) | opus / high | 7 (4 major) + 1 seen in passing | 8 | 0 | 0 | 0 |
| code-reviewer, first pass | opus / high | 10 (2 major) + 2 seen in passing | 11 | 0 | 0 | 1 |
| code-reviewer, fixes pass | opus / high | 3 minor + 1 seen in passing | 3 (F-12, F-13 at your G2 answer) | 1 (B-42) | 0 | 0 |
| qa-engineer | sonnet / high | 0 defects, 1 observation | 1 | 0 | 0 | 0 |

No architecture review: the structural trigger printed none. No UX review: the diff
touches no user-visible text path of `tq`.

## Findings

**Makers' doubts, all settled in the design (corrected during apply):** the `read_run` and
`runs` signatures; usage still counted for a bad block; `ItemGroup`'s fields; the
"no item" label; a malformed record yields empty lists; the `--records` option, the
header scope, empty cells, the footer and `--item`. The software engineer found one
untested rule (`--item` hiding a shared run's other items); a test was added, red under a
mutation. One test-dispute was accepted: a fixture seeded an empty `record`, which the
stored-form check rightly rejects.

**Prompt audit (all fixed):**
- F-01 (major): the skill was looser than the parser (a fence, a blank line or bold keys gave `malformed`). The skill is now exact, and the parser tolerates fences and blank lines.
- F-02 (major): `findings-format` and `work-record` both claimed the last place in a report. "Seen in passing" now comes before the record.
- F-03 (major): `/qa`, `/architect`, `/spec-review` and `/stack` never passed the backlog line. All four now do.
- F-04 (major): `F-01: major` parsed, then crashed `work`. Findings are now `<id> <blocker|major|minor>` or the record is malformed.
- F-05 to F-07 (minor): where the Lead takes the backlog IDs, acting on runs without a record at G2 and the retro, and `none` for reviews, audits and fixes.

**Code review, first pass:**
- F-01 (major): a hand-edited records file crashed `work`. Values are now checked on read, giving exit 3 and writing nothing.
- F-02 (major): backlog and task values were never validated (`B-30.`, `B-19 and B-31`). Both are now strict.
- F-03, F-04, F-05 (minor): three surviving mutations (`--since` boundary, `--item` substring, plural footer). Tests were added, and each mutation is now red.
- F-06 (minor): runs outside the roster always lack a record. The lifecycle now gives them the skill file, and such a gap counts as the Lead's finding.
- F-07, F-08, F-09 (minor): the "lines or blocks" message, `..` normalised in written paths, and keeping only the last report text.
- F-10 (minor): `/deliver`, the design and the tasks wording were brought in sync.
- Seen in passing: an unpriced cost now shows `-` as in `report`, and the CSV header error names the expected header. Both fixed.
- Dismissed: "over 1 runs". It is the wording the existing `report` prints, and changing one report alone would make them disagree.

**Code review, fixes pass:**
- F-11 (minor): the design's `ItemGroup` and task 2.2 were stale. Fixed (docs).
- F-12 (minor): a test named "zero cost" where the report shows `-`. Renamed, with the `unpriced` flag asserted for each case (fixed after G2, at your answer).
- F-13 (minor): a refused harvest was not checked for leaving the ledger unwritten. The assertion was added; moving the records read after the ledger write now turns both harvest cases red (fixed after G2, at your answer).
- Seen in passing: harvest can be left half done if the records write fails after the ledger write. This predates the change; backlog B-42.

**QA:** R-08, 56 scenarios: 52 passed, 4 known, 0 failed. `STRUCTURE.md` was mapped in `qa/areas.json`, so a change to it now runs only the smoke scenarios (3 passed).

**Process:** the work-record footer counts 7 runs without a record. All 7 are this change's BUILD runs started before the skill existed, so they are not an agent's finding. The two prompt-audit-fix runs were started by me.

**Size:** the review fixes pushed `scripts/team_lib/work.py` to its 200-line limit. It was split by job into `work.py` (155 lines), `work_parse.py` (the record grammar) and `work_report.py` (the report cells).

## Decisions for you

- **F-12 and F-13**: you answered "accept, fix F-12 and F-13 first"; both were fixed by one test-engineer run before archiving.
- **Backlog items added during this change, at your request:** B-39 (turn-around), B-40 (one place for the repository structure) and B-41 (diff-first reviews). Also B-42, from the review. None needs a decision now.

## Team cost

```
Agent cost, change add-work-records (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,520,418 | 1.90 | 0.95 |
| general-purpose | claude-opus-5-5 | high | 1 | 2,612,278 | 1.65 | 1.65 |
| qa-engineer | claude-sonnet-5-5 | high | 1 | 411,677 | 0.21 | 0.21 |
| software-engineer | claude-sonnet-5-5 | high | 1 | 1,315,761 | 0.58 | 0.58 |
| software-engineer | claude-sonnet-5-5 | medium | 4 | 2,194,830 | 1.00 | 0.25 |
| test-engineer | claude-sonnet-5-5 | medium | 6 | 3,329,731 | 1.75 | 0.29 |

Total 7.09 over 15 runs
```

Lead, this session (`report --run 66989a49-557b-4d08-bd1f-479aae8f53c4`; a session total
that also covers the backlog review before the change): 9.37. Agents and Lead together:
16.46, of which the Lead is 57%, down from 83% at R-01. The `work --change` table is under
Demo.

## Tier changes

None. The software engineer ran once at high effort, a per-spawn raise the roster allows
for a complex task group: the review fixes, which also forced a module split.

Reply "accept", or say what to change.
