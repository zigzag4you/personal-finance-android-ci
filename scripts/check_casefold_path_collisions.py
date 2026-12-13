#!/usr/bin/env python3
"""Reject source trees that cannot be checked out on case-insensitive filesystems."""
from __future__ import annotations

from collections import defaultdict
import subprocess
import sys
import unicodedata


def find_casefold_collisions(paths: list[str]) -> list[list[str]]:
    groups: dict[str, set[str]] = defaultdict(set)
    for path in paths:
        key = unicodedata.normalize("NFC", path).casefold()
        groups[key].add(path)
    return sorted(
        [sorted(group) for group in groups.values() if len(group) > 1],
        key=lambda group: group[0],
    )


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1]:
        print("usage: check_casefold_path_collisions.py <source-sha>", file=sys.stderr)
        return 2
    source_sha = sys.argv[1]
    result = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", source_sha],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        print(f"::error::Unable to list source tree for pinned SHA {source_sha}.")
        print(result.stderr.strip(), file=sys.stderr)
        return result.returncode or 2
    paths = result.stdout.splitlines()
    collisions = find_casefold_collisions(paths)
    if collisions:
        for group in collisions:
            print("::error::Case-insensitive path collision: " + " <> ".join(group))
        return 1
    print(f"CASEFOLD_PATH_SUMMARY source_sha={source_sha} paths={len(paths)} collisions=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
