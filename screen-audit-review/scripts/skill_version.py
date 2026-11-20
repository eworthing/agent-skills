#!/usr/bin/env python3
"""Print this skill's version, or the commit and version in force at a past moment.

  skill_version.py                 the version in SKILL.md now
  skill_version.py --at TIMESTAMP  the last commit to this skill at or before TIMESTAMP (ISO 8601,
                                   e.g. a rating's created_at) and the version that commit declared

Read-only. Stdlib and git only. Records made before versioning (2026-11-20) have no version in their
run name; --at maps their created_at to the commit that was in force.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def version_of(text: str) -> str:
    match = re.search(r'^\s*version:\s*"?([^"\n]+)"?', text, re.MULTILINE)
    return match.group(1).strip() if match else "unversioned"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(SKILL_DIR), *args], capture_output=True, text=True, check=True
    ).stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--at", help="ISO 8601 time, e.g. 2026-11-20T08:33:00-06:00")
    args = parser.parse_args(argv)
    if not args.at:
        print(version_of((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")))
        return 0
    if not re.search(r"(Z|[+-]\d\d:?\d\d)$", args.at.strip()):
        print(
            "--at needs a UTC offset (Z or +hh:mm), as ledger created_at values carry",
            file=sys.stderr,
        )
        return 2
    try:
        commit = git("log", "-1", f"--before={args.at}", "--format=%h %cI %s", "--", ".").strip()
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"git history unavailable: {exc}", file=sys.stderr)
        return 2
    if not commit:
        print("no commit to this skill before that time", file=sys.stderr)
        return 1
    sha = commit.split()[0]
    skill_md = git("show", f"{sha}:{SKILL_DIR.name}/SKILL.md")
    print(f"{version_of(skill_md)}  {commit}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
