"""One-command backend launcher for the solo surveillance demo.

Seeds the SQLite WAL database and auto-starts the background video processing pipeline
on configured cameras (default looping). Start the Vite UI separately via `cd frontend && npm run dev`.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

import uvicorn

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Start the surveillance demo backend + pipeline loop")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    parser.add_argument(
        "--no-loop",
        action="store_true",
        help="Run each configured camera video once instead of looping continuously",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    os.environ["AUTO_START_PIPELINE"] = "true"
    os.environ["PIPELINE_LOOP_VIDEO"] = "false" if args.no_loop else "true"

    print(f"Starting demo backend at http://{args.host}:{args.port} (API docs: /docs)")
    print(f"Pipeline auto-start: enabled | loop_video={os.environ['PIPELINE_LOOP_VIDEO']}")
    print("Start the frontend in another terminal: cd frontend && npm run dev")

    uvicorn.run(
        "backend.app:app",
        host=args.host,
        port=args.port,
        log_level="info",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
