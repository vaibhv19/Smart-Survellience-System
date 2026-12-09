"""Verify all Markdown links under docs/ are relative and resolve to existing files."""

from __future__ import annotations

import pathlib
import re
import sys
from urllib.parse import unquote

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^\s*```")
INLINE_CODE_RE = re.compile(r"`[^`]+`")


def check_docs(docs_root: pathlib.Path) -> tuple[int, int, list[str]]:
    """Scan all .md files under docs_root and return (files, links, errors)."""
    md_files = sorted(docs_root.rglob("*.md"))
    total_links = 0
    errors: list[str] = []

    for md_path in md_files:
        in_fence = False
        lines = md_path.read_text(encoding="utf-8").splitlines()
        for line_no, raw_line in enumerate(lines, start=1):
            if FENCE_RE.match(raw_line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue

            cleaned = INLINE_CODE_RE.sub("", raw_line)
            for match in LINK_RE.finditer(cleaned):
                target = match.group(1).strip()
                if not target or target.startswith("#"):
                    continue
                if target.startswith(("http://", "https://", "mailto:")):
                    continue

                total_links += 1
                if target.startswith("file://") or re.match(r"^[A-Za-z]:[/\\]", target):
                    errors.append(f"{md_path}:{line_no}: absolute link '{target}'")
                    continue

                rel_target = unquote(target.split("#", 1)[0])
                if not rel_target:
                    continue
                resolved = (md_path.parent / rel_target).resolve()
                if not resolved.exists():
                    errors.append(
                        f"{md_path}:{line_no}: broken relative link '{target}' -> {resolved}"
                    )

    return len(md_files), total_links, errors


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    docs_root = repo_root / "docs"
    if not docs_root.is_dir():
        print(f"ERROR: docs directory not found at {docs_root}", file=sys.stderr)
        return 2

    files_checked, links_checked, errors = check_docs(docs_root)
    print(f"Checked {files_checked} markdown files and {links_checked} local links.")
    if errors:
        print(f"Found {len(errors)} link error(s):", file=sys.stderr)
        for err in errors:
            print(f"  {err}", file=sys.stderr)
        return 1

    print("OK: 0 absolute file:/// links and 0 broken relative links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
