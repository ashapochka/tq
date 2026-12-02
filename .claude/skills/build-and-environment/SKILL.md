---
name: build-and-environment
description: How to keep a project's build, dependencies, install and environment, and its gate and workflow scripts, reliable - the lock, a reproducible environment, installing the product command, scripts that fail loudly, and diagnosing a hung or slow run. Use when building in the tooling lane or when called in for environment trouble.
---

# Build and environment

The project's facts (its package manager, dependency rule, install command, platform and
the processes to look for) are in the project profile's Build and environment section and
its Running safely section. This skill is how to work with them.

## 1. Dependencies and the lock

- Add and remove dependencies with the package manager's commands, never by editing the
  dependency file's list or the lock by hand. The lock changes only through the package
  manager, and is committed with the change that needs it.
- A runtime dependency follows the project's rule (profile: Build and environment); where
  the rule is "none", a fitness test holds it, and you never add one.
- Keep dev dependencies to what a gate or a test needs. Name each added one and its reason
  in your report.
- A lock or packaging change (the language version, the package layout, a test or
  coverage tool) is checked against the risk register's review triggers: name each entry
  whose trigger it fires in your report.

## 2. A reproducible environment

- The environment is synced from the lock; a gate run starts from a sync.
- The gates' configuration (the coverage floor, lint rules, type-check strictness, test
  options) is part of the contract. Never loosen it to make something pass: report it.

## 3. Installing the product command

- Reinstall the product command only with the install command the profile names, and
  only when your brief allows it: it replaces the user's own command, whose next run may
  change the user's real data (profile: Running safely).
- Never run the product yourself; the tests and the QA runner install it into throwaway
  places.

## 4. Reliable scripts

- Every subprocess has a timeout. Its failure is reported with the command and its exit
  status, never hidden or turned into success.
- Exit statuses are stated in the script's docstring and kept: success, a check that
  failed, a usage error.
- A step prints one summary line; its full output goes to a log the line names.
- No shell string execution (`shell=True`): pass argument lists.
- A tool that checks other work fails safe: when it cannot decide, it reports failure.
- Keep each script within the project's size limit by splitting by job, not by moving
  lines around.

## 5. A hung or slow run

- **Hung:** list the processes with their parents and elapsed time (`ps -eo
  pid,ppid,etime,cmd`). Look for the product command, a gate's tool, a
  `sleep` that is not the Lead's timer, and a process waiting on input. Read the step's
  log. Say which process holds the run and why, if the evidence shows it.
- **Slow:** measure the step as the median of three runs, before and after any change,
  with the same command and the same cache state; report the three figures.
- Report the cause and the evidence, and propose the fix and its lane. Never stop a
  process: the Lead does.
