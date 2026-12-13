# Change lifecycle: Starting agents

Part of the `change-lifecycle` skill; read it before the first agent of a session, and again after a compaction.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

Contents:

- Naming, model and effort, inputs, Relevant and Not relevant
- An agent defined or edited during this session (stand-ins)
- Delegate the reading, measuring and drafting (the `drafter`)
- Work in parallel, and what a wait may change
- Time-box every run, and status lines
- Backlog items a run serves

## Starting agents

- Name every run `[<change-name>] <role>` in the Agent tool's description; `[adhoc] <role>`
  outside a change, and `[retro-nn] <role>` for the runs of a retro's performance review
  and for every other run of a retro (`team-retro` steps 6 and 7); a security review's run
  is named `[<change-name>] security review` (`[retro-nn] security review` at a retro), the
  name its record gives.
  The cost ledger attributes runs by this prefix.
- Use the agent's default model and effort (its frontmatter, equal to the roster). Raise per
  spawn only as the roster's "Raised by the Lead" column says, effort before model.
- Give an agent the inputs its command or this skill names, never your opinion of the work: a reviewer
  handed a conclusion tends to confirm it. A decision draft's brief also gives a reading
  list (the files the question names, the decisions it extends, the quality drivers and
  the risk register) and says to read further only where those cite (L-08).
- Name in each brief the areas that matter to the run and those that do not, as
  `Relevant: …` and `Not relevant: …` lines with folders from the map (`STRUCTURE.md`); for a
  test-writing agent, name the feature file and step module of each capability it
  touches (L-31).
- An agent defined or edited during this session may not be loaded yet: a new one may be
  missing from the agent types you can start, and an edited one may still run its old
  text (L-37). For such an agent whose frontmatter has no hooks, start a general-purpose
  stand-in on the agent's tier, told to read and follow the agent's file and each skill
  on its `skills:` line (`.claude/skills/<name>/SKILL.md`), to use only the tools its
  `tools:` line lists (where a listed search tool is missing, read-only shell commands
  that do the same search: `ls`, `grep`, `find`, `sed -n`), and to keep to its write lane;
  say so in G2. An agent with hooks (a maker, the QA engineer) has no stand-in. An edited
  one runs by its name as loaded, and G2 says that its edit takes effect from the next
  session. A new one that cannot be started yet: when the change needs its run, stop at
  that phase and tell the user that the change resumes in a new session.
- Delegate the reading, measuring and drafting; you judge (L-61). Each of your calls re-reads
  your whole context on your tier (roster: Tiers), about ten times a sonnet agent's call at
  R-08's figures. Hand to the `drafter` (sonnet / medium; its lane is the draft
  files (map: draft files), ADR-34): any gathering of figures from the records, reports or transcripts, any
  reading across more than about three files to answer a question, and the first draft of
  a record whose content you name (a change's proposal, delta specs, design and tasks, a
  retro-log entry, an acceptance report's sections, backlog and plan entries). Its brief
  names what to return (a table, the figures) for a gathering or a reading, never your
  expected answer; for a draft, it gives the content you decided and the file to write;
  for a delta spec, the list of requirement and scenario names. The `drafter` writes its
  drafts in place, in its lane, and writes `TODO(lead): <question>` where the brief leaves
  a gap. Before each drafter run take a snapshot of the whole working tree (profile:
  Scripts, review diff: `full HEAD <scratch>/pre.diff <scratch>/before.snap
  --with-changes`); do not edit the draft lane while it runs; after it, read the diff
  since the snapshot (`since <scratch>/before.snap <scratch>/after.diff --with-changes`),
  change folders included, and edit from there. For a delta spec, check that its
  requirement and scenario names equal the brief's list. A draft for a file outside its
  lane (lessons, skills, ADRs, the roster) comes in its final report as text. You keep
  the judgments: triage, tiers, lessons, estimates, what the user is asked, and every
  edit outside the lane, made from its report after you read it. Run the commands that
  write records (a harvest, the retro's suite times and notebook runner) yourself, before
  its run; the ritual that ran them commits them (CLOSE step 6, or `team-retro` step 8).
- Work in parallel with the agents and never idle while they or a long run (a gate, a QA
  pass) work (L-54): start independent runs together, and in a wait, read freely but change
  no file the running work guards: during a maker run, any file outside its lane (BUILD
  step 1, from its save to its check); during a QA pass, any file outside the QA folder (map: QA folder), untracked
  ones included (`/qa`, from `qa-start` to `qa-end`; a cost report's harvest writes the
  ledger, so it waits too); during a gate run, any project file (the gates read them). A `drafter` run never
  overlaps a maker run (makers run the gates inside their runs), a gate run or workflow
  step, or a QA pass; it may overlap a read-only checker run whose brief reads none of the
  files the drafter writes.
  Scratchpad drafts are always free: write the next step's briefs, and start a general-purpose agent on sonnet / medium that writes only to the session
  scratchpad (a work record as `work-record` describes); the `drafter` cannot do this, since it
  never overlaps these runs and cannot run the product, to explore the next planned change (its specs,
  code and probes on a throwaway data directory made inside the scratchpad,
  as the profile's Running safely section says, with the temporary folder inside the
  scratchpad) and research backlog items for the next
  grooming (scope, estimate, dependencies between items and where each change's boundary
  lies); you sketch the plan and decisions from what they return. Use a
  draft when that step comes. A draft for a step in a later session (the next change starts
  in a fresh one) does not survive in the session scratchpad: carry its scope, estimate
  and dependencies into the work plan's row for that change or item at CLOSE step 5.
- Time-box every run (L-40). Start each agent in the background (the Agent tool's
  background option) and, in the same message, a timer: a background shell command
  `sleep <seconds>`, with <seconds> the role's box below (never longer), one timer per
  distinct box for the runs you start in the same message, whose end wakes you while an
  agent still runs; stop a timer when the last run it times has reported (L-55), with
  TaskStop on its task id, never by killing a process by its name or pattern. While agents, a gate run or a QA pass work, tell the user
  their status about every 3 minutes (what runs, for how long, what comes next): beside the
  time boxes keep one status timer (`sleep 180` in the background) for all the work in
  flight, start the next one after each status line, and stop it when the last run ends
  (L-56). The time box is
  about twice the role's usual run, as the KPI record's time-box table lists it per role
  (map: KPI record), a role it does not list taking its `other` row; the figures were set at
  retros R-04 to R-06, and a later retro changes them in that table. When
  the timer ends and the run has not reported, find the reason before waiting longer: a
  command it left running (`ps -ef` for the product command (profile: Product), a gate's
  tool (profile: Gates), or a `sleep` that is not one of your timers, which are the
  background shell tasks your own tool results name, and how long each has run), a
  permission question waiting for the user, or a test that waits out a real timeout. Fix
  what you can: stop the hung process, tell the user about a waiting question, or stop the
  run (TaskStop) and start it again with a brief that avoids the cause (for a maker: check
  the stopped run's fingerprint first, restore if it changed (BUILD step 4), and save a new
  one before the rerun). When the cause of an overrun or of a gate that fails for no code
  reason is not plain after this look, call the `devops-engineer` in with the mode `on
  call`, the change name (or `adhoc`), the symptom, what runs and since when, and what you
  found; say whether it may run a sync (and so the gate command, which starts with one),
  and whether it may reinstall the product command: allow that only on a tree that passed
  the gates, or for an install diagnosis (ADR-31 rule 7). Save the ops lane's fingerprint
  in a new scratchpad folder before the run, once no other maker run is in flight (stop
  it first, check its fingerprint and restore if it changed, BUILD step 4). After it, run
  `sha256sum -c --strict --quiet <folder>/checks.sums`, read `git diff -- <file>` for each
  file it lists, then run the fingerprint command's `check ops <folder>` (not `green`: the
  gates may be what hung): match each changed start-up file with a sync the run reported
  (ADR-31 rule 6); a changed fingerprint voids the run (BUILD step 4). Then start a new timer. Do not read the
  run's transcript file to find out. List every overrun with its cause in G2 under Findings, as a minor process
  finding.
- Tell every agent which backlog items its run serves (`Backlog items this run serves: B-nn`,
  IDs only, separated by commas, with no trailing full stop).
  Take them from the proposal's Impact "Backlog" line: the items the change completes, not
  those it only relates to. For a maker, use the task group's items when the task list
  assigns items per group. In the fast lane, use the item the defect is deferred to, if
  any; outside a change, `none`. The agent copies them into the work record that ends its
  report (`work-record`); harvest collects the records. An agent outside the roster (for
  example such a stand-in) does not load the skill: tell it to end
  with a work record as `.claude/skills/work-record/SKILL.md` describes.

