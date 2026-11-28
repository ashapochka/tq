# Spec review: known and accepted

Findings of the spec reviewer that the user declined: the spec is right as it is. The
spec reviewer is given this file and does not report a finding with the same spec,
requirement and category as an entry. The Lead adds an entry when the user declines a
finding (the spec-review command, step 4); a deferred finding becomes a backlog item
instead. `tests/unit/test_spec_review_records.py` checks every entry: its spec and
requirement must exist, and its quote must still stand in that requirement, so an entry
whose text was rewritten fails the gates until it is removed or renewed.

An entry, numbered from A-01 in order, goes under Entries in this shape (shown indented
here, so the check does not read it as an entry):

    ### A-01 <short title>
    - spec: `openspec/specs/<capability>/spec.md`
    - requirement: <the heading text after "Requirement: ", or "whole spec">
    - category: <one of the spec reviewer's eight categories>
    - quote: "<exact text from that requirement, or from anywhere in the spec for whole spec>"
    - reason: <why the user accepts it, in the user's words where given>
    - declined: YYYY-MM-DD, `docs/reviews/spec-review/<report>.md` F-nn

Remove the "No entry yet." line when the first entry is added.

## Entries

No entry yet.
