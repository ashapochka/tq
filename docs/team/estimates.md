# Estimates

One row per change archived under the lifecycle: the estimate made at PROPOSE and the
actuals from its acceptance report, as the `effort-estimation` skill describes. Costs are
USD list-price equivalents: the change's agents plus its part of the Lead's session, the
cost line of `kpis` at G2 (the whole session for rows before charge-own-session-share,
B-177, and for a change whose session transcript was gone). Minutes are from G1 approval to the acceptance report
(for a fast-lane fix, which has no G1, from the first test-engineer run).
Rows follow the order the changes were archived. Groups count the task groups, leaving
out a final group that holds only checks; files count the paths the change's commits changed or added
outside `openspec/changes/` and the team ledgers. Kind is the change's kind, `team` or `other`, as the KPI record defines it (`kpis.md`, How each is measured).
A dash means not recorded. The rows before add-architecture-method-skills were filled in
from their acceptance reports; no estimate was made for them. A fast-lane fix has no
estimate either. A row whose Change cell is `copy boundary` is not a change: a copy of the
team core appends it, and the KPIs and the notebook count only the rows after the last one
(ADR-41).

Correction: cost x0.66, time x0.50 (set by calibrate-estimates on 2026-12-08 from the agent
costs script's `bias` action; each retro multiplies each factor by the one `bias` prints and
keeps it where `bias` prints none, once a whole window was estimated under it, `team-retro`
step 2).

| Change | Archived | Size | Kind | Groups | Files | Estimate USD | Actual USD | Estimate min | Actual min |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-26-add-team-lifecycle | 2026-11-26 | – | team | 4 | 30 | – | 16.17 | – | – |
| 2026-11-26-fix-database-errors | 2026-11-26 | – | other | 5 | 42 | – | 24.84 | – | – |
| 2026-11-27-add-team-profile | 2026-11-27 | – | team | 4 | 27 | – | 12.90 | – | – |
| 2026-11-27-gate-script-coverage | 2026-11-27 | – | other | 3 | 22 | – | 10.57 | – | – |
| 2026-11-27-add-builder-agents | 2026-11-27 | – | team | 5 | 20 | – | 14.96 | – | – |
| 2026-11-27-add-repository-map | 2026-11-27 | – | team | 3 | 7 | – | 7.75 | – | – |
| 2026-11-27-add-work-records | 2026-11-27 | – | other | 4 | 33 | – | 16.46 | – | – |
| 2026-11-27-split-cli-service-store | 2026-11-27 | – | other | 2 | 23 | – | 14.11 | – | 27 |
| 2026-11-27-speed-up-change-turnaround | 2026-11-27 | – | team | 5 | 39 | – | 19.52 | – | – |
| 2026-11-27-add-architecture-method-skills | 2026-11-27 | medium | team | 2 | 30 | 12-20 | 15.49 | 45-90 | 21 |
| 2026-11-27-settle-add-and-due-behavior | 2026-11-27 | large | other | 5 | 75 | 16-27 | 33.92 | 60-120 | 67 |
| 2026-11-27-route-external-reads-through-storage | 2026-11-27 | large | other | 6 | 116 | 25-50 | 32.98 | 70-160 | 57 |
| 2026-11-27-use-sqlite-error-codes | 2026-11-27 | small | other | 1 | 17 | 7-13 | 7.12 | 25-60 | 14 |
| 2026-11-28-fix-lead-commands | 2026-11-28 | large | team | 3 | 26 | 18-35 | 17.85 | 45-100 | 24 |
| 2026-11-28-improve-review-tooling | 2026-11-28 | large | team | 3 | 26 | 14-22 | 15.32 | 20-45 | 18 |
| 2026-11-28-close-qa-runner-gaps | 2026-11-28 | large | other | 5 | 54 | 20-40 | 22.29 | 30-75 | 239 |
| 2026-11-28-choose-workflow-engine | 2026-11-28 | medium | team | 2 | 8 | 8-16 | 7.99 | 20-45 | 14 |
| 2026-11-28-add-workflow-script | 2026-11-28 | large | team | 6 | 30 | 15-25 | 30.30 | 20-50 | 68 |
| 2026-11-28-review-test-suite | 2026-11-28 | medium | team | 4 | 9 | 12-24 | 22.03 | 30-60 | 35 |
| 2026-11-29-tune-test-engineer-briefs | 2026-11-29 | medium | team | 2 | 9 | 10-18 | 8.46 | 20-45 | 16 |
| 2026-11-29-fix-red-ids-and-qa-commands | 2026-11-29 | medium | team | 4 | 23 | 10-18 | 14.40 | 25-50 | 35 |
| 2026-11-29-reopen-and-purge | 2026-11-29 | large | other | 5 | 63 | 35-58 | 28.87 | 55-110 | 65 |
| 2026-11-30-add-task-notifications | 2026-11-30 | large | other | 3 | 52 | 30-52 | 26.41 | 60-120 | 78 |
| 2026-11-30-settle-database-failures | 2026-11-30 | medium | other | 6 | 37 | 20-38 | 17.17 | 40-80 | 115 |
| 2026-11-30-speed-up-test-suite | 2026-11-30 | large | other | 4 | 33 | 26-46 | 13.31 | 40-90 | 46 |
| 2026-11-30-slim-test-layers | 2026-11-30 | large | other | 5 | 20 | 18-32 | 12.16 | 25-60 | 62 |
| 2026-11-30-tidy-test-support | 2026-11-30 | medium | other | 5 | 37 | 16-32 | 13.42 | 40-95 | 57 |
| 2026-11-30-improve-qa-runner | 2026-11-30 | large | other | 3 | 27 | 18-32 | 23.08 | 45-90 | 195 |
| 2026-12-01-polish-cli-wording | 2026-12-01 | large | other | 7 | 82 | 30-52 | 28.23 | 60-120 | 96 |
| 2026-12-01-reschedule-and-duplicate | 2026-12-01 | large | other | 3 | 56 | 25-45 | 24.45 | 60-110 | 90 |
| 2026-12-02-close-spec-gaps | 2026-12-02 | medium | other | 4 | 50 | 12-24 | 18.80 | 25-55 | 75 |
| 2026-12-02-check-hook-startup | 2026-12-02 | small | team | 2 | 7 | 3-8 | 3.79 | 10-25 | 10 |
| 2026-12-02-polish-task-id-form | 2026-12-02 | medium | other | 4 | 34 | 11-24 | 20.61 | 35-75 | 60 |
| 2026-12-02-split-due-expressions | 2026-12-02 | large | other | 2 | 24 | 28-50 | 14.71 | 30-80 | 72 |
| 2026-12-02-choose-notification-channel | 2026-12-02 | medium | team | 1 | 6 | 7-14 | 4.68 | 20-45 | 22 |
| 2026-12-02-speed-up-qa | 2026-12-02 | large | other | 5 | 55 | 20-38 | 26.80 | 70-140 | 63 |
| 2026-12-02-close-spec-review-findings | 2026-12-02 | medium | other | 4 | 34 | 14-28 | 13.62 | 45-90 | 27 |
| 2026-12-02-build-notifier | 2026-12-02 | large | other | 3 | 40 | 22-40 | 23.56 | 70-140 | 62 |
| 2026-12-02-lessons-into-skills | 2026-12-02 | large | team | 2 | 30 | 22-42 | 13.87 | 60-120 | 20 |
| 2026-12-02-add-devops-engineer | 2026-12-02 | large | team | 3 | 47 | 28-48 | 26.06 | 80-150 | 34 |
| 2026-12-03-notebook-analytics | 2026-12-03 | large | other | 4 | 70 | 28-48 | 36.72 | 60-130 | 95 |
| 2026-12-03-add-team-kpis | 2026-12-03 | large | other | 3 | 51 | 18-34 | 28.16 | 45-95 | 90 |
| 2026-12-04-delegate-lead-drafting | 2026-12-04 | large | team | 3 | 40 | 20-38 | 26.40 | 45-100 | 40 |
| 2026-12-04-decide-engine-level-2 | 2026-12-04 | medium | team | 3 | 11 | 10-20 | 7.87 | 30-60 | 17 |
| 2026-12-04-close-spec-review-findings-2 | 2026-12-04 | medium | other | 3 | 21 | 12-26 | 12.69 | 30-75 | 26 |
| 2026-12-04-move-tests-into-areas | 2026-12-04 | large | other | 4 | 235 | 22-40 | 17.51 | 60-120 | 38 |
| 2026-12-05-split-test-sets | 2026-12-05 | medium | other | 3 | 83 | 18-34 | 25.76 | 50-100 | 48 |
| 2026-12-05-separate-team-core | 2026-12-05 | large | team | 3 | 83 | 24-44 | 22.01 | 60-120 | 38 |
| 2026-12-05-move-team-records | 2026-12-05 | large | team | 4 | 84 | 20-38 | 30.32 | 50-110 | 81 |
| 2026-12-07-move-team-scripts | 2026-12-07 | large | other | 4 | 171 | 34-60 | 30.84 | 90-180 | 67 |
| 2026-12-07-publish-on-github | 2026-12-07 | medium | other | 4 | 8 | 10-20 | 8.51 | 40-90 | 28 |
| 2026-12-07-research-team-skills | 2026-12-07 | medium | team | 3 | 4 | 10-20 | 9.98 | 45-90 | 18 |
| 2026-12-07-close-spec-review-findings-3 | 2026-12-07 | medium | other | 3 | 17 | 12-26 | 10.81 | 30-75 | 37 |
| 2026-12-07-add-skill-authoring-skill | 2026-12-07 | medium | team | 2 | 15 | 10-21 | 12.51 | 40-80 | 20 |
| 2026-12-07-add-subject-matter-expert | 2026-12-07 | large | team | 3 | 26 | 25-50 | 19.04 | 100-200 | 24 |
| 2026-12-07-add-team-adoption-skill | 2026-12-07 | large | other | 4 | 55 | 25-50 | 28.61 | 110-220 | 45 |
| 2026-12-08-split-change-lifecycle | 2026-12-08 | large | team | 5 | 38 | 45-80 | 27.56 | 150-270 | 59 |
| 2026-12-08-check-skill-standard | 2026-12-08 | small | team | 3 | 6 | 3-6 | 6.84 | 15-30 | 14 |
| 2026-12-08-calibrate-estimates | 2026-12-08 | medium | other | 3 | 20 | 6-12 | 9.82 | 30-60 | 26 |
| 2026-12-08-offload-verify-checks | 2026-12-08 | small | team | 1 | 5 | 5-9 | 11.33 | 10-15 | 8 |
| 2026-12-08-tune-team-skills | 2026-12-08 | small | team | 1 | 4 | 5-7 | 15.18 | 5-15 | 8 |
| 2026-12-08-research-debugging-skill | 2026-12-08 | small | team | 1 | 2 | 4-7 | 18.09 | 6-12 | 12 |
| 2026-12-09-close-spec-review-findings-4 | 2026-12-09 | medium | other | 2 | 13 | 7-12 | 9.56 | 10-25 | 18 |
| 2026-12-09-improve-user-interviews | 2026-12-09 | small | team | 1 | 14 | 5-10 | 4.33 | 5-15 | 8 |
| 2026-12-09-qa-exact-clock | 2026-12-09 | medium | other | 2 | 23 | 6-9 | 11.12 | 10-20 | 28 |
| 2026-12-09-choose-what-to-start | 2026-12-09 | small | team | 2 | 16 | 4-8 | 11.68 | 10-20 | 25 |
| 2026-12-09-review-test-parametrization | 2026-12-09 | medium | other | 3 | 5 | 9-21 | 20.95 | 20-30 | 37 |
| 2026-12-09-tidy-guard-tests | 2026-12-09 | small | other | 3 | 9 | 5-11 | 9.37 | 15-35 | 22 |
| 2026-12-09-add-performance-review | 2026-12-09 | large | other | 3 | 47 | 17-28 | 39.44 | 15-55 | 70 |
| 2026-12-10-add-code-metrics | 2026-12-10 | large | other | 4 | 47 | 9-26 | 36.02 | 25-50 | 78 |
| 2026-12-10-regroup-spec-requirements | 2026-12-10 | small | other | 2 | 26 | 5-11 | 10.69 | 15-30 | 19 |
| 2026-12-10-clarify-spec-wording | 2026-12-10 | small | other | 2 | 25 | 5-12 | 9.50 | 20-40 | 19 |
| 2026-12-11-explain-numeric-date-refusal | 2026-12-11 | medium | other | 2 | 15 | 7-13 | 10.78 | 20-40 | 25 |
| 2026-12-11-place-show-and-watch-scenarios | 2026-12-11 | small | other | 1 | 5 | 4-10 | 7.08 | 20-40 | 20 |
| 2026-12-11-add-root-cause-method | 2026-12-11 | small | team | 1 | 3 | 5-10 | 6.08 | 15-30 | 13 |
| 2026-12-11-offload-light-lane-verify | 2026-12-11 | small | team | 1 | 2 | 4-8 | 3.47 | 10-20 | 13 |
| 2026-12-11-accept-dotted-year-dates | 2026-12-11 | small | other | 3 | 23 | 4-9 | 15.45 | 20-35 | 30 |
| 2026-12-11-accept-one-digit-date-parts | 2026-12-11 | small | other | 2 | 22 | 5-12 | 11.04 | 20-35 | 23 |
| 2026-12-11-apply-retro-12-proposals | 2026-12-11 | medium | team | 2 | 0 | 16-35 | 9.54 | 55-110 | 20 |
| 2026-12-13-add-security-architect | 2026-12-13 | large | team | 3 | 41 | 25-45 | 35.23 | 55-110 | 2702 |
| 2026-12-13-refine-due-time-refusal | 2026-12-13 | small | other | 2 | 25 | 6-14 | 15.19 | 25-50 | 34 |
| 2026-12-14-investigate-google-calendar | 2026-12-14 | medium | team | 3 | 13 | 18-35 | 21.13 | 70-130 | 73 |
| 2026-12-14-add-agent-logging | 2026-12-14 | large | other | 3 | 50 | 19-26 | 42.05 | 25-40 | 103 |
| 2026-12-14-connect-google-calendar | 2026-12-14 | large | other | 8 | 78 | 16-38 | 67.75 | 30-85 | 143 |
