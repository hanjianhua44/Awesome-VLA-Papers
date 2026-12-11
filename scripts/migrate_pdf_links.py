"""Rewrite published arXiv paper links to direct PDF endpoints."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
ARXIV_ABS_RE = re.compile(
    r"https?://(?:www\.)?arxiv\.org/abs/(\d{4}\.\d{4,5}(?:v\d+)?)",
    re.I,
)


def published_files() -> list[Path]:
    files = list(ROOT.rglob("*.md"))
    files.extend([
        ROOT / "data" / "papers.yaml",
        ROOT / "data" / "papers_raw.json",
    ])
    return sorted(
        path for path in files
        if path.exists() and ".git" not in path.parts
    )


def migrate(check: bool = False) -> tuple[int, int]:
    changed_files = 0
    changed_links = 0
    for path in published_files():
        original = path.read_text(encoding="utf-8")
        updated, count = ARXIV_ABS_RE.subn(
            r"https://arxiv.org/pdf/\1",
            original,
        )
        if not count:
            continue
        changed_files += 1
        changed_links += count
        if not check:
            path.write_text(updated, encoding="utf-8")
    return changed_files, changed_links


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail when published files still contain arXiv abstract links.",
    )
    args = parser.parse_args()
    files, links = migrate(check=args.check)
    if args.check and links:
        raise SystemExit(
            f"{links} arXiv abstract links remain across {files} published files"
        )
    action = "Found" if args.check else "Rewrote"
    print(f"{action} {links} links across {files} files")


if __name__ == "__main__":
    main()
