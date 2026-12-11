# Design: offload-light-lane-verify

## Context

- B-178 (retro R-11, 2026-12-09). Tooling (team core); no product behavior, no spec, no subject
  matter expert.
- The light lane skips PROPOSE, G1, QA and the cost harvest, and so VERIFY's phase file: the Lead
  ran the code reviewer's mutations and the fix rounds in its own context (the ledger shows no
  mutation-runner run for the three light-lane fixes of R-11).
- `verify.md`, the Mutations bullet, already says how a mutation run goes (one run, a
  general-purpose sonnet agent, a worktree), and its second-round rule proves a test fix in one
  mutation run. `offload-verify-checks` (B-161) built that run.
- No test pins a string of the light-lane paragraph (to be confirmed by the gates at VERIFY).

## Decisions

### D1 Mutations of the light lane run in a mutation run

The light-lane rule gains: the code reviewer's proposed mutations run in one mutation run as
VERIFY's Mutations bullet in `verify.md` says (a general-purpose sonnet agent in a worktree), not
in the Lead's own context; the Lead reads that bullet before the run. The test fixes made for
the findings are then proved, each by its finding's mutation, in one more such run after the
fixes, which is the red check of BUILD step 2 in place of the mutation step 2 has the Lead
run; the light lane keeps its one reviewer run, with no rerun (corrected during apply: the plan spoke of a
second round, which the light lane never has, and put both jobs in one run, though the
proofs can only follow the fixes).

### D2 The fixes go to the maker of their lane

The fixes go to the maker of their lane in one run per lane, with all the findings for that
lane in one brief, not as Lead edits: BUILD steps 1 and 4 for every run, step 2 for the test
engineer's (a fixed weak test named with `--passing`) and step 3 for the software or devops
engineer's (corrected during apply: the plan gave steps 1, 3 and 4 to every run, and step 3
does not fit the test engineer's). The Lead edits only what no maker may write (the guard
scripts, docs, skills), as the findings policy already says, through one `drafter` run when
there are more than two such fixes, as VERIFY does.

### D3 A small edit, stated once

The change is one or a few rules by `skill-authoring`: no evals; the prompt audit reads the edit
at VERIFY. The rule is stated once, in the light-lane paragraph, and points to `verify.md` for
the mutation run's steps, so the two do not drift.

## Interview

The run's first interview, 2026-12-11, for the run explain-numeric-date-refusal,
place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify and
raise-python-floor. The user's answers:

- Spending cap: none.
- Push each change as it closes: yes.
- B-196's example: the next 31 January, computed. The user chose it over an example made of a
  month name only, and over a fixed `2027-01-31`, which ages from February 2027.
- B-195's scenario states today's behavior (that change's own question; recorded here because
  the first interview asked it).

This change asked no question of its own.

## Test strategy

- No unit, behavior or end-to-end test: only skill text changes, and no test pins its wording.
- **Evals:** none (D3).
- **Gates:** `uv run python scripts/run_gates.py` (ruff `--no-cache`, mypy strict, 100% branch
  coverage of `src/` and `scripts/` unchanged, traceability, `openspec validate --all --strict`).
- **Checks of the text:** a `prompt-auditor` pass on the edit and a `code-reviewer` pass on the
  diff.
- **Package tree:** unchanged. **Abstractions:** none.

## Estimate

Size: small. Estimate: $4-8, 10-20 min from G1 to G2 (B-178's estimate). Comparables:
offload-verify-checks and add-root-cause-method (both in `docs/team/estimates.md`). Kind: team.

## Risks

None above low.
