---
paths:
  - "openspec/**"
---

# Writing OpenSpec artifacts

- Specs describe observable behavior only: no class names, libraries or SQL.
  If the implementation can change without changing what users see, it is not
  spec content.
- Write each scenario so it becomes one Gherkin scenario of the same name.
  Scenario names are unique across all specs (the traceability key).
- A MODIFIED requirement replaces its block whole and must keep every existing
  scenario under the same name; OpenSpec refuses one that drops a scenario.
  Add scenarios with ADDED requirements instead.
- Tooling and documentation changes set `skip_specs: true` in `.openspec.yaml`.
- Tasks are ordered contract-first; each says which tests it makes pass; tests
  and docs are never left for a final group.
- Designs state the test strategy per layer, the lint tools and coverage floor,
  the package tree, and why any new abstraction has two uses.
- Before archiving, run every gate in `CLAUDE.md` and report the results.
