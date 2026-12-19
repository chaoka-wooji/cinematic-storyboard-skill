# SPDX-License-Identifier: GPL-3.0-only
"""Validate a storyboard and export offline review files (Python 3.9+)."""
import argparse
import base64
import csv
import json
import re
import sys
from pathlib import Path

if __package__:
    from .sharing import client_board, clean_frame
    from .continuity import analyze, frame_plan
else:
    from sharing import client_board, clean_frame
    from continuity import analyze, frame_plan


def check(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(board):
    check(isinstance(board, dict), "Project must be an object")
    check(filled(board.get("title")), "Missing title")
    check(re.fullmatch(r"[1-9][0-9]{0,4}:[1-9][0-9]{0,4}", str(board.get("ratio"))), "Aspect ratio must use W:H")
    duration = board.get("duration_ms")
    check(type(duration) is int and duration > 0, "Duration must be a positive integer in milliseconds")
    check(board.get("coverage") in ("board", "full"), "coverage must be board or full")
    loop = board.get("loop", False)
    check(isinstance(loop, bool), "loop must be a boolean")
    assets = board.get("assets")
    check(isinstance(assets, dict) and all(filled(k) and filled(v) for k, v in assets.items()), "Invalid asset map")
    shots = board.get("shots")
    check(isinstance(shots, list) and shots and all(isinstance(s, dict) for s in shots), "Expected a nonempty array of shot objects")
    ids = set()
    for index, shot in enumerate(shots, 1):
        key = shot.get("id")
        check(filled(key) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key), f"Invalid ID for shot {index}")
        check(key not in ids, f"Duplicate shot ID {key}")
        ids.add(key)

    cursor = 0
    for index, shot in enumerate(shots):
        key = shot["id"]
        start, end = shot.get("start_ms"), shot.get("end_ms")
        check(type(start) is int and start == cursor, f"{key} must start at {cursor} ms")
        check(type(end) is int and end > start, f"{key} has an invalid end time")
        cursor = end
        for field in ("purpose", "camera", "first", "last", "sound", "image", "video"):
            if field in ("image", "video") and board["coverage"] == "board" and field not in shot:
                continue
            check(filled(shot.get(field)), f"{key} is missing {field}")
        refs = shot.get("assets")
        check(isinstance(refs, list) and all(filled(x) and x in assets for x in refs), f"{key} has invalid asset references")
        check(len(refs) == len(set(refs)), f"{key} references the same asset twice")
        beats = shot.get("beats")
        check(isinstance(beats, list) and beats, f"{key} needs at least one action beat")
        local = 0
        for beat in beats:
            check(isinstance(beat, list) and len(beat) == 2 and type(beat[0]) is int
                  and beat[0] > local and filled(beat[1]), f"{key} has an invalid beat time or description")
            local = beat[0]
        check(local == end - start, f"{key} beats must cover {end - start} ms")
        transition = shot.get("transition")
        if index + 1 < len(shots) or loop:
            target = shots[(index + 1) % len(shots)]["id"]
            check(isinstance(transition, dict) and transition.get("to") == target
                  and filled(transition.get("anchor")) and filled(transition.get("cut")),
                  f"{key} needs a valid transition to {target}")
        else:
            check(transition is None, f"{key} must end without a transition in a non-looping project")
    check(cursor == duration, f"Actual duration of {cursor} ms differs from the target of {duration} ms")
    return analyze(board)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"Duplicate JSON field {key}")
        result[key] = value
    return result


def load_frames(board, directory, *, share=False):
    """Opt-in local import. Only exact shot IDs, never paths supplied in board JSON."""
    if directory is None:
        return {}
    check(directory.is_dir(), "Frame directory not found")
    allowed = set()
    for s in board["shots"]:
        for key in (s["id"], s["id"]+"-end"):
            check(key not in allowed, f"Conflicting first and last frame names for {key}")
            allowed.add(key)
    images = {}
    total = encoded = 0
    for path in sorted(directory.iterdir()):
        key = path.stem
        if key not in allowed or path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        check(path.is_file() and not path.is_symlink(), f"Expected a regular file for {path.name}")
        check(key not in images, f"Duplicate image for {key}")
        total += path.stat().st_size
        check(total <= 64*1024*1024, "Embedded frames exceed 64 MiB. Select key shots or load images in the viewer.")
        data = path.read_bytes()
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "png"
        elif data.startswith(b"\xff\xd8\xff"):
            mime = "jpeg"
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            mime = "webp"
        else:
            raise ValueError(f"Invalid image header in {path.name}")
        if share:
            data = clean_frame(data)
            mime = "png"
            encoded += len(data)
            check(encoded <= 64*1024*1024, "Rebuilt frames exceed 64 MiB. Choose fewer shots.")
        images[key] = f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")
    return images


def export_html(board, path, frames=None, report=None, *, client_label=False):
    template = (Path(__file__).resolve().parents[1] / "viewer" / "board.html").read_text(encoding="utf-8")
    if client_label:
        template = template.replace("STORYBOARD DIRECTOR / ", "CLIENT PREVIEW / ")
    parts = {"BOARD_DATA": board, "FRAME_DATA": frames or {}, "REPORT_DATA": report or analyze(board)}
    # One substitution pass so strings inside the project cannot match a later placeholder.
    def inject(match):
        return json.dumps(parts[match.group()], ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    html = re.sub("|".join(parts), inject, template)
    with path.open("x" if client_label else "w", encoding="utf-8") as stream:
        stream.write(html)


def cell(value):
    # Preserve text and prevent spreadsheet formula interpretation.
    if isinstance(value, str) and value.lstrip().startswith(("=", "@", "+", "-")):
        return "'" + value
    return value


def export_csv(board, path):
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow("Shot Start_ms End_ms Purpose Camera First_frame Beat_end_ms Last_frame Sound Transition Assets Image_prompt Video_prompt".split())
        for s in board["shots"]:
            t = s.get("transition")
            row = [s["id"], s["start_ms"], s["end_ms"], s["purpose"], s["camera"], s["first"],
                   "\n".join(f"{ms} {action}" for ms, action in s["beats"]), s["last"], s["sound"],
                   f'{t["to"]} / {t["anchor"]} / {t["cut"]}' if t else "",
                   ", ".join(s["assets"]), s.get("image", ""), s.get("video", "")]
            writer.writerow(map(cell, row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--html", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--frames", type=Path, help="Match image files by shot ID and embed them in HTML")
    parser.add_argument("--report", type=Path, help="Export a JSON report of pacing, state, and story threads")
    parser.add_argument("--plan", type=Path, help="Export a JSON keyframe plan by shot ID")
    parser.add_argument("--share", action="store_true", help="Build a reduced client preview at a new HTML path")
    parser.add_argument("--share-dialogue", action="store_true", help="Include speaker names and lines in the preview")
    parser.add_argument("--share-shots", help="Comma-separated shot IDs to share in timeline order")
    args = parser.parse_args()
    try:
        paths = [p.resolve() for p in (args.board, args.html, args.csv, args.report, args.plan) if p]
        check(len(set(paths)) == len(paths), "Use distinct paths for input and outputs")
        board = json.loads(args.board.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        report = validate(board)
        check(args.share or (args.share_shots is None and not args.share_dialogue), "Sharing options require --share")
        if args.share:
            check(args.html and not (args.csv or args.report or args.plan), "--share requires --html alone")
            if args.frames:
                ids = {s["id"] for s in board["shots"]}
                check(not any(key + "-end" in ids for key in ids), "Ambiguous frame IDs")
            board = client_board(board, args.share_shots, args.share_dialogue)
            report = validate(board)
        frames = load_frames(board, args.frames, share=args.share)
        check(not args.frames or args.html or args.plan, "--frames requires --html or --plan")
        plan = frame_plan(board, report, frames) if args.plan else None
        if args.frames:
            print(f"Matched image files · {len(frames)}")
        for path, value in ((args.report, report), (args.plan, plan)):
            if path:
                path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2),
                                encoding="utf-8")
        if args.html:
            export_html(board, args.html, frames, report, client_label=args.share)
        if args.csv:
            export_csv(board, args.csv)
        shots = board["shots"]
        counts = [sum(bool(s.get(k)) for s in shots) for k in ("image", "video")]
        pace = report["overall"]
        if pace["flags"]:
            print("Review pacing · " + ", ".join(pace["flags"]))
        unit = "shot" if len(shots) == 1 else "shots"
        print(f'OK · {len(shots)} {unit} · {board["duration_ms"]} ms · Image prompts {counts[0]} · Video prompts {counts[1]}')
    except (ValueError, OSError) as exc:
        print(f"ERROR · {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
