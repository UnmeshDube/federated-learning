# Round ownership and runtime evaluation

backend.network.Network owns each web study. The separate analytics CLI
has no role in its scheduling. The office freezes model, schedule and roster,
generates a run ID and distributes invitations. A site must accept before
training. A round binds the plan, attempt, state and version through a digest.
The coordinator receives deltas, caps their joint norm at 1, and weights
by registered eligible patient counts among valid contributors.

A strict majority is required. The coordinator tests the candidate on
1,000 independent synthetic cases. Readmission cross-entropy may increase
by at most 5 percent. Stay MAE may increase by at most 0.25 days.
Each SQLite study snapshot contains versions, shares, outcomes and durations.
Rollback changes the active version while leaving the site ledger intact.

## FLARE experiment

Installed nvflare 2.9.1 in a separate environment and exercised
WeightedAggregationHelper.add with changes +0.10, +0.05 and -0.02
against base 0.400. The helper returned the following combined outcomes.

| Supplied weights | Result |
|---|---:|
| Registered counts 400, 600, 1000 | 0.425000 |
| Equal steps 10, 10, 10 | 0.443333 |
| Skewed steps 100, 1, 1 | 0.498333 |
| Registered counts with A repeated | 0.437500 |

The helper alone accepts repeated contributions and applies supplied weights.
This test does not establish the behavior of a provisioned FLARE controller.
Keep the custom runtime until a FLARE workflow passes identity, duplicate,
accounting, transport, quorum and recovery tests with one round owner.
No FLARE security or end-to-end compatibility claim follows from this trial.
