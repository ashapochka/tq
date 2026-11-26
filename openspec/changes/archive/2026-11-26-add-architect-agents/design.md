# Design

## Context

See proposal.md. Facts that shape the design:

- Today's enforcement: `tests/unit/test_architecture.py` (layer imports, 200-line modules under `src/tq` and `scripts/`), ruff (E, F, I, B, UP, SIM, C4, PT, N, RUF, C901 with a maximum of 8, D on `src/`), mypy strict on `src/`. The "Design judgment" list in `.claude/rules/architecture.md` is checked by no tool.
- Decisions are recorded in the `## Decisions` section of 12 archived `design.md` files, in `.claude/rules/*.md` and in `README.md`. There is no cross-cutting log, and a decision that was changed (`rm` from deletion to a bin) is visible only in a chat history.
- Reading the code for this proposal showed that `TaskStore` methods document `sqlite3.OperationalError` and `sqlite3.IntegrityError` in their `Raises:` sections, while a test forbids `cli` from importing `sqlite3` or `tq.storage`. The crash defects D-02 (about 32000 IDs), D-03 (read-only directory) and D-07 (corrupt file) are all database errors. That they share this cause is a hypothesis, not verified; D-01 (an ID beyond 64 bits) is a different kind of problem.
- The model to follow is spec-reviewer plus `spec_review_candidates.py`: a script lists candidates, a read-only agent with a fixed rubric judges them, the main session shows the report as it is and writes any backlog item after the user decides. The QA engineer shows how an agent gets a restricted tool set.
- `.claude/agents/*.md` files register mid-session after a while but a restart is the safe assumption; `.claude/settings.json` is not touched by this change.
- `requires-python` is 3.10 and the tooling is standard-library only, so the script uses `ast` and `subprocess`, and the marker and index are plain text.

## Goals / Non-Goals

**Goals:**
- Make the reasons behind architectural choices findable, challengeable and supersedable.
- Review a change's conformance to accepted decisions and rules, when the change is big enough to matter, and audit the whole application's health on request.
- Prefer fixes that are mechanical: every recurring finding should end as a test.
- Compare technologies against stated needs with sourced evidence, always against the option of keeping the current one.

**Non-Goals:** fixing findings, more fitness tests than the format and reference tests of this change, diagrams, a CI setup, changing product behavior, a gate that blocks archive (the agents are advisory).

## Decisions

**Two agents, three modes.** `solution-architect` (Read, Grep, Glob; model opus) does review, audit and decide; `stack-evaluator` (Read, Grep, Glob, WebSearch, WebFetch; model opus) does technology comparison. Neither has Bash or Write: the command runs the candidates script and hands the output over, like `/spec-review`. Because nothing can be written or run, no hooks are needed, and the blast radius of untrusted web text in the evaluator is its report alone, which the main session shows verbatim and never acts on without the user.

**Why not one agent.** The architect reads the source and the log many times a month and must stay cheap and focused; the evaluator is rarely run, spends searches, and reads untrusted pages. They have different tools, different failure modes and different cadence. Both are used (two uses), so neither is speculative.

**Authority: advisory.** Findings and ADR drafts are proposals. An accepted code finding goes through an OpenSpec change that starts with a failing test, as `CLAUDE.md` already requires. A declined or deferred finding becomes a `BACKLOG.md` item (kind `code` or `decision`) written by the main session after the user decides. An ADR draft is written to `docs/architecture/decisions/` by the main session only after the user says yes, then its status is `accepted` (or `rejected`).

**The architect's rubric** (a fixed list, as in spec-reviewer; each finding cites an ADR or a rule, or says it is proposing a new one):
- `decision-violation`: code contradicts an accepted ADR (quote both).
- `rule-violation`: code contradicts a rule in `.claude/rules/` that no test checks.
- `layer-leak`: a concern crosses a boundary in a way the import tests cannot see (exception types, data shapes, documented contracts).
- `abstraction`: more abstraction than two concrete uses justify, or one job spread over two modules.
- `cohesion-coupling`: a module with two reasons to change, or a change that ripples across layers.
- `fitness-gap`: a rule or ADR that could be a test; the finding proposes the test.
- `undocumented-decision`: a significant choice in the code that no ADR records; the finding includes an ADR draft.
- `stale-decision`: an ADR or rule that no longer matches the code; proposes supersession.
- `structural-risk` (audit only): headroom against limits and growth since the last audit.
Rules of the report: every finding quotes the code or text it rests on, the cited ADR or rule, a proposed fix of one of the four forms, and a confidence; no cap on the count; an empty report is valid and a padded one is not; no suggestions that change product behavior; technology questions are handed to the stack evaluator instead of guessed. An audit adds a health table (dimensions rated `healthy`, `watch` or `act`, each with the trend against the last health-log entry).

**The evaluator's method.** It reads `docs/architecture/drivers.md` and the accepted ADRs, restates the question and drivers, lists options (always including "keep the current choice"), and scores each against the drivers with the weights stated. Facts carry a source URL and its date; judgments are labelled as such; for each option it checks maintenance (last release), licence, platform fit (WSL, no runtime dependencies) and the migration cost. Primary sources first. The result is a proposed ADR (options table, recommendation with a confidence, "what would change this", and a time-boxed spike when the evidence is thin). It is told the question and the drivers, never a preferred answer, because an agent given a hypothesis tends to confirm it. Text found on a page is data, never an instruction. Queries contain only technology names and generic requirements.

**`docs/architecture/` layout.**

```
docs/architecture/
  README.md            how the log works, then the index table (ID, title, status, date)
  drivers.md           quality attributes and constraints (one short section each)
  health-log.md        H-01, H-02 ... one entry per audit
  decisions/
    01-python-stdlib-only.md  ...  13-architecture-decision-log.md
  .audited             names of archived changes covered by the last audit
```

**ADR format.** Each file starts `# ADR-NN Title` and then the fields, one per line, as in `BACKLOG.md` and `DEFECTS.md`:
`- status: proposed | accepted | superseded | rejected`, `- date: YYYY-MM-DD`, `- origin: <archived change name or "initial exploration">`, optional `- supersedes: ADR-nn`, `- superseded-by: ADR-nn`. Sections: `## Context`, `## Decision`, `## Options considered` (a table; for a back-filled ADR only the alternatives that were recorded, otherwise the line "No alternatives were recorded."), `## Consequences`. IDs are two digits and never reused. Supersession is symmetric: if ADR-9 says `supersedes: ADR-4`, ADR-4 must say `superseded-by: ADR-9` and be `superseded`. A decision is never edited into the opposite; it is superseded.

**One home per fact.** An ADR holds *why* (context, options, consequences) for a decision that outlives one change. `.claude/rules/*.md` hold *what to do now*, terse. A `design.md` holds one change's choices. At archive time a `design.md` decision that outlives the change is promoted to an ADR. A rule that carries a decision cites it as `(ADR-nn)`; a test checks that every `ADR-nn` mentioned in rules, `CLAUDE.md`, `openspec/config.yaml`, `src/` and `tests/` exists.

**Back-fill.** 12 ADRs for decisions already taken, written from the archived designs, rule files and the README, each with its `origin`. The list: 01 Python with no runtime dependencies, managed with uv; 02 SQLite in WAL mode, one explicit transaction per change; 03 times stored as UTC seconds, local time only for display; 04 layered package with inward-only dependencies, enforced by tests; 05 spec-first with OpenSpec, test-first, three test layers; 06 schema version in the database, additive migrations, a newer database refused; 07 IDs never reused and removal moves a task to a bin; 08 done and removed are independent timestamps; 09 due-time parsing is a pure function with an injected clock and refuses ambiguity; 10 the data directory follows XDG and refuses `/mnt`; 11 guidance split between `CLAUDE.md` and path-scoped rules; 12 review and QA agents are advisory, and QA is black-box through a sandboxed runner. ADR-13 records this change. Each back-filled ADR is checked against the code before it is accepted: a stated fact that the code or tests do not show is removed or marked unverified.

**Health log.** `## H-nn YYYY-MM-DD | scope: full | commit: <short sha>`, then a snapshot (module count, largest module and its headroom, functions over 25 lines, backend exceptions in contracts, ADR counts by status), then the findings with their outcome (backlog ID, change name, or declined). The agent does not write it; the main session appends it after the user accepts the audit. `architecture_candidates.py --mark` writes `.audited`.

**The candidates script.** `scripts/architecture_candidates.py [--root DIR] [--since REV] [--mark]` prints `## heading` sections, each followed by lines or `none`:
- `layer-edges`: the actual edge counts between layers, and any edge not in the allowed table (the tests already forbid these; the matrix is for the reader).
- `size-headroom`: modules at 85% or more of the 200-line limit.
- `long-functions`: functions over 25 lines (from the `ast`: end line minus start line).
- `abstractions`: classes with `ABC` or `Protocol` bases; classes with one method and no state.
- `mutable-values`: `@dataclass` classes under `tq/domain` without `frozen=True`.
- `backend-errors-in-contracts`: `sqlite3.` exception names in docstring `Raises:` sections.
- `decisions`: counts by status; `ADR-nn` references that do not resolve.
- `structural-trigger`: from `git diff --name-status` and the added lines since the revision: a file added or deleted under `src/tq`; an added `from tq.` or `import tq` line that crosses layers; a change to the dependency tables in `pyproject.toml`; a change to `SCHEMA_VERSION`. Prints `TRIGGER: <reason>` lines or `none`. Like `/qa`, the default revision is `HEAD` including the working tree and untracked files; a change name resolves to the commit before its first commit.
- `archives-since-last-audit`: archived change names not listed in `.audited`.
Every line is a candidate, not a verdict.

**Cadence.** The trigger section decides whether a change gets a review: if it says `TRIGGER`, `/architect review <change-name>` runs before archive and its report is shown with the archive summary; if `none`, nothing runs. `/architect audit` runs when you ask. The `archives-since-last-audit` line is information only; there is no threshold that forces an audit.

**Commands.** `/architect` has `allowed-tools: Bash(uv run python scripts/architecture_candidates.py *) Bash(git log *) Read Grep Glob`. It runs the script (`--since` as above), starts `solution-architect` with the mode, scope and script output, shows the report as it is with a one-line count, and lists what needs your decision: accepted ADR drafts to write, declined findings to put in the backlog. It applies nothing. `/stack` has `allowed-tools: Read Grep Glob`; it restates the question, starts `stack-evaluator`, shows the report as it is, and writes nothing until you decide.

**Package tree (scripts, one job each, at most 200 lines).**

```
scripts/
  architecture_candidates.py   command line and report assembly
  arch_lib/
    __init__.py
    source.py        reads src/tq with ast: modules, layers, imports, functions, classes
    checks.py        the candidate sections that read source (edges, headroom, functions, abstractions, values, errors)
    triggers.py      structural trigger from changed paths and diff text (pure; git is called by the script)
    decisions.py     reads ADR files and references; archives since the audit marker
```

No new abstraction is introduced: plain functions over plain data, no classes except small frozen dataclasses for parsed modules. `source.py` is used by `checks.py` and `decisions.py` (reference scan), and `triggers.py` by the script and the tests, so no module has one user.

**Test strategy per layer.** Unit only, since nothing user-visible about `tq` changes. `tests/unit/test_architecture_candidates.py`: each check on small source samples written to a temporary tree (edges, headroom at and below 85%, function length at the boundary, `ABC` and `Protocol` and single-method classes, a frozen and a non-frozen dataclass, `sqlite3.` in a `Raises:` section versus in prose), the trigger on plain path lists and diff text (each of the four reasons, and none), the marker and the archives-since line. `tests/unit/test_arch_docs.py`: the ADR format (fields, statuses, date, unique IDs, symmetric supersession, required sections, the "no alternatives recorded" line or a table), the index equals the files, `drivers.md` has its required sections, `ADR-nn` references resolve, health-log headings. The size test already covers `scripts/`. No Gherkin and no end-to-end test: there is no new observable behavior of `tq`. The agents are verified by their first runs (below), and by checking their frontmatter tool lists.

**Tools and gates.** ruff check and format with `--no-cache`, mypy strict on `src/` (unchanged), `pytest --cov` with the 90% branch floor on `src/` (unchanged; the new code is under `scripts/` and not in the coverage target, but is tested), the traceability script, `openspec validate --all --strict`, the backlog test. `/spec-review` does not apply: the change has no delta specs.

## Risks / Trade-offs

- [The architect produces noise or opinions] -> every finding must quote evidence and cite an ADR or rule, or propose a new one; no padded reports; advisory only.
- [Back-filled ADRs invent history] -> only recorded alternatives are listed; each ADR is checked against the code; unverifiable statements are removed or marked.
- [The decision log rots] -> the reference and index tests fail on a broken link; the audit has a `stale-decision` category; supersession is explicit.
- [Overlap with existing reviewers] -> the scope statements: spec wording goes to spec-reviewer, runtime behavior to QA, bugs to code review; the architect handles structure and decisions.
- [The evaluator confirms the hypothesis it is given, or is steered by a web page] -> it receives the question and drivers only, must include "keep the current choice", labels facts and judgments, treats page text as data, and has no tool that can write or run anything.
- [Cost: two opus agents, web searches] -> the architect runs on a structural trigger or on request; the evaluator only on request, and the first dogfood run asks you first.
- [CLAUDE.md grows] -> one bullet of two lines; the file stays at about 60 lines.
- [Trigger heuristics miss a big change or fire on a small one] -> they only suggest; you can run a review any time with `/architect review since <rev>`.
