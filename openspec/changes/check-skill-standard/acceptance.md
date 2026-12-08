# Acceptance: check-skill-standard

## Outcome
The gate now holds every skill, the core skills and the project's domain skills, to the
standard `skill-authoring` states: a name of lowercase letters, digits and single hyphens of
at most 64 characters; a description of at most 1,024 characters, with no XML tags, that says
when to use the skill; a body under 500 lines; reference files one level deep, each named in
`SKILL.md`, with a table of contents in one over 100 lines and none naming another. A skill
that breaks one fails `test_every_skill_meets_the_standard` with a line naming the skill and
the problem. `mutation-spot-check`'s description now says when to use it. `prompt-audit`
audits these points on every skill edit, and the prompt auditor's agent body points to that
category instead of restating it. `tq` is unchanged.

## Demo
No product demo: a tooling change. The check at work, from BUILD's red run (2026-12-08,
about 14:58Z, before the description fix), on the real skills:

```
$ uv run pytest tests/records/unit/test_team_profile.py::test_every_skill_meets_the_standard -q --tb=short
E   AssertionError: assert ['mutation-sp...se the skill'] == []
E     Left contains one more item: 'mutation-spot-check: description does not say when to use the skill'
```

After the fix: `tests/records/unit/test_team_profile.py` 55 passed; the full gate 5952 passed.

## Gates
- `uv sync`: ok (checked 66 packages)
- `uv run ruff check --no-cache`: All checks passed
- `uv run ruff format --check --no-cache`: 991 files already formatted
- `uv run mypy`: Success, no issues found in 159 source files
- `uv run pytest --cov --numprocesses=auto --dist=loadfile`: 5952 passed in 31.82s; coverage 100% (7628 statements, 2020 branches, 0 missed)
- `uv run python scripts/check_traceability.py`: Traceability OK, every checked spec scenario has a Gherkin scenario
- `openspec validate --all --strict`: 16 passed, 0 failed (16 items)
- Gate command: 7 of 7 gates passed
- QA: scripted pass 3 of 3 (smoke); qa-end pack 218 scenarios: 218 passed, 0 known, 0 failed, 0 fixed?; defect check 0 open, 0 blocking; fixes task: gates 7 of 7, pack 218 of 218, 0 open

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 9 (9 minor) | 9 | 0 | 0 | 3 (side notes) |
| prompt-auditor (2 runs) | opus / high | 4 (4 minor) | 4 | 0 | 0 | 0 |
| qa-engineer (1 run) | haiku / high | 0 | - | - | - | - |

## Findings
Lead's own check before review:
- Loose table-of-contents check ("contents" anywhere), substring second-level match, untested limits: sent back to the test engineer (BUILD step 5); fixed in run 2; three mutations (20-line window, >= 1024, substring) each caught.

Code-reviewer, round 1 (all minor, all auto-fixed):
- F-01 test-weakness minor: name limits untested (mutations `> 65` and `[a-z0-9-]+` survived); auto-fixed by the test engineer, both mutations now caught.
- F-02 test-weakness minor: XML regex narrowing untested (mutation `<[^>]*>` survived); auto-fixed, now caught.
- F-03 correctness minor: check 7 matched by substring; auto-fixed (`names_file`), the old form is now caught.
- F-04 readability minor: the domain name check sat in the standard loop; auto-fixed (its own test).
- F-05 simplification minor: a duplicated string; auto-fixed.
- F-06 error-path minor: a binary file broke the read; auto-fixed (`errors="replace"`).
- F-07 docs-sync minor: design D2 named two helpers; auto-fixed by the Lead (D2 corrected).
- Seen in passing: prompt-audit repeats what the test checks; dismissed, because B-147 asked for the points in prompt-audit.

Prompt-auditor, round 1 (all minor, all auto-fixed):
- F-01 duplicate-drift minor: the agent body restated an older scope; auto-fixed by the Lead (the agent body points to the category).
- F-02 ambiguous-instruction minor: the frontmatter list dropped "name = folder" and "no other field"; auto-fixed by the Lead.
- F-03 authoring-standard minor: the "when" of mutation-spot-check left out the Lead's own mutations; auto-fixed by the Lead.

Round 2:
- Prompt-auditor rerun, F-01 ambiguous-instruction minor: agent and command frontmatter dropped from the scope; auto-fixed by the Lead (prompt-audit and D4).
- Code-reviewer rerun, F-08 correctness minor: `names_file` right side; auto-fixed by the test engineer, proven by mutation.
- Code-reviewer rerun, F-09 readability minor: a literal U+FFFD; auto-fixed by the test engineer.
- Dismissed: the `./ref.md` link form, because the team names files in backticks and no skill uses links.
- Dismissed: the QA log wording, because it describes the baseline state and is in QA's lane.
- The three dismissed side notes (the round-1 note and the two above) were all the code reviewer's.

Watchdog: the watchdog ran for every unattended stretch (the G1 notice sent and stopped it; restarted at "apply"); no notice failed.

Process finding:
- F-P1 process minor: the first verify task run (15:05Z) was chained after other commands in one shell call, so the phase guard did not record it; a standalone rerun passed and released G2.

Reinstalls: none

## Maker edits to watched paths
Changed (`git diff --stat`): 1 file changed, 166 insertions(+).
- `tests/records/unit/test_team_profile.py` (166 lines added): tests of the skill standard, written by the test engineer in its lane.

New: none.

## Decisions for you
None. Every finding was minor and fixed; no ADR, no risk register entry.

## Team cost
Agent cost, change check-skill-standard (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 455,124 | 0.80 | 0.40 |
| drafter | claude-sonnet-5-5 | medium | 1 | 124,773 | 0.17 | 0.17 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 323,039 | 0.59 | 0.30 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 271,604 | 0.01 | 0.01 |
| test-engineer | claude-sonnet-5-5 | low | 4 | 808,755 | 0.57 | 0.14 |

Total 2.15 over 10 runs.

Lead session (run a8e011d7-aeec-49a0-98da-619dc7819126, a session total, not a per-change figure; first call: 46,182 tokens of context):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 10,879,232 | 4.69 | 4.69 |

Change KPIs, as printed:
```
KPIs of check-skill-standard (targets: docs/team/kpis.md)
- Turnaround: 14 min from G1, estimate 15-30: met
- Cost per change: $6.84 (agents $2.15, Lead session $4.69), estimate $3-6: not met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 69%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 10 runs: met (≤ 10%)
```

Cost per change, $6.84, not met: four test-engineer runs (the Lead's sendback of the loose contents check, then two review rounds of minor test-weakness fixes) and the Lead's session at 69%.

Lead's share of cost, 69%, not met: the same; the Lead ran every mutation check (4 rounds) and the triage in its own context.

Agent work per backlog item (`work --change`; the Lead's runs are not listed):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-147 | code-reviewer | 2 | 0.80 | - | 9 (9 minor) | 0 |
| B-147 | drafter | 1 | 0.17 | - | - | 3 |
| B-147 | prompt-auditor | 2 | 0.59 | - | 4 (4 minor) | 0 |
| B-147 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-147 | test-engineer | 4 | 0.57 | 1.1 | - | 8 |

Total 2.15 over 10 runs.

Estimate against the actuals (the design's estimate: small, $3-6, 15-30 min from G1 to G2):
- Size: small, inside.
- Cost: $6.84 against $3-6, above.
- Time: 14 min against 15-30, below.

## Tier changes
None.

Agent edits: `.claude/agents/prompt-auditor.md` was edited in this session (prompt audit
F-01); its edit takes effect from the next session (its rerun here ran the loaded text).

Reply "accept", or say what to change.
