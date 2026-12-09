# `rules` Package

Pure-Python spatial and temporal violation rule engine (**Milestones D2 & D5**, zero database or FastAPI dependencies).

## Modules
- [geometry.py](geometry.py): `foot_point(bbox)` returning `((x1 + x2) / 2, y2)` and ray-casting `point_in_polygon(px, py, polygon)` supporting concave polygons and boundary points in normalized `[0.0, 1.0]` space.
- [base.py](base.py): `BaseRule` abstract interface defining `evaluate(tracked_frame, camera_id) -> list[PotentialViolationEvent]`.
- [dwell.py](dwell.py): Deterministic video-PTS dwell tracker (`OUTSIDE -> ACCUMULATING -> TRIGGERED -> COOLDOWN`) keyed per `(camera_id, rule_id, track_id)`; resets cleanly on zone exit or track disappearance on inferred frames.
- [restricted_area.py](restricted_area.py): `RestrictedAreaRule` checks `person` foot-points inside configured polygons (`dwell >= 2.0s` default), emitting `PotentialViolationEvent` (`review_status = PENDING_REVIEW`, UUID `viol_<uuid4>`).
- [no_parking.py](no_parking.py): `NoParkingRule` checks `vehicle` and `motorcycle` base points inside configured polygons while stationary (`displacement < stationary_velocity_threshold` over trailing `1.0s` window) for `dwell >= dwell_time_seconds` (`5.0s` default).
- [engine.py](engine.py): `RuleEngine.from_yaml("config/rules.yaml")` constructs enabled per-camera evaluators and skips disabled/deferred rules cleanly while preserving dwell timers across `inference_ran=False` skipped stride frames.

## Scope Notes & Tests
- **`SMOKING`:** Out of scope / omitted (requires custom `smoking_cue` model training).
- **`HELMET_VIOLATION`:** Skipped unless a manual helmet `.pt` weight file is provided (`RC_HELMET_GATE_01` has `is_enabled: false` in [config/rules.yaml](../config/rules.yaml)).
- **Unit Tests:** `python -m pytest rules/tests` (`10` passing synthetic PTS tests covering concave polygons, dwell state machine transitions, brief transit, sustained stay, cooldown suppression, leaving reset, moving vs. stationary vehicles/motorcycles, and skipped stride frames).
