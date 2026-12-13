# Design: add-security-architect

## Interview

The interview of 2026-12-11 for the run of four changes chosen that day: accept-one-digit-date-parts,
classify-wrapped-calls, apply-retro-12-proposals and add-security-architect. The user's answers:

1. Spending cap: none (1a).
2. Push each change as it closes (2a).
3. Mixed digit widths are accepted: `2027-01-5` is 5 Jan 2027 (3a).
4. The one-digit form is named in the forms list too, not only the README (4b); its wording
   (10a): `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25
   09:00 or 2027.1.31 9:00), ...`; the four-digit-year refusal stays as it is.
5. add-security-architect's standards: OWASP ASVS, the OWASP Top 10, CWE Top 25, the OWASP Top
   10 for LLM applications, NIST SSDF and LINDDUN (5b).
6. Cadence: a full review at every retro, plus a focused review before any change that adds
   network access, a secret or a new dependency, for example B-166 or B-142 at their PROPOSE
   (6a).
7. Exercises: read-only threat models and red-team reading of the agents, hooks and skills,
   plus product probes on a throwaway database in the scratchpad; never the real database, no
   network attacks, no pushes (7a).
8. Authority (8b, detail 11a): a blocker from its review of a change holds that change's G2
   until fixed or the user waives it, also in a picked run (the Lead may not accept it under
   L-73; the run stops and asks); the phase guard refuses the archive while `acceptance.md`
   lists an open security blocker; a blocker from a retro review becomes a backlog item placed
   first in the plan.
9. Tier and scanner (9b, detail 12a): opus / medium; a secret scanner joins the gates in this
   change, chosen by `/stack` between gitleaks and detect-secrets (installable with uv); the
   gate scans tracked files every run; the first review scans the whole git history once.

The spike (L-75, allowed by the user's 1a on 2026-12-11): its results are in
`/tmp/claude-1000/s/128922780749/scratchpad/c4/spike-summary.md`, and the /stack summary is in
`/tmp/claude-1000/s/128922780749/scratchpad/c4/stack-report.md`. `/stack` chose gitleaks over
detect-secrets, with high confidence. Its low-confidence advice, to keep only the existing
test as the gate, conflicts with answer 12a (a scanner joins the gates). The spike met the
rule `/stack` set: a scan under 5 s (about 1.4 s), no allowlist entry, and an install through
uv.

## Context

- The gates are listed in `CLAUDE.md` and in the profile's Gates section; `scripts/run_gates.py`
  runs them as `Gate(name, command)` entries.
- `tests/shared/unit/test_no_secrets.py` greps six token patterns inside pytest. gitleaks'
  entropy filter misses a regular-looking fake token that this test catches, so both stay.
- `scripts/guard_phase.py` (the Lead's lane, 187 lines, limit 200) refuses lifecycle commands
  out of phase. ADR-42 records the guards.
- `acceptance.md` of each change has a `## Reviews` table; the roster's L-73 standing
  authorization lets the Lead accept a change in a picked run.
- Reviews of other kinds are saved under `docs/reviews/` (the spec review, for example).
- Checkers (code-reviewer, prompt-auditor, performance-reviewer) have no Bash tool; probes
  that run code are run by a scratchpad agent, as mutation runs are.

## Decisions

### D1 The agent

`.claude/agents/security-architect.md`: a checker, model opus, effort medium, `tools: Read,
Grep, Glob`, no hooks, `skills: [findings-format, security-review, diff-first-reading,
work-record]`. It has two modes:

- `full`: the whole project: source, scripts, guards and hooks, settings, agents, skills,
  dependencies, and the output of the git history scan.
- `focused`: one change: its proposal, design and delta specs at PROPOSE.

It runs nothing. It proposes probes in its report: commands on a throwaway database inside
the session scratchpad, each with what it shows. The Lead has a sonnet general-purpose
scratchpad agent run them, as mutation runs work. Why read-only: a Bash tool needs a hook
mode, and read-only keeps the real database out of its reach and lets a stand-in run in this
session (L-37).

### D2 The skill

`.claude/skills/security-review/SKILL.md` is core: no project paths, and map keys cited as
`(map: KEY)`. A reference file `standards.md` beside it holds the standards table if SKILL.md
would pass skill-authoring's size limit.

What each standard is used for:

- OWASP ASVS: verification requirements, by area.
- OWASP Top 10: risk classes.
- CWE Top 25: code weaknesses, for example CWE-22 path traversal, CWE-78 OS command
  injection, CWE-89 SQL injection, CWE-20 input validation.
- OWASP Top 10 for LLM applications: for the agent team: prompt injection, sensitive
  information disclosure, excessive agency, supply chain.
- NIST SSDF: lifecycle practices (PO, PS, PW, RV).
- LINDDUN: privacy threats to the user's personal data.

Method:

- List the data flows and the trust boundaries.
- STRIDE per element, plus LINDDUN for personal data.
- Red-team reading of each agent, hook and skill: how untrusted text (task titles, web
  pages, transcripts, pasted files, another agent's report) could make an agent act outside
  its lane: permission laundering, a guard bypassed by a wrapper command, a write outside
  the lane, a secret in a log or a notice.

Exercise rules: read-only; probes proposed, never run; never the real database; no network
attacks; no pushes.

Severity: a blocker only for a secret or personal data exposed or about to be (committed,
pushed, logged or sent), a path from untrusted input to code execution, a write to the real
database, or a dependency with a known exploited vulnerability.

Every finding cites a standard reference, for example `CWE-22`, `ASVS V5`, `LLM01`,
`LINDDUN: identifying`.

The report has these sections: Scope, Threat model (short), Findings (`findings-format`),
Probes proposed, Not covered, Work record.

Written evals first with `skill-authoring`: `evals.md` in the change folder (3 prompts, one
per kind of file: the skill, the agent, and the review record or a mode; baseline without
the files; a results table; what the grading changed). The runs use sonnet.

### D3 The secret scan

Dev dependency `nogoo9-gitleaks==8.30.1.post3`. `uv.lock` pins the wheel's hash, and its
bundled binary is byte-identical to the official v8.30.1 release.

New `scripts/secret_scan.py`. It calls the bundled binary directly, never the wrapper's
console script (which can download), after checking the binary's sha256 against the pinned
official hash. Constants:

```python
GITLEAKS_VERSION = "8.30.1"
GITLEAKS_SHA256 = "88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509"
```

Default mode: the files a commit could carry (`git ls-files -z --cached --others
--exclude-standard`; ignored files left out, deleted ones skipped) are copied into a
temporary folder and scanned with:

```
gitleaks dir --no-banner --redact --exit-code 1 --report-format json --report-path <tmp>/report.json <tmp>/tree
```

(`gitleaks dir` takes one path and does not follow .gitignore, so the copy is needed.)

`--history` mode:

```
gitleaks git --no-banner --redact --log-opts=--all --report-format json --report-path <tmp>/report.json <root>
```

The commit count comes from `git rev-list --all --count`. gitleaks exits 1 both for leaks
and for errors, so leaks are told apart by the JSON report.

Signatures:

```python
def find_binary() -> Path | None
    # the nogoo9_gitleaks package's bin/gitleaks, located with importlib.util.find_spec,
    # without importing the package
def binary_matches(path: Path, sha256: str = GITLEAKS_SHA256) -> bool
def candidate_files(root: Path) -> list[str]

@dataclass(frozen=True)
class Leak:
    path: str
    line: int
    rule: str
    commit: str = ""

@dataclass(frozen=True)
class ScanResult:
    leaks: list[Leak]
    scanned: int

class ScanError(Exception): ...

def scan_tree(root: Path, binary: Path) -> ScanResult
def scan_history(root: Path, binary: Path) -> ScanResult
def main(argv: Sequence[str] | None = None) -> int
    # options --history and --root PATH (default: the git top level of the current folder)
```

Exact output, results on stdout and errors on stderr:

- Clean: `secret scan: no leaks in <n> files` (history: `secret scan: no leaks in <n> commits`),
  exit 0.
- Leaks: one line each, `<path>:<line>: <rule id>` (history: `<commit 7 chars> <path>:<line>:
  <rule id>`), never the secret; then `secret scan: 1 leak found` or `secret scan: <n> leaks
  found`; exit 1.
- `secret scan: gitleaks is not installed; run uv sync`, exit 2.
- `secret scan: the gitleaks binary is not the pinned release (sha256 <actual>)`, exit 2.
- `secret scan: gitleaks failed with exit status <n>`, exit 2 (also for a missing or
  unreadable report).

A false positive is marked inline with `gitleaks:allow` and a reason on the same line. There
is no `.gitleaks.toml` today. `tests/shared/unit/test_no_secrets.py` stays.

Added after the first security review (F-02 to F-04 and its Seen in passing, all confirmed):
- the scan writes its own config (`[extend]` `useDefault = true`) into its temporary folder,
  passes it with `--config` and that folder with `--gitleaks-ignore-path`, and runs gitleaks
  with the temporary folder as its working folder, so no `.gitleaks.toml`, `.gitleaksignore`
  or `GITLEAKS_CONFIG` of the repository or the environment changes what it reports; it
  also drops every `GITLEAKS_*` variable from gitleaks' environment, and the history scan
  runs on a bare mirror clone in the temporary folder, since gitleaks reads a
  `.gitleaksignore` from the scanned repository's working tree whatever its flags say;
- a non-zero exit with no leak in the report is a failure (exit 2);
- symlinks are not candidate files;
- an `OSError` during the scan ends in exit 2 with `secret scan: <reason>`, no traceback;
- a git failure and an unreadable binary also end in exit 2 with a `secret scan: ...` line;
- a top-level `.gitleaksignore` is copied in tree mode under another name
  (`gitleaksignore.txt`), so its text is scanned but not loaded; a leak in it is reported
  as `.gitleaksignore`;
- the script splits by job: `scripts/secret_scan.py` keeps the binary check, the gitleaks
  run, the report and `main`; the new `scripts/secret_scan_files.py` holds the git listing,
  the tree copy and the mirror clone.

### D4 The gate

`scripts/run_gates.py` gains `Gate("secret scan", ("uv", "run", "python",
"scripts/secret_scan.py"))` after mypy and before pytest (it fails fast; about 1.5 s). The
gate list in `CLAUDE.md` and the profile's Gates section gain the line `uv run python
scripts/secret_scan.py`.

The history scan (`--history`, about 3 s) runs once, by the Lead, at the first review (this
change's VERIFY). Its result line goes into that review's record.

### D5 The review record

`docs/reviews/security/<YYYY-MM-DD>-<scope>.md`. The scope is the change name for a focused
review and `all` for a full one; a second review of the same day and scope adds `-r2`.

Shape:

```
# Security review: <scope>, <YYYY-MM-DD>

- run: `[<change-name>|retro-nn|adhoc] security review`, security-architect, <model> / <effort>
- mode: full|focused
- history scan: <the scan's last line>|not run

## Report

<the agent's report as is>

## Decisions

Decisions pending.
```

`## Decisions` holds `Decisions pending.`, or one line per finding: `F-nn: accepted, fixed in
<change>`, `F-nn: accepted, becomes B-nn`, `F-nn: waived by the user`, or `F-nn: dismissed:
<reason>`.

A records test checks it: `tests/records/unit/test_security_reviews.py`, self-contained as
`tests/records/unit/test_performance_review_records.py` is (its checker
`review_problems(text: str) -> list[str]` and a good record as text in the test file, broken
samples made with a `broken(old, new)` helper; no support module, no fixture files). Its rules:
the heading, the three lines in order (run, mode `full|focused`, history scan), `## Report`
then `## Decisions`, and under Decisions either `Decisions pending.` alone or one allowed line
per `F-nn` the report names, each finding decided once. A new map key `security reviews`.

### D6 Where the reviews run

Focused: `propose.md` step 5 gains: when the change adds a runtime or dev dependency, an
outgoing connection or listening socket, or a credential, token or secret file, start the
`security-architect` in mode `focused` with the proposal, design and delta specs; triage as
the findings policy says, plus D7.

This change adds a dependency, but its agent exists only after BUILD. Its first focused review
runs at VERIFY instead, with a stand-in, and is saved as
`docs/reviews/security/2026-12-11-add-security-architect.md`.

Full: `team-retro` gains a new step 7, the full review. The old steps 7 and 8 become 8 and 9.
`change-lifecycle/agents.md:63` cites `team-retro` step 7 and moves to 8.

### D7 Authority

A blocker from a focused review holds that change's G2 until it is fixed or the user waives
it, also in a picked run: the Lead does not write the L-73 acceptance line, sends a `G2:
<change>` notice, and the run stops and asks.

`acceptance.md` gets a `## Security` section with one line per blocker:

```
Open security blocker: <record file> F-nn: <title>
```

When settled, the line becomes one of:

```
Security blocker fixed: <record file> F-nn: <title> (<commit or working-tree>)
Security blocker waived by the user: <record file> F-nn: <title>
```

The phase guard (`scripts/guard_phase.py`, the Lead's lane) refuses `openspec archive` while
any line of `acceptance.md` starts with `Open security blocker:`, even after the user's
"accept" or with the L-73 line. The denial text:

```
CLOSE waits: acceptance.md lists an open security blocker (a line starting "Open security blocker:"). Fix it, or ask the user to waive it, then rewrite the line.
```

`guard_phase.py` has 187 lines; if the check passes the 200-line limit, its code moves to a
helper module.

Corrected during apply (VERIFY triage): the match first read "any line starts with `Open
security blocker:`". The first security review's F-06 asked for the list and bold forms, so
the rule now is: an open blocker is a line of `acceptance.md` that starts with `Open security
blocker:`, after an optional list mark (`-`, `*`, `+` or a number with a dot, then spaces; one definition in
`guard_phase_report.py`, which the records check uses too) and optional bold marks (`**`). A
sentence that only mentions the phrase in the middle does not count. The same holds for a
waiver line, `Security blocker waived by the user:`. A report with a waiver line opens CLOSE
only on the user's own "accept" in the session: the L-73 last line `Accepted by the Lead under
L-73.` does not, and the guard refuses with a message of its own, naming the waiver and saying
to ask the user to accept.

A blocker from a retro's full review becomes a backlog item placed first in the plan
(`groom.md`). The roster's L-73 standing authorization names this exception.

### D8 Team records

- Roster: the Roles row, the Skills row (with `work-record`), the RASI column and a "Security
  review" row (the Lead A, the security architect R; exactly one A), the Tiers row (checker,
  opus, medium, raised by the Lead: none).
- `docs/team/kpis.md`: the findings-kept Roles cell gains `security-architect`. No time-box
  row: the agent takes `other`, 20 min.
- `tests/records/unit/test_team_docs.py`: `DIFF_FIRST_AGENTS` gains the agent.
- `STRUCTURE.md`: the agents list, the skill, `scripts/secret_scan.py`, its tests,
  `docs/reviews/security/`.
- `docs/team/profile.md`: the Gates and Scripts lines.
- `docs/architecture/drivers.md`: a new quality attribute (secrets and the user's personal
  data stay private) and QS-17 (a token-shaped secret in a file a commit could carry fails
  the gate before the commit; the gate names path, line and rule, never the value; under
  5 s).
- ADR-46 "Scan for secrets with gitleaks from a pinned wheel", with its index row in
  `docs/architecture/README.md`; ADR-42 gains an amendment line for the guard's new refusal.
- Risks: RK-53 (below); the RK-21 and RK-41 mitigation lines gain the gate and the reviews.

## Test strategy

- Unit only: team tooling, no behavior or end-to-end layer (as add-performance-review).
- `tests/tooling/unit/test_secret_scan.py`: real gitleaks on a temporary git repository with
  a fake AWS-shaped key built at run time (never written as one literal in the source, so
  the gate does not flag the test); fake binaries for the error paths (a script that exits 1
  with no report, a missing binary, a wrong hash); the pinned-hash check; `candidate_files`
  (untracked kept, ignored left out, deleted skipped); the exact output lines of each mode;
  `--history` with a leak in an old commit.
- `tests/tooling/unit/test_run_gates.py`: the new gate and its place after mypy and before
  pytest.
- `tests/tooling/unit/test_guard_phase.py`: archive refused with an open blocker line, after
  the user's accept and in a run with the L-73 line, with the exact denial text; allowed when
  the line reads fixed or waived.
- `tests/records/unit/test_security_reviews.py`, self-contained: a good record and one
  breaking sample per rule of D5; the real records
  (`docs/reviews/security/*.md`) pass. It passes on creation by design for the real folder
  (none yet when the test is written): the Lead proves it can fail with a mutation of a
  fixture (`mutation-spot-check`).
- `tests/records/unit/test_team_docs.py`: `DIFF_FIRST_AGENTS` gains `security-architect`.
- Tools: ruff (`--no-cache`), mypy strict on `scripts/`, 100% branch coverage of `scripts/`
  (ADR-18). One new dev dependency.
- Skills and the agent: the evals, then the prompt audit.

## Package tree

```
.claude/
  agents/security-architect.md              (new, the Lead's; D1)
  skills/security-review/SKILL.md           (new, D2)
  skills/security-review/standards.md       (new, only if SKILL.md passes the size limit)
docs/reviews/security/<date>-<scope>.md     (new folder; D5)
scripts/
  secret_scan.py                            (new, D3)
  run_gates.py                              the new gate (D4)
  guard_phase.py                            the archive refusal (D7)
tests/
  tooling/unit/test_secret_scan.py          (new)
  tooling/unit/test_run_gates.py            the new gate
  tooling/unit/test_guard_phase.py          the refusal
  records/unit/test_security_reviews.py     (new, with its checker)
pyproject.toml, uv.lock                     nogoo9-gitleaks==8.30.1.post3 (dev)
```

New abstractions and their second use: `scan_tree` and `scan_history` share the binary
check, the report reader and the output; both modes are used by the gate and by the review.
The review record's checker stays inside its test file (one use).

## Estimate

- Counts: 4 groups, maker runs 4 (two test-engineer, one devops-engineer, and the Lead's
  guard code), about 30 files (3 scripts, 5 test files, about 20 skills, agent,
  decisions and records), no scenario, about 10 new public names, reviewers: the first
  security review (a stand-in), code, prompt audit, QA smoke, architecture if `TRIGGER`; a
  spike already done; one decision draft; no
  risk rated high.
- Size: large.
- Comparables: add-performance-review ($39.44, 70 min), add-code-metrics ($36.02, 78 min),
  add-devops-engineer ($26.06, 34 min); the estimates record's Correction line applied.
- Range: **$25-45, 55-110 min** from G1 to G2.

## Risks

- RK-53 (new, outlives the change): the third-party wheel has one maintainer and no named
  author; a changed binary or a download by its wrapper could bring in code. Likelihood low,
  impact high. Mitigation: `uv.lock` pins the wheel hash, the script checks the binary's
  sha256 before every run and never calls the wrapper. Trigger to review: a gitleaks
  upgrade, an upstream PyPI package, or Betterleaks 1.0 (upstream gitleaks is
  feature-frozen). Owner: Lead.
- This change: the gate grows by about 1.5 s. Low / low.
- This change: a stand-in runs the first review because the new agent loads only in a new
  session. Low / medium: the stand-in has the same skill and tools, and the record names it.
