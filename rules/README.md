# `rules` Package

Implemented in **Milestones D2 & D5** of [solo-demo-plan.md](../docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md):
- Ray-casting point-in-polygon and PTS-based dwell accumulator
- `RESTRICTED_AREA` (`person` foot-point dwell `>= 2.0s`)
- `NO_PARKING` (`vehicle`/`motorcycle` stationary dwell `>= 5.0s`)
- Optional `HELMET_VIOLATION` (only if manual helmet weights are provided)
- Emits validated Contract 5 `PotentialViolationEvent` payloads
