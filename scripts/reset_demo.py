"""Wipe local SQLite database and generated keyframe/clip artifacts for a clean demo restart."""

from __future__ import annotations

import argparse
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.config import get_settings


def _clean_directory(target_dir: pathlib.Path, *, preserve: tuple[str, ...] = (".gitkeep",)) -> int:
    target_dir.mkdir(parents=True, exist_ok=True)
    removed = 0
    for item in target_dir.iterdir():
        if item.name in preserve:
            continue
        if item.is_file():
            item.unlink()
            removed += 1
    return removed


def reset_demo_state(*, include_outputs: bool = False) -> dict[str, int | list[str]]:
    """Remove local SQLite database files and evidence media while preserving .gitkeep placeholders."""
    settings = get_settings()
    removed_db_files: list[str] = []

    if settings.database_url.startswith("sqlite:///"):
        raw_path = settings.database_url.removeprefix("sqlite:///")
        if raw_path and raw_path != ":memory:":
            db_path = pathlib.Path(raw_path)
            for suffix in ("", "-wal", "-shm"):
                candidate = pathlib.Path(f"{db_path}{suffix}")
                if candidate.exists():
                    candidate.unlink()
                    removed_db_files.append(str(candidate))

    keyframes_removed = _clean_directory(settings.keyframes_dir)
    clips_removed = _clean_directory(settings.clips_dir)
    outputs_removed = _clean_directory(pathlib.Path("outputs")) if include_outputs else 0

    return {
        "db_files_removed": removed_db_files,
        "keyframes_removed": keyframes_removed,
        "clips_removed": clips_removed,
        "outputs_removed": outputs_removed,
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reset SQLite DB and storage/ media for a fresh demo run")
    parser.add_argument(
        "--include-outputs",
        action="store_true",
        help="Also delete annotated MP4s in outputs/",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    report = reset_demo_state(include_outputs=args.include_outputs)
    print("Demo state reset complete:")
    print(f"  DB files removed:   {report['db_files_removed'] or ['(none)']}")
    print(f"  Keyframes removed:  {report['keyframes_removed']}")
    print(f"  Clips removed:      {report['clips_removed']}")
    if args.include_outputs:
        print(f"  Outputs removed:    {report['outputs_removed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
