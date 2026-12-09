# `vision` Package

Implemented and verified (**Milestone D1** + Intel Core Ultra 5 125H hardware adaptation).

## Modules
- [video_source.py](video_source.py): Opens pre-recorded `.mp4` files with OpenCV and yields deterministic `(frame_index, pts_ms, frame)` where `pts_ms = (frame_index / native_fps) * 1000.0` (zero wall-clock timing).
- [detector_tracker.py](detector_tracker.py): Loads [config/inference.yaml](../config/inference.yaml) (`backend: pytorch | openvino`, `device`, `imgsz`, `frame_stride`, `model` — no CUDA paths), runs pretrained YOLOv8 + Ultralytics ByteTrack (`bytetrack.yaml`), maps COCO classes (`person`, `motorcycle`, `car`/`bus`/`truck -> vehicle`), skips inference on intermediate stride frames while advancing `frame_index` and `pts_ms`, and emits normalized `[0.0, 1.0]` `DetectionBatch`, `TrackedBatch`, and `TrackedFrame` (`TrackedObject` with bottom-center `foot_point_normalized`).
- [debug_draw.py](debug_draw.py): Draws normalized bounding boxes, track IDs, confidence scores, foot-points, and translucent configured rule polygons (`draw_zone_polygons`, `draw_tracked_objects`, `annotate_frame`).

## Related Scripts & Tests
- **Zone Coordinate Picker:** `python scripts/pick_zone.py --video data/videos/corridor_test_01.mp4`
- **Annotated Video Demo:** `python scripts/run_vision_demo.py --video data/videos/corridor_test_01.mp4` (`outputs/corridor_test_01_annotated.mp4`)
- **OpenVINO Export & Benchmark:** `python scripts/export_openvino.py` and `python scripts/benchmark_fps.py --video data/videos/corridor_test_01.mp4`
- **Unit Tests:** `python -m pytest vision/tests` (`10` passing tests covering config validation, stride PTS progression, OpenVINO resolution, synthetic normalization, empty frames, OpenCV MP4 reading, debug drawing, and YAML polygon formatting)
