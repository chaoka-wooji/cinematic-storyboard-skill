# SPDX-License-Identifier: GPL-3.0-only
"""Verify packaging against a temporary, isolated Git index."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


@unittest.skipUnless(shutil.which("git"), "Git required for release tests")
class ReleaseTests(unittest.TestCase):
    def test_current_distribution(self):
        root = Path(__file__).resolve().parents[1]
        files = (root / "release-files.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual([name for name in files if Path(name).name.lower().startswith("skill")], ["SKILL.md"])
        self.assertEqual(sum(name.startswith("modules/") for name in files), 9)
        self.assertTrue({"LICENSE", "NOTICE", "viewer/board.html", "scripts/board.py"} <= set(files))
        for name in files:
            if name.endswith(".md"):
                self.assertFalse((root / name).read_text(encoding="utf-8").startswith("> **v1.4 historical reference"), name)

    def test_package_snapshot_and_refuse_unreviewed_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

            def run(*cmd, ok=True):
                result = subprocess.run(cmd, cwd=root, env=env, capture_output=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout

            run("git", "init", "-q")
            (root / "scripts").mkdir()
            paths = [".gitignore", "release-files.txt", "scripts/build_release.py", "scripts/check_privacy.py"]
            for path in paths:
                if path != "release-files.txt":
                    shutil.copyfile(Path(__file__).resolve().parents[1] / path, root / path)
            (root / "release-files.txt").write_text("\n".join(paths) + "\n")
            run("git", "add", "--all")
            (root / ".gitignore").write_text("working copy")
            builder = [sys.executable, "scripts/build_release.py"]
            run(*builder, "first.zip")
            run(*builder, "second.zip")
            self.assertEqual((root / "first.zip").read_bytes(), (root / "second.zip").read_bytes())
            with zipfile.ZipFile(root / "first.zip") as archive:
                self.assertEqual(archive.namelist(), ["storyboard-director/" + p for p in paths])
                self.assertNotEqual(archive.read(archive.namelist()[0]), b"working copy")
            (root / "extra.md").write_text("unapproved draft")
            run("git", "add", "extra.md")
            run(*builder, "blocked.zip", ok=False)
            self.assertFalse((root / "blocked.zip").exists())
            run("git", "rm", "-q", "-f", "extra.md")
            (root / "versions").mkdir()
            old = "versions/SKILL_v1.0.md"
            (root / old).write_text("historical entry")
            (root / "release-files.txt").write_text("\n".join(sorted(paths + [old])) + "\n")
            run("git", "add", "-f", old, "release-files.txt")
            run(*builder, "obsolete.zip", ok=False)
            self.assertFalse((root / "obsolete.zip").exists())
