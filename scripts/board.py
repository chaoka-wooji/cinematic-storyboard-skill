"""Validate a storyboard and export offline review files (Python 3.9+)."""
import argparse
import base64
import csv
import json
import re
import sys
from pathlib import Path

if __package__:
    from .continuity import analyze, frame_plan
else:
    from continuity import analyze, frame_plan


def check(condition, message):
    if not condition:
        raise ValueError(message)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def validate(board):
    check(isinstance(board, dict), "项目必须是对象")
    check(filled(board.get("title")), "缺少片名")
    check(re.fullmatch(r"[1-9][0-9]{0,4}:[1-9][0-9]{0,4}", str(board.get("ratio"))), "画幅需为 W:H")
    duration = board.get("duration_ms")
    check(type(duration) is int and duration > 0, "总时长需为正整数毫秒")
    check(board.get("coverage") in ("board", "full"), "coverage 需为 board 或 full")
    loop = board.get("loop", False)
    check(isinstance(loop, bool), "loop 需为布尔值")
    assets = board.get("assets")
    check(isinstance(assets, dict) and all(filled(k) and filled(v) for k, v in assets.items()), "资产表无效")
    shots = board.get("shots")
    check(isinstance(shots, list) and shots and all(isinstance(s, dict) for s in shots), "需要镜头对象数组")
    ids = set()
    for index, shot in enumerate(shots, 1):
        key = shot.get("id")
        check(filled(key) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key), f"第 {index} 镜 ID 无效")
        check(key not in ids, f"{key} 镜号重复")
        ids.add(key)

    cursor = 0
    for index, shot in enumerate(shots):
        key = shot["id"]
        start, end = shot.get("start_ms"), shot.get("end_ms")
        check(type(start) is int and start == cursor, f"{key} 必须从 {cursor}ms 开始")
        check(type(end) is int and end > start, f"{key} 结束时间无效")
        cursor = end
        for field in ("purpose", "camera", "first", "last", "sound", "image", "video"):
            if field in ("image", "video") and board["coverage"] == "board" and field not in shot:
                continue
            check(filled(shot.get(field)), f"{key} 缺少 {field}")
        refs = shot.get("assets")
        check(isinstance(refs, list) and all(filled(x) and x in assets for x in refs), f"{key} 资产引用无效")
        check(len(refs) == len(set(refs)), f"{key} 重复引用资产")
        beats = shot.get("beats")
        check(isinstance(beats, list) and beats, f"{key} 缺少动作段")
        local = 0
        for beat in beats:
            check(isinstance(beat, list) and len(beat) == 2 and type(beat[0]) is int
                  and beat[0] > local and filled(beat[1]), f"{key} 动作时间或描述无效")
            local = beat[0]
        check(local == end - start, f"{key} 动作须覆盖 {end - start}ms")
        transition = shot.get("transition")
        if index + 1 < len(shots) or loop:
            target = shots[(index + 1) % len(shots)]["id"]
            check(isinstance(transition, dict) and transition.get("to") == target
                  and filled(transition.get("anchor")) and filled(transition.get("cut")),
                  f"{key} 缺少到 {target} 的有效交接")
        else:
            check(transition is None, f"{key} 非循环尾镜不应有交接")
    check(cursor == duration, f"实际 {cursor}ms 与目标 {duration}ms 不符")
    return analyze(board)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, f"JSON 重复字段 {key}")
        result[key] = value
    return result


def load_frames(board, directory):
    """Opt-in local import. Only exact shot IDs, never paths supplied in board JSON."""
    if directory is None:
        return {}
    check(directory.is_dir(), "找不到帧目录")
    allowed = set()
    for s in board["shots"]:
        for key in (s["id"], s["id"]+"-end"):
            check(key not in allowed, f"首尾帧文件名冲突 {key}")
            allowed.add(key)
    images = {}
    total = 0
    for path in sorted(directory.iterdir()):
        key = path.stem
        if key not in allowed or path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        check(path.is_file() and not path.is_symlink(), f"请提供普通文件 {path.name}")
        check(key not in images, f"同镜号图片重复 {key}")
        total += path.stat().st_size
        check(total <= 64*1024*1024, "内嵌帧超过 64 MiB，请选取重点镜头或在预演页载入")
        data = path.read_bytes()
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "png"
        elif data.startswith(b"\xff\xd8\xff"):
            mime = "jpeg"
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            mime = "webp"
        else:
            raise ValueError(f"图片文件头无效 {path.name}")
        images[key] = f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")
    return images


def export_html(board, path, frames=None, report=None):
    template = (Path(__file__).resolve().parents[1] / "viewer" / "board.html").read_text(encoding="utf-8")
    parts = {"BOARD_DATA": board, "FRAME_DATA": frames or {}, "REPORT_DATA": report or analyze(board)}
    # One substitution pass so strings inside the project cannot match a later placeholder.
    def inject(match):
        return json.dumps(parts[match.group()], ensure_ascii=True, allow_nan=False).replace("<", r"\u003c")
    path.write_text(re.sub("|".join(parts), inject, template), encoding="utf-8")


def cell(value):
    # Preserve text and prevent spreadsheet formula interpretation.
    if isinstance(value, str) and value.lstrip().startswith(("=", "@", "+", "-")):
        return "'" + value
    return value


def export_csv(board, path):
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.writer(stream)
        writer.writerow("镜号 开始ms 结束ms 意图 构图 首帧 动作段截止ms 尾帧 声音 交接 资产 图像提示 视频提示".split())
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
    parser.add_argument("--frames", type=Path, help="读取镜号图片并内嵌到 HTML")
    parser.add_argument("--report", type=Path, help="导出节奏、状态及伏笔索引 JSON")
    parser.add_argument("--plan", type=Path, help="按镜号生成关键帧制作清单 JSON")
    args = parser.parse_args()
    try:
        paths = [p.resolve() for p in (args.board, args.html, args.csv, args.report, args.plan) if p]
        check(len(set(paths)) == len(paths), "输入与输出需使用不同路径")
        board = json.loads(args.board.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        report = validate(board)
        frames = load_frames(board, args.frames)
        check(not args.frames or args.html or args.plan, "--frames 需配合 --html 或 --plan")
        plan = frame_plan(board, report, frames) if args.plan else None
        if args.frames:
            print(f"已匹配 {len(frames)} 个图像文件")
        for path, value in ((args.report, report), (args.plan, plan)):
            if path:
                path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2),
                                encoding="utf-8")
        if args.html:
            export_html(board, args.html, frames, report)
        if args.csv:
            export_csv(board, args.csv)
        shots = board["shots"]
        counts = [sum(bool(s.get(k)) for s in shots) for k in ("image", "video")]
        pace = report["overall"]
        if pace["flags"]:
            print("节奏待看 · " + ", ".join(pace["flags"]))
        print(f'OK · {len(shots)} 镜 · {board["duration_ms"]} ms · 图像提示 {counts[0]} · 视频提示 {counts[1]}')
    except (ValueError, OSError) as exc:
        print(f"ERROR · {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
