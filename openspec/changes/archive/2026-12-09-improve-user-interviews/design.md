# Design: improve-user-interviews

## Context

- B-164. Tooling (team core); no product behavior, no spec, no subject matter expert
  (a tooling change skips it, `propose.md` step 2).
- Source: the user's words in B-164 (2026-12-08) and the interview below (2026-12-09).
- The question tool shows an option's description dim, and the team cannot set that colour.
  The user has an eye condition that makes dim text hard to read, so what decides must sit
  in the question and the option labels.
- One bullet in SKILL.md holds the rule; the three brief templates and the adoption bullet
  point at it. No script reads their wording.

## Decisions

### D1 Asking the user (`change-lifecycle` SKILL.md, "Starting a change")

A new last bullet, after the Notices bullet:

> Asking the user (L-71): brief the user in, so an answer needs neither their memory nor the
> dim text. Every question to the user, and every open question or decision in a brief (G1,
> G2, a grooming, an escalation), opens with its subject in one line: what the backlog item,
> risk, decision record, defect or finding it names by ID is about, and why it comes up now.
> Put what decides in the words that show in full colour, the question and the option labels:
> a label names its choice in at most five words, and an option's description, which shows
> dim, only adds detail. Give each option an example where one helps (an input, an output,
> how it would work), in the question text, not in the description. When an option needs more
> than its label and a one-line example, ask in plain chat text instead of the question tool:
> number the questions and their options (1a, 1b, 2a) and let the user answer by typing them
> (`1b, 2a`). When an answer opens a branch whose details now matter, ask about that branch
> in a follow-up round (`propose.md`, step 2).

Why here: the rule holds in every phase that asks the user (PROPOSE, G1, G2, grooming,
escalations), and SKILL.md holds the every-phase rules. The templates of D3 to D5 point at it
so a literal reader sees it where the brief is written.

### D2 The PROPOSE interview (`propose.md`, step 2)

Current sentence:

> Ask in short rounds (the question tool, two to four questions a round, each with your
> recommendation first), and let each round's answers shape the next, until the proposal can
> be written without guessing (L-26).

It becomes:

> Ask in short rounds (the question tool, two to four questions a round, each with your
> recommendation first, written as Asking the user says, `SKILL.md`, Starting a change), and
> let each round's answers shape the next: when an answer opens a branch whose details now
> matter, the next round asks about that branch, as in a decision tree, until the proposal
> can be written without guessing (L-26, L-71).

### D3 The G1 brief (`propose.md`, the brief template)

Current line:

> Open questions: <each with "I recommend ... because ...">

It becomes:

> Open questions: <each: its subject in one line (Asking the user), then "I recommend ...
> because ...">

### D4 The G2 report (`accept.md`, "Decisions for you")

Current start of the placeholder:

> <each with "I recommend ... because ...", or "None".

It becomes (the rest of the placeholder unchanged):

> <each: its subject in one line (Asking the user), then "I recommend ... because ...", or
> "None".

### D5 The grooming plan brief (`groom.md`, step 5)

Current Questions line:

> Questions: <each with "I recommend ... because ...", or "None"; after a retro, the
> `/skill-doctor` request (`team-retro`, step 5) may stand as a question of its own>

It becomes (the template's line wrapping kept aligned):

> Questions: <each: its subject in one line (Asking the user), then "I recommend ...
> because ...", or "None"; after a retro, the `/skill-doctor` request (`team-retro`, step 5)
> may stand as a question of its own>

### D6 Adoption (`team-adoption` SKILL.md, the bullet "Ask the user, in one short round")

Current first line:

> - Ask the user, in one short round, what the profile needs and the code cannot tell you:

It becomes:

> - Ask the user, in one short round, written as `change-lifecycle`'s Asking the user says
>   (`SKILL.md`, Starting a change), what the profile needs and the code cannot tell you:

D1, D2, D3, D4, D5 and D6 were corrected after the prompt audit (F-01 to F-05); the edited
files hold the final text. F-06 replaced the name of the user's eye condition with neutral
words in the new text (the repository is public).

### D7 The lesson (`docs/team/lessons.md`)

A new entry L-71, kind user-correction, from the user's words in B-164 (2026-12-08) and the
interview below, applied in the core files of D1 to D6. The Lead writes it.

## Interview

2026-12-09, one round, written in the new style as a live trial.

- Q1 Readability (multi-select). Options: "Key words in labels", "Ask in plain chat
  instead", "Help me pick a /theme". Answer: Key words in labels, and Ask in plain chat
  instead (not the theme help).
- Q2 Where longer examples go. Options: "Examples in question text", "Examples in grey
  text", "Short in label, full below". Answer: Examples in question text.

## Test strategy

- No unit, behavior or end-to-end test: only skill text changes, and no test pins its
  wording.
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100%
  branch coverage of `src/` and `scripts/` unchanged, traceability,
  `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass on the edits. No code: no `code-reviewer`
  run and no mutations. `/qa improve-user-interviews` runs the pack only (the product is
  unchanged).
- **Evals:** none; small edits (`skill-authoring`, Which files this covers).
- **Package tree:** unchanged.
- **Abstractions:** none new.

## Estimate

Size: small. Estimate: $5-10, 5-15 min from G1 to G2 (the plan's row, already corrected by
calibrate-estimates' factors). Comparable: tune-team-skills (three small skill edits).

## Risks

- Nothing above low. One low risk for this change: the rule adds about 190 words to
  SKILL.md, which a compaction must keep. Likelihood low, impact low; mitigation: one bullet
  only, details in the templates.
