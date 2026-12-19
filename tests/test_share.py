# SPDX-License-Identifier: GPL-3.0-only
"""Inspect the complete preview, including the embedded report and image bytes."""
import base64
import json
import re
import subprocess
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path

try:
    from PIL import Image, PngImagePlugin
except ImportError:
    Image = None

ROOT = Path(__file__).resolve().parents[1]


class ShareTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.board = json.loads((ROOT / "examples/key/board.json").read_text(encoding="utf-8"))
        self.output = self.root / "preview.html"

    def export(self, *options, success=True):
        source = self.root / "source.json"
        source.write_text(json.dumps(self.board), encoding="utf-8")
        result = subprocess.run([sys.executable, str(ROOT / "scripts/board.py"), str(source),
                                 "--html", str(self.output), *options], capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result.stderr if not success else self.output.read_text(encoding="utf-8")

    @staticmethod
    def payload(html, name="data"):
        return json.loads(re.search(r'<script id="' + name + r'" [^>]+>(.*?)</script>', html).group(1))

    def test_hidden_fields_are_absent_from_source(self):
        sentinel = "INTERNAL_ONLY_132"
        self.board.update(title=sentinel, state={"notes": sentinel})
        self.board["assets"]["A"] = sentinel
        self.board["scenes"][0]["title"] = sentinel
        first = self.board["shots"][0]
        first.update(image=sentinel, video=sentinel, purpose=sentinel, sound=sentinel,
                     review=sentinel, hold=sentinel, custom=sentinel,
                     dialogue=[[0, 100, "Speaker", sentinel]])
        first["transition"]["cut"] = sentinel
        self.assertIn(sentinel, self.export())
        self.output.unlink()
        preview = self.export("--share")
        self.assertNotIn(sentinel, preview)
        self.assertIn("CLIENT PREVIEW", preview)
        self.assertNotIn("dialogue", self.payload(preview)["shots"][0])
        self.output.unlink()
        public = self.payload(self.export("--share", "--share-dialogue"))
        self.assertEqual(public["shots"][0]["dialogue"], first["dialogue"])

    def test_selection_rebuilds_timing_and_analysis(self):
        html = self.export("--share", "--share-shots", "S04,S02")
        shots = self.payload(html)["shots"]
        self.assertEqual([s["id"] for s in shots], ["S02", "S04"])
        self.assertEqual(shots[0]["start_ms"], 0)
        self.assertEqual(shots[1]["start_ms"], shots[0]["end_ms"])
        self.assertEqual(shots[0]["transition"]["to"], "S04")
        self.assertIsNone(shots[1]["transition"])
        self.assertEqual(set(self.payload(html, "analysis")["frames"]), {"S02", "S04"})

    def test_refuse_unsafe_content_and_ambiguous_exports(self):
        for options in (("--share-dialogue",), ("--share", "--report", str(self.root / "report.json")),
                        ("--share", "--share-shots", ""), ("--share", "--share-shots", "S02,S02"),
                        ("--share", "--share-shots", "S99")):
            self.export(*options, success=False)
        for field in ("person" + "@example.invalid", "https://example.invalid/test", "138" + "0"*8):
            self.board["shots"][0]["beats"][0][1] = field
            self.assertNotIn(field.encode(), self.export("--share", success=False))
        self.assertFalse(self.output.exists())
        self.assertFalse((self.root / "report.json").exists())

    def test_never_reuse_existing_preview(self):
        self.output.write_text("original")
        self.export("--share", success=False)
        self.assertEqual(self.output.read_text(), "original")

    def test_invalid_image_fails_closed(self):
        (self.root / "S01.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"invalid")
        self.export("--share", "--frames", str(self.root), success=False)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(Image, "Install Pillow for image tests")
    def test_metadata_and_unselected_frames_removed(self):
        info = PngImagePlugin.PngInfo()
        info.add_text("Comment", "METADATA_X")
        im = Image.new("RGBA", (3, 2), (120, 0, 0, 0))
        im.save(self.root / "S01.png", pnginfo=info)
        exif = im.getexif()
        exif[315] = "METADATA_X"
        im.convert("RGB").save(self.root / "S01-end.jpg", exif=exif)
        (self.root / "S02.png").write_bytes(b"unselected")
        embedded = self.payload(self.export("--share", "--share-shots", "S01",
                                            "--frames", str(self.root)), "embedded")
        self.assertEqual(set(embedded), {"S01", "S01-end"})
        for key, data in embedded.items():
            raw = base64.b64decode(data.split(",")[1])
            self.assertNotIn(b"METADATA_X", raw)
            with Image.open(BytesIO(raw)) as rebuilt:
                self.assertEqual(rebuilt.format, "PNG")
                self.assertFalse(rebuilt.info)
                if key == "S01":
                    self.assertEqual(rebuilt.getpixel((0, 0)), (255, 255, 255))
