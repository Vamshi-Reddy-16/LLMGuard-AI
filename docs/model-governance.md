# Model governance

Candidate models enter `candidate` and require explicit validation before
`validated`, then an authorized transition to `active` or `shadow`. Metrics
missing from a gate are not treated as passing. Transitions are recorded with
actor, reason and timestamp. Lifecycle state is independent of agent/tool
permissions; model predictions never activate or authorize tools.
