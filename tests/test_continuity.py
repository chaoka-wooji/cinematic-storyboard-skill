# SPDX-License-Identifier: GPL-3.0-only
import base64
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.board import export_html, load_frames, validate
from scripts.continuity import frame_plan


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        fixture = Path(__file__).resolve().parents[1] / "examples/key/board.json"
        self.board = json.loads(fixture.read_text(encoding="utf-8"))

    def test_review_points(self):
        before = deepcopy(self.board)
        r = validate(self.board)
        self.assertEqual(before, self.board)
        self.assertEqual(r["overall"]["flags"], ["S02"])
        self.assertEqual(r["overall"]["holds"], ["S03"])
        self.assertEqual(r["scenes"][1]["median_ms"], 5000)
        self.assertEqual(r["frames"]["S02"]["pace"]["at_ms"], 8000)
        self.board["shots"][1]["dialogue"].append([2000, 5700, "Xiao Cen", "Hmm?"])
        self.assertNotIn("at_ms", validate(self.board)["frames"]["S02"]["pace"])
        self.board["scenes"][1]["pace_ms"] = [3200, 7200]
        self.assertEqual(validate(self.board)["frames"]["S04"]["pace"]["issue"], "Short")

    def test_invalid_edits(self):
        for path, value, reason in [
            (("scenes", 1, "ids"), ["S04", "S03"], "order"),
            (("scenes", 0, "end_ms"), 11000, "mismatched"),
            (("shots", 2, "scene"), 1, "assignment"),
            (("pace_ms",), [500, 200], "pace_ms"),
            (("shots", 2, "hold"), " ", "hold"),
            (("shots", 1, "dialogue", 0, 1), 8001, "outside the shot"),
            (("characters", "B", "ref"), "S01", "reference shot"),
            (("threads", "Empty hook", "clues"), ["S04"], "thread order"),
            (("threads", "Empty hook", "plant"), "S00", "unknown shot"),
            (("threads", "Empty hook", "open_reason"), "Left open", "reason to leave"),
            (("tracks", "Key", "owners"), ["bad"], "asset"),
            (("tracks", "Key", "changes", 1, "at"), "S01", "out-of-order"),
            (("tracks", "Key", "changes", 1, "before"), "Back on the hook", "state before the change"),
            (("shots", 2, "expect", "Key"), "With the master", "S03 Key entry state"),
        ]:
            with self.subTest(path=path):
                b = deepcopy(self.board)
                obj = b
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                with self.assertRaisesRegex(ValueError, reason):
                    validate(b)

    def test_open_question(self):
        thread = self.board["threads"]["Empty hook"]
        del thread["answer"], thread["payoff"]
        with self.assertRaisesRegex(ValueError, "reason to leave"):
            validate(self.board)
        thread["open_reason"] = "Show only the lock at dawn and leave the rest to the imagination."
        r = validate(self.board)
        self.assertEqual(r["frames"]["S02"]["threads"], ["Empty hook"])
        self.assertEqual(r["frames"]["S04"]["threads"], [])

    def test_loop(self):
        self.board["loop"] = True
        self.board["shots"][-1]["transition"] = dict(to="S01", anchor="door", cut="match")
        with self.assertRaisesRegex(ValueError, "reset"):
            validate(self.board)

    def test_plan(self):
        report = validate(self.board)
        plan = frame_plan(self.board, report, {"S01"})
        self.assertEqual(plan[0]["status"], "present")
        self.assertEqual(plan[0]["references"], [])
        self.assertEqual(plan[1]["exit_changes"]["Key"], "With Xiao Cen")
        self.assertEqual(plan[2]["missing_refs"], [])
        self.assertIn("With Xiao Cen", plan[2]["prompt"])
        self.assertNotIn("open alone", plan[2]["prompt"])

    def test_local_files(self):
        self.board["title"] = "FRAME_DATA BOARD_DATA REPORT_DATA"
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            (d / "other.jpg").write_text("irrelevant")
            image = d / "S01.png"
            image.write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "image header"):
                load_frames(self.board, d)
            image.write_bytes(base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="))
            frames = load_frames(self.board, d)
            self.assertEqual(list(frames), ["S01"])
            html = d / "board.html"
            export_html(self.board, html, frames)
            parts = html.read_text(encoding="utf-8").split('type="application/json">')
            self.assertEqual(json.loads(parts[1].split("</script>")[0]), self.board)
            self.assertEqual(json.loads(parts[2].split("</script>")[0]), frames)
            (d / "S01.jpg").write_bytes(image.read_bytes())
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_frames(self.board, d)
