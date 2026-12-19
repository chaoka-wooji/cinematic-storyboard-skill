# SPDX-License-Identifier: GPL-3.0-only
"""Build an installable ZIP from a checked snapshot of the Git index."""
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

if __package__:
    from .check_privacy import git, review_index
else:
    from check_privacy import git, review_index


# Exact source-only paths. A new file in any of these directories must be reviewed.
SOURCE_ONLY = {
    ".github/workflows/verify.yml",
    "ai-generation/05-text-to-image.md",
    "ai-generation/06-image-to-video.md",
    "story-framework/01-macro-timeline.md",
    "story-framework/02-meso-scenes.md",
    "story-framework/03-micro-shots.md",
    "visual-design/04-visual-bible.md",
}


def build(output):
    if review_index():
        raise ValueError("Review findings with scripts/check_privacy.py before packaging")
    expected = git("show", ":release-files.txt").decode("utf-8").splitlines()
    if not expected or expected != sorted(set(expected)):
        raise ValueError("The release manifest must contain unique, sorted paths")
    files = {}
    for item in git("ls-files", "--stage", "-z").split(b"\0"):
        if item:
            info, name = item.split(b"\t", 1)
            mode, oid, _ = info.split()
            files[name.decode("utf-8")] = (mode, oid)
    for name in expected:
        path = Path(name.lower())
        if "versions" in path.parts or (path.name.startswith(("skill_", "skill-", "skill."))
                                       and path.suffix == ".md" and name != "SKILL.md"):
            raise ValueError("Keep archived skill entries in Git tags only")
    if set(files) - SOURCE_ONLY != set(expected):
        raise ValueError("Review the difference between indexed files and release-files.txt")
    with zipfile.ZipFile(output, "x") as archive:
        for name in expected:
            mode, oid = files[name]
            entry = zipfile.ZipInfo("storyboard-director/" + name)
            entry.create_system = 3
            entry.external_attr = int(mode, 8) << 16
            archive.writestr(entry, git("cat-file", "blob", oid.decode("ascii")),
                             compress_type=zipfile.ZIP_DEFLATED)
    print(hashlib.sha256(output.read_bytes()).hexdigest(), " " + output.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.absolute()
    try:
        os.chdir(Path(__file__).resolve().parents[1])
        if git("rev-parse", "--show-prefix").strip():
            raise ValueError("Run from the storyboard repository")
        tree = git("write-tree").decode("ascii").strip()
        with tempfile.TemporaryDirectory() as folder:
            os.environ["GIT_INDEX_FILE"] = str(Path(folder) / "index")
            git("read-tree", tree)
            build(output)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        print("Packaging failed.", exc if isinstance(exc, ValueError) else
              "Check the Git index, manifest and destination. Use a new output path.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
