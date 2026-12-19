# SPDX-License-Identifier: GPL-3.0-only
"""Check the Git index for excluded paths and common credential patterns."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


# Match recognizable formats and literal assignments. Never print a matched line.
PATTERNS = {
    "private key": rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----",
    "API token": rb"\b(?:sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|xox[baprs]-[A-Za-z0-9-]{16,}|AIza[A-Za-z0-9_-]{35})",
    "cloud access ID": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "bearer token": rb"(?i)\bbearer[ \t]+[a-z0-9._~+/-]{16,}",
    "embedded password": rb"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]{1,256}@",
    "credential assignment": (
        rb"""(?i)\b(?:[a-z0-9]+[_-])*(?:api[_-]?key|access[_-]?token|auth[_-]?token|"""
        rb"""token|password|passwd|secret|secret[_-]?access[_-]?key|client[_-]?secret)"""
        rb"""["']?[ \t]*[:=][ \t]*["']?[a-z0-9_+/=.!@~-]{8,}"""
    ),
}
RULES = [(label, re.compile(pattern)) for label, pattern in PATTERNS.items()]


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.PIPE)


def review_index():
    # Read the staged policy and blobs, including files unchanged since HEAD.
    # A clean working copy must never mask a secret already in the index.
    with tempfile.TemporaryDirectory() as tmp:
        policy = Path(tmp) / "rules"
        policy.write_bytes(git("show", ":.gitignore"))
        excluded = set(git("ls-files", "-ci", "-z", "--exclude-from=" + str(policy)).split(b"\0"))
    entries = git("ls-files", "--stage", "-z").split(b"\0")
    problems = set()
    for entry in entries:
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, oid, stage = meta.split()
        if stage != b"0":
            problems.add((path, "unmerged index entry"))
        elif path in excluded:
            problems.add((path, "excluded by staged .gitignore"))
        elif mode != b"160000":  # A submodule entry points to a commit, not a file.
            data = git("cat-file", "blob", oid.decode("ascii"))
            for label, rule in RULES:
                if rule.search(data):
                    problems.add((path, label))
    return sorted(problems)


def main():
    try:
        os.chdir(Path(__file__).resolve().parents[1])
        if git("rev-parse", "--show-prefix").strip():
            raise ValueError("Run from the storyboard repository")
        problems = review_index()
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("Check failed. Verify Git, repository root, and staged .gitignore.", file=sys.stderr)
        return 2
    for path, label in problems:
        print(f"Review {os.fsdecode(path)!r} ({label})", file=sys.stderr)
    if problems:
        return 1
    print("No excluded paths or recognized credential patterns in the Git index.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
