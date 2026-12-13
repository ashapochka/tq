---
name: change-lifecycle
description: The agent team's procedure for moving a change from intent to acceptance with two user gates (G1 approve the proposal, G2 accept the result), the findings policy, the acceptance report, cost harvesting, and the rituals between changes (the work plan, the backlog grooming, the retro), with each phase's steps in a file of its own. Use when proposing, applying (/deliver), accepting or closing an OpenSpec change, when the user answers "accept" to an acceptance report, and when a ritual is due or the user asks for a grooming.
---

# Change lifecycle

The Lead (the main session) runs every change through these phases. The user is asked in
the PROPOSE interview (step 2, L-26), at two gates, G1 and G2, to approve the plan at a
grooming (section 7), and for escalations.
At any other time, do not ask: decide by this procedure and report. Roles, tiers and the standing authorizations are in
`docs/team/roster.md`; the reasons are in the decision log (map: decisions).

The project profile, `docs/team/profile.md`, names the product, its gates and scripts; the map,
`STRUCTURE.md`, says where things live; read both at the start of every change.

```
INTAKE/PROPOSE --> [G1 approve] --> BUILD --> VERIFY --> [G2 accept] --> CLOSE --> (rituals when due)
```

## Phase files

This file holds the flow, the rules that hold in every phase (Rituals, Starting a change,
the findings policy) and LEARN. Each phase's steps are in a file of its own in this folder,
under the section titles and step numbers the team's records cite (`Starting agents`,
`CLOSE step 5`, `section 7`): find a cited section here.

| Section | File | Read it |
|---|---|---|
| Starting agents | `agents.md` | before the first agent of a session |
| 1. INTAKE and PROPOSE, with the G1 brief | `propose.md` | at INTAKE, and at a start that names no change (Choosing what to start) |
| 2. BUILD | `build.md` | at G1's "apply" or `/deliver`, for a fast-lane or light-lane fix, and before a lane fingerprint outside BUILD (an on-call run, `agents.md`) |
| 3. VERIFY | `verify.md` | when the last task group passes, and before a QA pass outside a change (its start and end are VERIFY steps) |
| 4. G2: the acceptance report | `accept.md` | when VERIFY's triage is done, before the `report` task |
| 5. CLOSE | `close.md` | at the user's "accept" (in a picked run, the Lead's acceptance under L-73), and when a light-lane fix ends its wave (CLOSE step 5) |
| 7. GROOM, with the grooming brief | `groom.md` | when a grooming is due or asked for |

Read a phase's file in full before its first step, even when you remember it. After a
compaction, or in a resumed session, read again `agents.md` and the file of the phase you
are in: a compaction keeps only the start of a skill, so a phase's steps survive only in
its file. Do not skip a phase your lane runs (the flow above, or the fast or light lane in
Rituals), nor its file's read, unless the user names that skip (L-69).

Where the project wires the phase guard (profile: Scripts; ADR-42), a hook holds a phase's
guarded steps (agent starts, workflow tasks, lane fingerprints, notices, the acceptance
report and the archive) until you have read its file in this session with the Read tool,
whole (no offset or limit), and BUILD's makers, G2 and CLOSE until the user's "apply", a
passing verify task in this session, and the change's acceptance report plus the user's
"accept" to it in this session (in a run the user picked, the report's last line `Accepted
by the Lead under L-73.` in its place); the denial names the file or the gate. The steps it does not see need the read all the same. Only the user lifts it,
with the words the profile gives (Scripts: phase guard), and it stays off for the session
until the user sets it again. Lifting the hook does not lift the rule above: skip a phase
or a read only when the user names it.

## Rituals

Recurring work that belongs to no single change (L-33). After every CLOSE, check which
are due and run them before the next INTAKE, in this table's order (in a picked run, all but
keeping the work plan wait until its last CLOSE: `propose.md`, Choosing what to start).

| Ritual | When it is due | Procedure |
|---|---|---|
| Keep the work plan | At every INTAKE (set the change named or picked `in progress`, INTAKE step 1), at every CLOSE, and at the end of every grooming | INTAKE step 1; CLOSE step 5; section 7, step 6; the plan's "How the plan is kept" (map: work plan) |
| Retro | When 10 or more archived changes are not listed in the retros-covered record (map: retros covered) (the user's choice, 2026-12-09, to balance the performance review's cost; it was 8, and 4 before 2026-11-29) | Section 6 (LEARN): the `team-retro` skill |
| Whole-spec review | When `/spec-review`'s "archives since the last review" reaches 8, or before modifying a large spec | The spec-review command |
| Groom the backlog | Right after every retro; when the plan has no `planned` change left; when 3 or more items wait under the plan's "Not yet placed"; or when the user asks | Section 7 (GROOM) |

**Fast lane:** a defect fix under an existing spec (no scenario changes) skips PROPOSE
and G1: the
test engineer writes a test that reproduces the defect, the maker of the fix's lane fixes
it (the BUILD loop, `build.md`), then VERIFY and G2.

**Light lane:** a small tooling fix (scripts, hooks, the team's tools; no product behavior and
no spec) placed in the plan's light-lane wave skips PROPOSE, G1, QA and the cost harvest:
the test engineer writes the failing test, the fix is made in its lane (the devops
engineer for scripts and build files, the software engineer for the source, or the Lead
for the guard scripts) with BUILD steps 1, 3 and 4 for a maker's run (for the devops
engineer, `--lane ops` and the `checks.sums` check of step 3), the gate command passes with
no options (the full gate, ADR-36; step 3's `--changed` run does not count), one
`code-reviewer` run reviews the diff, and its findings are fixed by the findings policy. That
work runs outside the Lead's own context. The reviewer's proposed mutations run in one
mutation run as `verify.md`'s Mutations bullet says (read that bullet before the run). The
fixes go to the maker of each lane in one run per lane, with all the findings for that lane
in one brief: BUILD steps 1 and 4 for every run, step 2 for the test engineer's (a fixed
weak test is named with `--passing`) and step 3 for the software or devops engineer's.
After the fixes, one more such mutation run proves each test fix by the mutation its
finding proposes; it is the red check of step 2, in place of the mutation step 2 has the
Lead run, and the reviewer does not run again. The Lead fixes
only what no maker may write, through one `drafter` run when there are more than two such
fixes, as `verify.md`'s triage paragraph says. Then the Lead commits it, moves its backlog
item to Done with the commit and marks the plan row done; when that row was the last of its wave not done, the Lead also tidies the plan and
the backlog as CLOSE step 5's last sentence says (L-67). It needs no acceptance report; the commit message lists the fix, the gates, the
review's findings and each reinstall of the product command with its reason (ADR-31
rule 7), or "Reinstalls: none" (the user's choice, 2026-11-29, L-46).
A light-lane fix asks for no acceptance, so the Lead closes and pushes it unasked (L-72):
in the same turn as the fix's commit, it commits the backlog and plan edits above, checks
that `git log --oneline @{u}..HEAD` lists only the fix's commits and its close commit,
then runs a plain `git push` of the current branch to its remote, as a command of its own
(a repository with no remote skips the push). This holds only when the fix ends with
nothing for the user: the full gate passed, every finding was settled by the Findings
policy without the user (fixed, moved to the backlog, or dismissed as wrong on inspection
and rated minor; dismissing a blocker or major finding is an escalation, so it waits), and
no question, escalation or finding waits for the user's answer. Otherwise the Lead still
commits the fix and its close, then stops before the push: it sends what waits, with its
recommendation, in a notice (Starting a change, Notices), and pushes on the user's answer.
When the log lists any other commit, the Lead does not push: it names those commits to the
user. No force push, no other branch or remote; never a fast-lane fix or a change, whose
push still waits for G2's "accept". If the push is denied, do not retry it another way:
name the unpushed commits in the closing notice and leave the push to the user.

## Starting a change

- Start each change in a fresh Lead session (a picked run's changes excepted: `propose.md`,
  Choosing what to start): in a long one, every call re-reads what earlier
  changes left in the context (lessons record, L-01). G2's `report --run` prints the
  session's first-call context; above about 50,000 tokens, look at what the session loads
  before any work and report it at G2. Do not change settings, hooks or permissions unless
  the user asks (L-02).
- Edit files with the file tools (Edit, Write), not shell heredocs or scripted patches
  (L-20). Two reasons: a guard may ask the user about a command it cannot read, and every
  question makes the team wait; and a scripted patch can stop partway and leave a file
  half-edited. Queue an edit as an old/new pair (the exact old text, the new text), apply
  each with Edit, and tick a task with Edit too, not with a script.
- A project that has not adopted the team yet, or one that re-copies its core, starts with
  `team-adoption`, not with a change.
- Write or edit a skill, an agent or a command file with `skill-authoring`; a new or
  rewritten one is tested evals first, as that skill says, and its `evals.md` sits in the
  change's folder.
- When the user corrects how the team works, at a gate or anywhere, record it in the
  lessons record (`docs/team/lessons.md`) in the same turn, or, while a run guards the
  file (a maker run; a QA pass between `qa-start` and `qa-end`), right after that run's
  check (its fingerprint check, or `qa-end`), since an edit would void it; CLOSE catches
  any left (ADR-20). Write its rule into the skill that loads when that work starts (for a lifecycle
  phase, that phase's file, Phase files; this file only for a rule of every phase), or
  give the entry its `outside skills` reason (ADR-30). A skill edited before VERIFY's
  prompt audit is in that audit's paths; one edited later (at G2's answer, at CLOSE, at a
  grooming or the retro) has its diff checked by the `prompt-auditor` before the commit,
  and what it finds is fixed (ADR-30 rule 4).
- An acceptance is the request to commit and push (L-57, L-64): when the user accepts what
  they were asked to decide (G2's "accept", a grooming plan, a review's decisions), commit
  it in the same turn, then push the branch to its remote (`git push`; a repository with
  no remote skips the push); G1's "apply" starts the build and commits and pushes nothing.
- A backlog or plan edit the user asks for is the request to commit and push it (L-65): when
  you add or change a backlog item or the work plan (map: backlog, work plan) at the user's
  request, a postponed point included (not a grooming's edits: its step 6 commits them on
  "approve"), run the tests the map names as checking them (their `Checked by` tests), then
  commit the backlog and the work plan alone in the same turn and push as above. While a
  run guards them (a maker run; a QA pass between `qa-start` and `qa-end`), make the edit
  and its commit right after that run's check (its fingerprint check, or `qa-end`), since
  an edit would void it. Any other push waits for its own request, but for a light-lane
  fix that ends with nothing for the user (Rituals, Light lane; L-72).
- Notices (ADR-29, L-58): tell the user when the team needs them, and watch the work they
  leave to it. Before you stop for the user (the start choice, the PROPOSE interview's
  first question, the G1 brief, the G2 report, a grooming's plan brief, an escalation, a request to start the
  next change in a new session), send a notice with the notifier (profile: Scripts): a
  title `<what>: <change-name>`, such as `G2: <change-name>` (outside a change,
  `<what>: adhoc`, such as `Grooming: adhoc`), and a brief of at most 5 lines, what you
  need and your recommendation. Sending also stops the watchdog: when agents or a long run
  still work after a notice (an escalation mid-run), start it again with a call made after
  the send call returns, never beside it in one batch, since the send stops whatever
  watchdog runs when it finishes (L-76). When a request of the
  user's starts work that runs without them (a go-ahead: G1's "apply", G2's "accept", a
  grooming's "approve", an answer to an escalation; the answer to the start choice, or a
  start that names the change; a fix to
  make; any task that starts an agent, a gate run or a QA pass, or that you expect to take
  more than about 5 minutes), start the watchdog (profile: Scripts) as a background
  command before the first step, and end that work with a notice whether it finished,
  waits at a gate or is blocked. Give the watchdog's start the description
  `[<change-name>] watchdog` (`[adhoc] watchdog` outside a change); when one already runs
  (a picked run's later change, or rituals right after a CLOSE), make the first call of
  that change, or of the work outside a change, a Bash call with that prefix (`[adhoc]`
  for the rituals). The cost split charges each Lead call to the change last named (a `[name]`
  prefix of an Agent or Bash call, or a notice title); Read, Grep and Edit calls name
  none, so the calls before the naming count to no change, or in a picked run to the
  change before (B-177). A project whose profile gives `channel: none` under
  Notices skips the watchdog and the notices, and G2 says so. A notifier that is not set
  up, or a notice that fails, is reported in one line and the work goes on; list each
  failed notice in G2 under Findings as a minor process finding, and add there one line:
  the watchdog ran for every unattended stretch, or which stretches it missed (each missed
  one a minor process finding).
- Asking the user (L-71): brief the user in, so an answer needs neither their memory nor the
  dim text. Every question to the user, and every open question or decision in a brief (G1,
  G2, a grooming, an escalation), opens with its subject in one line: what it is about and
  why it comes up now, and what each backlog item, risk, decision record, defect or finding
  it names by ID is about.
  Put what decides in the words that show in full colour, the question and the option labels:
  a label names its choice in at most five words, and an option's description, which shows
  dim, only adds detail. Give each option an example where one helps (an input, an output,
  how it would work), in the question text, not in the description. When an option needs more
  than its label and a one-line example, ask in plain chat text instead of the question tool:
  number the questions and their options (1a, 1b, 2a) and let the user answer by typing them
  (`1b, 2a`). When an answer opens a branch whose details now matter, ask about that branch
  in a follow-up round (`propose.md`, step 2).

## Findings: format and policy

Every phase that triages a finding (PROPOSE step 5, BUILD step 5, VERIFY, a review's
decisions) uses this section.

### Findings format

Every reviewer reports in `findings-format`. The Lead records each finding in
`acceptance.md` with its source agent and the class below.

### Findings policy (the class is the Lead's call)

| Class | When | Action |
|---|---|---|
| auto-fix | Mechanical, reversible, inside the change's scope: a weak test, an unhandled error the spec already covers, a rule violation, readability | Fix it by lane: a test or behavior fix goes to the test engineer, then the maker of the code's lane; a pure code fix to the maker of its lane (the software engineer for the source, the devops engineer for scripts and build files); docs, configuration other than the build files, and the guard scripts you fix yourself. Rerun the gates, list it in G2 |
| backlog | Real but outside the scope: another module or a later stage (a minor nice-to-have is fixed: see below) | Add a backlog item with a trigger and an estimate (`effort-estimation`), list its ID in G2 |
| escalate | Needs a scenario or spec changed, contradicts an ADR or the user's stated intent, is irreversible or outward-facing, or the agents disagree on something that matters. Always: deferring a crash defect, and dismissing a finding rated blocker or major | Do not act; put it under "Decisions for you" with a recommendation |

Dismissed findings (wrong on inspection, rated minor) are listed in G2 with a one-line reason.

**Minor findings are fixed before G2, in every round (L-38).** Treat a minor finding as
auto-fix, even when it is a nice-to-have, unless it is dismissed (wrong on inspection). It
goes to the backlog only when its fix belongs to another module or a later change. It goes
to the user only when the escalate row applies to it, when there is a serious doubt whether
or how to fix it, or when it turns out to be major or worse. G2 lists what was fixed and
asks only about the minor findings sent to the user this way.

## 6. LEARN: the retro

Due when 10 or more archived changes are not listed in the retros-covered record
(map: retros covered). Run it as `.claude/skills/team-retro/SKILL.md` says; it ends with a
grooming (section 7).

