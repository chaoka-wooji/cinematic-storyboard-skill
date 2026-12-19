# SPDX-License-Identifier: GPL-3.0-only
import csv
import json
import re
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.board import cell, export_csv, export_html, unique_object, validate

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BoardTests(unittest.TestCase):
    def setUp(self):
        self.board = json.loads(read("examples/pulse/board.json"))
        self.shots = self.board["shots"]

    def test_examples(self):
        validate(self.board)
        loop = json.loads(read("examples/loop/board.json"))
        validate(loop)
        self.assertTrue(loop["loop"])
        loop["shots"][0].pop("transition")
        with self.assertRaisesRegex(ValueError, "transition"):
            validate(loop)

    def test_invalid_edits(self):
        for index, field, value in [
            (1, "id", "S01"), (1, "start_ms", 2401), (1, "start_ms", 2399),
            (2, "assets", ["unknown"]), (2, "assets", ["BG", "BG"]),
            (0, "beats", [[2401, "too long"]]), (0, "beats", [[1200, "a"], [1200, "b"], [2400, "c"]]),
            (0, "transition", {"to": "S03", "anchor": "a", "cut": "b"}),
            (3, "transition", {"to": "S01"}), (1, "image", " "), (3, "video", None),
            (0, "start_ms", False), (3, "end_ms", 8200),
        ]:
            with self.subTest(index=index, field=field, value=value):
                board = deepcopy(self.board)
                board["shots"][index][field] = value
                with self.assertRaises(ValueError):
                    validate(board)
        self.board["duration_ms"] += 1
        with self.assertRaisesRegex(ValueError, "Actual duration"):
            validate(self.board)

    def test_partial(self):
        del self.shots[1]["image"]
        with self.assertRaisesRegex(ValueError, "image"):
            validate(self.board)
        self.board["coverage"] = "board"
        validate(self.board)

    def test_local_retime(self):
        original = deepcopy(self.shots)
        changed = self.shots[2]
        changed["beats"] = [[1800, "Enlarge the twelve dots in sequence"], [2900, "Eleven dots exit"], [4300, "Hold"]]
        changed["sound"] = "0–1800 ms, one woodblock strike every 150 ms, then silence"
        changed["video"] = "Relay across twelve dots at 150 ms each, exit over 1100 ms, hold for 1400 ms"
        validate(self.board)
        self.assertEqual([s["id"] for s, old in zip(self.shots, original) if s != old], ["S03"])
        self.assertEqual(self.shots[1]["transition"]["to"], "S03")
        self.assertEqual(changed["transition"]["to"], "S04")

    def test_export(self):
        self.board["title"] = "</script><script>alert(0)</script>"
        self.shots[0]["purpose"] = "=1+1"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "board.html"
            export_html(self.board, path)
            html = path.read_text(encoding="utf-8")
            self.assertNotIn(self.board["title"], html)
            data = html.split('type="application/json">')[1].split("</script>")[0]
            self.assertEqual(json.loads(data), self.board)
            export_csv(self.board, path.with_suffix(".csv"))
            with path.with_suffix(".csv").open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[1][3], "'=1+1")
            self.assertEqual(cell(" \t+1"), "' \t+1")

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            json.loads('{"id": "a", "id": "b"}', object_pairs_hook=unique_object)

    def test_legacy_example(self):
        path = "examples/tennis-girl/"
        data = read(path + "03-micro-shots.md")
        rows = re.findall(r"^\| (\d+) \|.*\| (\d+)s \|$", data, re.M)
        self.assertEqual([int(k) for k, _ in rows], list(range(1, 59)))
        self.assertEqual(sum(int(s) for _, s in rows), 180)
        scenes = data.split("### Section ")[1:]
        self.assertEqual(len(scenes), 17)
        for scene in scenes:
            times = re.findall(r"^\| \d+ \|.*\| (\d+)s \|$", scene, re.M)
            self.assertEqual(sum(map(int, times)), int(re.search(r"Subtotal: (\d+)s", scene)[1]))
        for name, count in [("05-text-to-image.md", 16), ("06-image-to-video.md", 11)]:
            shots = re.findall(r"^### .*?Shot (\d+)", read(path + name), re.M)
            self.assertEqual(len(shots), count)
            self.assertEqual(len(set(shots)), count)

    def test_docs(self):
        for path in ROOT.rglob("*.md"):
            if "versions" in path.parts:
                continue
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if not link.startswith(("http", "#")):
                    self.assertTrue((path.parent / link.split("#")[0]).exists(), (path, link))
        styles = (ROOT / "visual-design/styles/general").glob("*.md")
        self.assertEqual(sum(len(re.findall(r"^\| ", p.read_text(encoding="utf-8"), re.M))-1 for p in styles), 25)
