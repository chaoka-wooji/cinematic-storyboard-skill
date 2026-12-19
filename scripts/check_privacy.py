# SPDX-License-Identifier: GPL-3.0-only
"""Check the Git index for excluded paths and common credential patterns."""

import argparse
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
    "provider token": rb"\b(?:hf_|npm_|glpat-|gsk_|pypi-|sk_live_|rk_live_|xapp-)[\w-]{16,}",
    "signed URL": rb"(?i)[?&](?:sig(?:nature)?|x-amz-signature|x-goog-signature|access_token|token|api_key|authkey)=[^&\s\"'<>]{5,}",
    "session token": rb"\beyJ[\w-]{6,}\.[\w-]{6,}\.[\w-]{8,}",
    "email": rb"(?i)[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,190}\.[a-z]{2,24}\b",
    "phone": rb"(?<!\d)(?:(?:\+?86[ .-]?)?1[3-9]\d[ .-]?\d{4}[ .-]?\d{4}|\+82[ .-]?\d{1,2}[ .-]?\d{3,4}[ .-]?\d{4}|\+1[ .-]?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4})(?!\d)",
    "private location": rb"(?i)(?:/(?:Users|home|workspace|mnt/data)/|[a-z]:\\+Users\\+|file[:]/[/]|sandbox[:]/|libfile_[a-z0-9]{10,})",
    "workspace link": rb"(?i)https?://(?:[\w.-]+\.)?(?:figma\.com|notion\.so|feishu\.cn|docs\.google\.com|drive\.google\.com|chatgpt\.com|oaiusercontent\.com)/\S+",
    "cloud access ID": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "bearer token": rb"(?i)\bbearer[ \t]+[a-z0-9._~+/-]{16,}",
    "embedded password": rb"(?i)\b[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]{1,256}@",
    "credential assignment": (
        rb"""(?i)\b(?:[a-z0-9]+[_-])*(?:api[_-]?key|access[_-]?token|auth[_-]?token|"""
        rb"""token|password|passwd|secret|secret[_-]?value|secret[_-]?access[_-]?key|client[_-]?secret)"""
        rb"""["']?[ \t]*[:=][ \t]*["']?[a-z0-9_+/=.!@~-]{8,}"""
    ),
}
RULES = [(label, re.compile(pattern)) for label, pattern in PATTERNS.items()]


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.PIPE)


def private_identities():
    """Check the effective identities, including overrides, without printing them."""
    for role in ("AUTHOR", "COMMITTER"):
        ident = git("var", "GIT_" + role + "_IDENT")
        if not re.search(rb"<[a-zA-Z0-9+_.-]+@users\.noreply\.github\.com> \d+ [+-]\d{4}\s*$", ident):
            yield role.lower()


def findings(data):
    for label, rule in RULES:
        if rule.search(data):
            yield label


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
        elif mode not in (b"100644", b"100755"):
            problems.add((path, "unexpected symlink or submodule"))
        elif path in excluded:
            problems.add((path, "excluded by staged .gitignore"))
        else:
            data = git("cat-file", "blob", oid.decode("ascii"))
            for label in findings(data):
                problems.add((path, label))
        for label in findings(path):
            problems.add((path, "sensitive filename"))
            break
    return sorted(problems)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--identity", action="store_true", help="Require GitHub noreply identities for local commits")
    args = parser.parse_args()
    try:
        os.chdir(Path(__file__).resolve().parents[1])
        if git("rev-parse", "--show-prefix").strip():
            raise ValueError("Run from the storyboard repository")
        problems = review_index()
        unsafe = list(private_identities()) if args.identity else []
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("Check failed. Verify Git, identity, repository root, and staged .gitignore.", file=sys.stderr)
        return 2
    for path, label in problems:
        display = "[redacted filename]" if any(findings(path)) else repr(os.fsdecode(path))
        print(f"Review {display} ({label})", file=sys.stderr)
    for role in unsafe:
        print(f"Use your GitHub noreply address for the Git {role}. See SECURITY.md.", file=sys.stderr)
    if problems or unsafe:
        return 1
    print("No excluded paths or recognized sensitive patterns in the Git index.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
