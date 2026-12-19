# SPDX-License-Identifier: GPL-3.0-only
"""Exercise ignore rules and staged-file checks in an isolated local repository."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("git"), "Git required for index tests")
class PrivacyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-q")
        (self.repo / "scripts").mkdir()
        for path in (".gitignore", "scripts/check_privacy.py"):
            shutil.copyfile(ROOT / path, self.repo / path)
        self.git("add", ".gitignore", "scripts/check_privacy.py")

    def git(self, *args):
        return subprocess.check_output(["git", *args], env=self.env, cwd=self.repo)

    def check_index(self, expected):
        result = subprocess.run([sys.executable, "scripts/check_privacy.py"], cwd=self.repo,
                                env=self.env, capture_output=True)
        self.assertEqual(result.returncode, expected)
        return result.stderr

    def test_private_paths_and_public_exceptions(self):
        hidden = [
            ".env", ".env.production", "foo/.env.example", "foo/.env.test.local",
            "foo/.aws/credentials", ".ssh/id_ed25519", "keys/server.pem", "API_KEY.txt",
            "accounts/token.txt", "local/secrets.env", ".npmrc", "samples/client_secret.txt",
            "docs/personal-knowledge/story.md", "nested/knowledge-base/idea.md",
            "work/user-profile.txt", "work/user_profiles/data.md", "private-research/notes.md",
            "data/research_data/interview.txt", "private/notes.md", "personal/notes.md",
            "\u4e2a\u4eba\u77e5\u8bc6\u5e93/notes.md", "\u7528\u6237\u753b\u50cf.md",
            "\u79c1\u6709\u7814\u53d1\u6570\u636e/notes.md",
            "projects/story.md", "client/outputs/demo.md", "frames/S01.png",
            "preview.html", "board-reviewed.json", "review.CSV", "board.JSON",
            "viewer/local.html", "examples/key/private.json", "data.sqlite", "recording.har",
            "archive.zip", "story.md.bak", "access.log", "sub/.config/gcloud/config",
        ]
        public = [
            "LICENSE", "NOTICE", "README.md", "SKILL.md", ".env.example", "knowledge/art.md",
            "modules/04-art.md", "viewer/board.html", "scripts/board.py", "tests/test_board.py",
            "examples/key/board.json", "examples/pulse/board.json", "examples/loop/board.json",
            "examples/tennis-girl/README.md", "schemas/board.md", ".github/workflows/test.yml",
        ]
        for name in hidden + public:
            path = self.repo / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text("fixture", encoding="utf-8")
        self.git("add", "--all")
        tracked = set(self.git("ls-files", "-z").decode("utf-8").split("\0"))
        self.assertFalse(tracked.intersection(hidden))
        self.assertTrue(set(public).issubset(tracked))
        self.check_index(0)

    def test_forced_add_and_unstaged_policy_change(self):
        (self.repo / ".env").write_text("fixture")
        self.git("add", "-f", ".env")
        (self.repo / ".gitignore").write_text("")
        self.assertIn(b"excluded by staged", self.check_index(1))

    def test_detect_staged_content_without_echoing_it(self):
        path = self.repo / "notes with spaces.md"
        samples = [
            "sk-" + "z" * 32, "ghp_" + "z" * 36, "AKIA" + "Z" * 16,
            "Bearer " + "b" * 20, "-----BEGIN " + "PRIVATE KEY-----",
            "https://user:" + "p" * 12 + "@example.invalid/",
            '"api_key": "' + "x" * 15 + '"',
        ]
        path.write_text("\n".join(samples))
        self.git("add", path.name)
        path.write_text("safe working copy")
        errors = self.check_index(1)
        self.assertIn(path.name.encode(), errors)
        for label in (b"API token", b"cloud access ID", b"bearer token", b"private key",
                      b"embedded password", b"credential assignment"):
            self.assertIn(label, errors)
        for sample in samples:
            self.assertNotIn(sample.encode(), errors)
        self.git("add", path.name)
        self.check_index(0)

    def test_missing_policy_fails_closed(self):
        self.git("rm", "--cached", ".gitignore")
        self.check_index(2)
