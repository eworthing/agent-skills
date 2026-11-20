#!/usr/bin/env python3
"""
check_shared_blocks.py — keep text blocks that several skills share identical.

Some skills carry the same Markdown section in more than one file on purpose,
so each skill stands alone when installed. This check extracts each shared
section (from its heading line up to the next heading of the same or a higher
level) from every listed file and fails when the copies differ.

Usage:
    check_shared_blocks.py            # check every block in SHARED_BLOCKS
    check_shared_blocks.py --list     # print the blocks and files checked

Exit codes (same discipline as sync_common.py --check):
    0  every shared block is identical in every file
    1  a block differs between files, or a file lacks the block
    2  plumbing error (a listed file is missing or unreadable)
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

# heading prefix -> files that must carry an identical copy of that section
SHARED_BLOCKS: dict[str, tuple[str, ...]] = {
    "## Safety and authorisation (shared block": (
        "screen-audit-capture/references/safety-and-authorisation.md",
        "screen-audit-review/references/safety-and-authorisation.md",
    ),
}


def extract_section(text: str, heading_prefix: str) -> str | None:
    """Return the section starting at the line that begins with heading_prefix."""
    lines = text.splitlines()
    level = len(heading_prefix) - len(heading_prefix.lstrip("#"))
    for start, line in enumerate(lines):
        if line.startswith(heading_prefix):
            end = len(lines)
            for i in range(start + 1, len(lines)):
                stripped = lines[i].lstrip("#")
                hashes = len(lines[i]) - len(stripped)
                if 0 < hashes <= level and stripped.startswith(" "):
                    end = i
                    break
            return "\n".join(lines[start:end]).rstrip() + "\n"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--list", action="store_true", help="print the blocks and files checked")
    args = parser.parse_args(argv)

    if args.list:
        for heading, files in SHARED_BLOCKS.items():
            print(heading)
            for name in files:
                print(f"  {name}")
        return 0

    failed = False
    for heading, files in SHARED_BLOCKS.items():
        copies: dict[str, str] = {}
        for name in files:
            path = REPO_ROOT / name
            try:
                text = path.read_text(encoding="utf-8")
            except OSError as exc:
                print(f"check_shared_blocks: cannot read {name}: {exc}", file=sys.stderr)
                return 2
            section = extract_section(text, heading)
            if section is None:
                print(f"check_shared_blocks: {name} has no section starting {heading!r}")
                failed = True
                continue
            copies[name] = section
        names = list(copies)
        for other in names[1:]:
            if copies[other] != copies[names[0]]:
                failed = True
                print(f"check_shared_blocks: {heading!r} differs between {names[0]} and {other}:")
                sys.stdout.writelines(
                    difflib.unified_diff(
                        copies[names[0]].splitlines(keepends=True),
                        copies[other].splitlines(keepends=True),
                        fromfile=names[0],
                        tofile=other,
                    )
                )
    if not failed:
        print(f"check_shared_blocks: {len(SHARED_BLOCKS)} shared block(s) identical")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
