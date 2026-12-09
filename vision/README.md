# `vision` Package

Implemented in **Milestone D1** of [solo-demo-plan.md](../docs/04_IMPLEMENTATION_PLAN/solo-demo-plan.md):
- `.mp4` frame reader with deterministic `pts_timestamp_ms`
- Pretrained COCO YOLOv8 (`person`, `motorcycle`, `car`/`bus`/`truck` -> `vehicle`)
- Ultralytics built-in ByteTrack (`model.track(..., tracker="bytetrack.yaml")`)
- Contract 1 & Contract 2 normalized output adapters (`[0.0, 1.0]`)
