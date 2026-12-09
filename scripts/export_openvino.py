"""Export a YOLOv8 model to OpenVINO format under models/ using config/inference.yaml."""

from __future__ import annotations

import argparse
import pathlib
import shutil
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from vision.detector_tracker import load_inference_config, resolve_openvino_model_dir


def export_openvino(
    config_path: pathlib.Path,
    model_override: str | None = None,
    imgsz_override: int | None = None,
    output_dir_override: pathlib.Path | None = None,
) -> pathlib.Path:
    """Export configured YOLO weights to OpenVINO IR directory inside models/."""
    from ultralytics import YOLO

    cfg = load_inference_config(config_path)
    model_name = model_override or cfg.model
    imgsz = imgsz_override or cfg.imgsz
    models_dir = output_dir_override or pathlib.Path(cfg.models_dir)
    models_dir.mkdir(parents=True, exist_ok=True)

    target_dir = resolve_openvino_model_dir(model_name, models_dir)
    yolo = YOLO(model_name)
    exported_path = pathlib.Path(yolo.export(format="openvino", imgsz=imgsz))

    if exported_path.resolve() != target_dir.resolve():
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.move(str(exported_path), str(target_dir))

    return target_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Export YOLOv8 model to OpenVINO IR under models/.")
    parser.add_argument("--config", type=pathlib.Path, default=pathlib.Path("config/inference.yaml"))
    parser.add_argument("--model", type=str, default=None, help="Override model path/name from config.")
    parser.add_argument("--imgsz", type=int, default=None, help="Override export image size from config.")
    parser.add_argument("--output-dir", type=pathlib.Path, default=None, help="Target models directory.")
    args = parser.parse_args()

    out_dir = export_openvino(
        config_path=args.config,
        model_override=args.model,
        imgsz_override=args.imgsz,
        output_dir_override=args.output_dir,
    )
    print(f"Exported OpenVINO model to: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
