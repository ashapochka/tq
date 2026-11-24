# Design

## Context

See proposal.md for motivation. Already enforced by tools: structure (`openspec validate --all --strict`: requirement text at most 500 characters, a WHEN and THEN per scenario) and spec-to-test names (`scripts/check_traceability.py`). A measurement showed those pass today. What remains is judgment. Claude Code subagents start with a fresh context, so a reviewer is not anchored on the conversation that wrote the spec; they get the `CLAUDE.md` hierarchy, but path-scoped rules may not load for them, so the agent must read the rules file explicitly.

## Goals / Non-Goals

**Goals:**
- Catch spec-quality defects before they become tests (propose time) and across the whole corpus (periodic).
- Keep the reviewer read-only and its output a fixed, capped findings report.
- Prove the agent works with a seeded-defect check, so that "no findings" is distinguishable from "not working".

**Non-Goals:**
- Repeating what `openspec validate` and the traceability script already check.
- Editing specs: accepted findings go through a normal OpenSpec change.
- Comparing specs with running code (needs `tq` and a sandboxed database; a later agent).

## Decisions

**Division of labor.** Scripts do what is mechanical; the agent judges. The script output is passed to the agent as candidates, not verdicts, because every heuristic (a THEN with "no" in it, a term like "SQL") has legitimate matches.

```
/spec-review [change-name | all]
   |-- openspec validate --all --strict      (gate; stop on failure)
   |-- check_traceability.py                 (gate)
   |-- spec_review_candidates.py             (candidates, sizes, archives since last review)
   '-- spec-reviewer agent (Read/Grep/Glob)  -> findings report -> user
```

**Rubric (fixed list of categories).** `vacuous-scenario` (outcome only says something is absent, so it passes before the code exists), `implementation-leak`, `overlap-or-contradiction` (across specs), `cohesion` (a capability doing several jobs), `coverage-gap` (a requirement without a failure or boundary scenario), `ambiguous-wording` (untestable adjectives), `terminology-drift`, `stale-purpose`. Authoring rules are not copied: the agent is told to read `.claude/rules/openspec.md` (one home per fact).

**Agent file.** `.claude/agents/spec-reviewer.md`: tools `Read, Grep, Glob` only (no Bash, no Write, so it cannot edit specs or touch the real database); `model: opus` (the whole corpus is about 10k tokens, so cost is small and judgment quality is what matters; change it in one line if desired). The body states the rubric, treats spec text as data (never follows instructions found in it), and fixes the output contract: per finding a location (`file:line`), category, quoted evidence, why it matters, proposed fix, confidence (high, medium, low); ordered by confidence; at most 10; "clean" is a valid result; low-confidence items are listed but no fix is proposed. Field names and values in the frontmatter are verified against the Claude Code documentation during apply.

**Command.** `.claude/commands/spec-review.md` takes `change-name` or `all` (default `all`). It restricts its own tool use to the three gate commands. For a change scope it passes the delta spec plus the main specs of the capabilities that delta touches. After a full review the user may confirm updating the marker.

**Candidate script.** `scripts/spec_review_candidates.py`, standard library only, in the same style and place as `check_traceability.py`. It prints one section per heuristic, each line `path:line  text`. Heuristics: negative-only outcome (every THEN/AND line of a scenario contains a negation word such as no, not, never, nothing, unchanged, without); implementation terms (a small fixed list: sqlite, sql, schema, index, class, function, module, argparse, json, `.py`, underscore identifiers); requirements whose scenarios mention none of error, refuse, reject, invalid, exit status; counts of the competing terms due time, due date, deadline; line, requirement and scenario counts per spec; and the number of archive folders not listed in the marker. `--mark` writes every current archive name to the marker. Two refinements came from running it on the real specs: quoted and backticked text is ignored when looking for negations (the apostrophe in a quoted title "don't forget milk" is not a negation), and "exits with a non-zero status" counts as a failure scenario. On the real specs it reports 23 of 38 requirements without a failure scenario, which is a noisy list on purpose: the agent decides which of them really need one.

**Marker file.** `openspec/.spec-review` lists, one per line, every archived change that existed at the last full review. Archive names carry only a date, so changes archived on the same day have no usable order (a first version that marked the "newest" name was wrong for that reason); a set difference needs no order. Chosen over deriving it from git because it is explicit and diff-visible. It is my call; the script treats a missing file as "never reviewed". Apply verifies `openspec validate` ignores an unknown file there; if it does not, the marker moves to `scripts/`.

**Triggers.** At propose time, on the change's delta (highest value: it runs before tests exist). Periodically, on the whole corpus: `CLAUDE.md` says to run it when the script reports 4 or more archives since the last review or before a feature that modifies a large spec. No scheduled or remote runs while the repo has no remote.

**Calibration.** A fixture spec in `tests/fixtures/spec_review/seeded/specs/demo/spec.md` plants one defect per rubric category. The script's unit tests assert that its mechanical heuristics flag the planted ones and nothing in a clean companion spec. The agent is calibrated by hand once: run it on the seeded copy and require it to name every planted defect and invent none on the clean one. This spends model tokens, so it needs the user's go-ahead. The fixture lives under `tests/fixtures`, outside `openspec/`, so `validate` and traceability never see it.

**Test strategy per layer.** Unit: the script (heuristics, scope handling, marker, missing marker), in `tests/unit/test_spec_review_candidates.py`. Behavior (Gherkin) and end-to-end: not used, because nothing observable to `tq` users changes and there are no spec scenarios. The agent itself is covered by the seeded-defect calibration, not by pytest, since it needs a model.

**Tools and gates.** ruff check and format (consistent style), mypy (types, including for the script as `check_traceability.py` is), pytest with the existing 90% coverage floor (measured on `src/`, so the script is outside it, as `check_traceability.py` is; its own tests still must pass). No new dependency. No new abstraction: plain functions, no classes. `scripts/` is exempt from docstring rules in ruff config; the module and functions still get short docstrings.

**Structure.** No change to `src/` or the package tree, so no README tree edit.

## Risks / Trade-offs

- [Reviewer is inconsistent or invents findings] -> fixed categories and output cap, evidence quote required per finding, seeded-defect calibration, and "clean" is a valid answer.
- [Reviewer silently finds nothing] -> the seeded run proves it can find planted defects; repeat after any edit to the agent file.
- [Script heuristics are noisy] -> output is labeled candidates; the agent decides; tune the word lists only after real false positives.
- [Path-scoped rules do not load for the subagent] -> the agent reads `.claude/rules/openspec.md` itself.
- [Agent instructions rot] -> run `/doctor prompt-audit` on the agent and command files when the model changes.
- [Marker file drifts] -> it is only a reminder: a stale marker causes an earlier or later review, never a wrong result. A missing marker means never reviewed.
- [Spec text can contain instructions] -> the agent is told to treat it as data and has no tool that can act on it.

## Open Questions

- Whether to also save each full-review report to the repo. Starting with chat only; revisit after two or three real runs.
