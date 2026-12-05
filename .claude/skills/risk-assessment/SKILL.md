---
name: risk-assessment
description: How to state, rate and keep a risk - condition and consequence, likelihood and impact on a three-level scale, mitigation, owner, review trigger and status - in the team's risk register. Use when proposing a change, in an architecture review or audit, and when a review finds a risk that outlives the change.
---

# Risk assessment

A risk is something that may go wrong. A known defect is a finding, not a risk, and a
wish is a backlog item.

## A risk statement

"If <condition>, then <consequence> for <driver or user>." The condition is what may
happen; the consequence is what it would cost, named against a driver (a quality
scenario id where one fits) or the user.

## Likelihood

- **low**: no sign it will happen within the next few changes;
- **medium**: it could happen in the next few changes;
- **high**: it is expected unless someone acts.

## Impact

- **low**: an inconvenience the next change absorbs;
- **medium**: a driver's measure is missed, or a change must be redone;
- **high**: data loss, a broken guarantee, or work the user must redo.

## Exposure

Exposure is high for high/high, high/medium and medium/high; medium for medium/medium,
high/low and low/high; low otherwise (likelihood/impact). Rank by exposure, then by
impact. Only medium exposure or higher goes into the G1 brief's Risks line; the rest
stay in the design.

## Mitigation

One of four kinds, with the concrete action and its owner (a role):

- **avoid**: change the plan so the condition cannot happen;
- **reduce**: lower the likelihood or the impact, such as a test, a guard or a smaller
  step;
- **transfer**: give it to someone better placed, such as a backlog item with a trigger
  or a decision for the user;
- **accept**: live with it, and say why.

## Review trigger and status

- The review trigger is the event that makes someone look again, written like a backlog
  trigger.
- Status: open, mitigating, accepted, closed, realized. A realized risk links the defect
  or finding it became.

## The register

- A risk that outlives its change goes to the risk register (map: risk register); one that
  ends with its change stays in that change's design.
- Only the Lead writes entries. A change's own lasting risks are written at PROPOSE and
  shown in the G1 brief; if the user's G1 answer drops one, remove it (it was never
  committed).
- An agent proposes an entry in the register's format; the Lead lists it for the user at
  the next gate, or, outside a change, with the report, and writes it after the user's
  answer.
- A committed entry is closed, never deleted.
