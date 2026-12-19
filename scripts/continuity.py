"""Optional long-form annotations. No network or third-party dependencies."""
from statistics import median


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def entries(obj, key):
    values = obj.get(key, {})
    require(isinstance(values, dict) and all(text(k) and isinstance(v, dict)
                                            for k, v in values.items()), f"{key} 必须是 ID 到对象的映射")
    return values.items()


def pacing(shots, bounds=None):
    lengths = [s["end_ms"] - s["start_ms"] for s in shots]
    flags, holds = [], []
    if bounds is not None:
        require(isinstance(bounds, list) and len(bounds) == 2
                and all(type(x) is int for x in bounds) and 0 < bounds[0] <= bounds[1],
                "pace_ms 需为正整数毫秒范围")
    for s, ms in zip(shots, lengths):
        if "hold" in s:
            require(text(s["hold"]), f"{s['id']} 须写保留理由")
            holds.append(s["id"])
        if bounds and (ms < bounds[0] or (ms > bounds[1] and not s.get("hold"))):
            flags.append(s["id"])
    return dict(count=len(shots), mean_ms=round(sum(lengths)/len(lengths)),
                median_ms=median(lengths), max_ms=max(lengths), min_ms=min(lengths),
                flags=flags, holds=holds)


def review_point(shot, bounds):
    """Offer a non-destructive cut preview, avoiding the middle of a line."""
    duration = shot["end_ms"] - shot["start_ms"]
    low, high = bounds
    if duration < low:
        return dict(issue="偏短", advice="核对读完或动作落稳的时间，试与相邻镜合并。")
    cues = sorted(shot.get("dialogue", []), key=lambda cue: cue[0])
    points = {ms: "动作换段" for ms, _ in shot["beats"][:-1]}
    for prev, curr in zip(cues, cues[1:]):
        if prev[2] != curr[2]:
            points[curr[0]] = "换人说话，试切反应"
    safe = [ms for ms in points if low <= ms <= duration-low and
            not any(a < ms < b for a, b, _, _ in cues)]
    if not safe:
        return dict(issue="偏长", advice="缺少合适的无对白跨越切点，先试镜内调度或保留长镜。")
    ms = min(safe, key=lambda t: (max(0, t-high, duration-t-high), abs(2*t-duration), t))
    return dict(issue="偏长", advice=points[ms], offset_ms=ms, at_ms=shot["start_ms"]+ms)


def analyze(board):
    """Call after core validation. Changes take effect at the END of the given shot."""
    shots = board["shots"]
    order = {s["id"]: i for i, s in enumerate(shots)}
    scenes = board.get("scenes")
    require("pace_ms" not in board or board["pace_ms"] is not None, "pace_ms 不能为空")
    overall = pacing(shots, board.get("pace_ms"))
    stats, frames = [], {}
    ranges = {key: board.get("pace_ms") for key in order}
    if "scenes" in board:
        require(isinstance(scenes, list) and scenes, "scenes 不能为空")
        start, seen = 0, set()
        for sc in scenes:
            require(isinstance(sc, dict) and text(sc.get("title")), "场次缺标题")
            n, ids = sc.get("n"), sc.get("ids")
            require(type(n) is int and n > 0 and n not in seen, "场号必须为唯一正整数")
            seen.add(n)
            require(isinstance(ids, list) and ids, f"场 {n} 缺镜号")
            group = shots[start:start+len(ids)]
            require(ids == [s["id"] for s in group] and all(
                type(s.get("scene")) is int and s["scene"] == n for s in group),
                f"场 {n} 镜号、顺序或归属错误")
            for k, end in (("start_ms", group[0]), ("end_ms", group[-1])):
                require(type(sc.get(k)) is int and sc[k] == end[k], f"场 {n} {k} 不符")
            require("pace_ms" not in sc or sc["pace_ms"] is not None, f"场 {n} pace_ms 不能为空")
            bounds = sc.get("pace_ms", board.get("pace_ms"))
            ranges.update(dict.fromkeys(ids, bounds))
            stats.append(dict(n=n, title=sc["title"], pace_ms=bounds, **pacing(group, bounds)))
            start += len(group)
        require(start == len(shots), "场次未覆盖全部镜头")
        overall["flags"] = [k for row in stats for k in row["flags"]]

    flagged = set(overall["flags"])
    for cid, char in entries(board, "characters"):
        require(cid in board["assets"] and text(char.get("name")) and text(char.get("identity")),
                f"角色 {cid} 必须关联资产、姓名及固定特征")
        if "ref" in char:
            ref = char["ref"]
            require(text(ref) and ref in order and cid in shots[order[ref]]["assets"],
                    f"{cid} 参考镜号无效或该镜未引用此角色")

    threads_at = {k: [] for k in order}
    for name, item in entries(board, "threads"):
        require(text(item.get("question")), f"{name} 缺少问题")
        clues = item.get("clues", [])
        require(isinstance(clues, list), f"{name} 线索需为数组")
        closed = "payoff" in item
        require(closed == ("answer" in item) and closed != ("open_reason" in item) and
                (text(item.get("answer")) if closed else text(item.get("open_reason"))),
                f"{name} 须有回收与答案或开放理由")
        chain = [item.get("plant"), *clues] + ([item["payoff"]] if closed else [])
        require(all(text(k) and k in order for k in chain), f"{name} 引用不存在的镜头")
        indexes = [order[k] for k in chain]
        require(indexes == sorted(set(indexes)), f"{name} 伏笔顺序错误或重复")
        for k in chain:
            threads_at[k].append(name)

    state, events = {}, {}
    for tid, track in entries(board, "tracks"):
        require(track.get("kind") in ("look", "prop", "memory", "relationship")
                and text(track.get("initial")), f"{tid} 状态类型或初值无效")
        owners = track.get("owners")
        require(isinstance(owners, list) and owners and all(
            text(x) and x in board["assets"] for x in owners), f"{tid} 关联资产无效")
        state[tid] = track["initial"]
        prev = -1
        changes = track.get("changes")
        require(isinstance(changes, list), f"{tid} 变化需为数组")
        for event in changes:
            require(isinstance(event, dict) and all(text(event.get(k)) for k in
                    ("at", "before", "after", "why")), f"{tid} 变化缺字段")
            at = event["at"]
            require(order.get(at, -1) > prev, f"{tid} 变化镜号无效、重复或逆序 {at}")
            prev = order[at]
            events.setdefault(at, {})[tid] = event

    for shot in shots:
        key = shot["id"]
        duration = shot["end_ms"] - shot["start_ms"]
        cues = shot.get("dialogue", [])
        require(isinstance(cues, list), f"{key} 对白需为数组")
        for cue in cues:
            require(isinstance(cue, list) and len(cue) == 4
                    and type(cue[0]) is int and type(cue[1]) is int
                    and 0 <= cue[0] < cue[1] <= duration and text(cue[2]) and text(cue[3]),
                    f"{key} 对白格式或时间越界")
        expected = shot.get("expect", {})
        require(isinstance(expected, dict), f"{key} expect 需为对象")
        for tid, value in expected.items():
            require(tid in state and value == state[tid], f"{key} {tid} 入镜状态冲突，实际为 {state.get(tid)}")
        changes = events.get(key, {})
        relevant = {tid: val for tid, val in state.items() if tid in changes or tid in expected
                    or set(shot["assets"]).intersection(board["tracks"][tid]["owners"])}
        refs = [board["characters"][x]["ref"] for x in shot["assets"]
                if x in board.get("characters", {}) and "ref" in board["characters"][x]]
        frames[key] = dict(entry=relevant, changes=changes, threads=threads_at[key],
                           references=list(dict.fromkeys(refs)))
        if key in flagged:
            frames[key]["pace"] = review_point(shot, ranges[key])
        for tid, e in changes.items():
            require(state[tid] == e["before"], f"{key} {tid} 变化前状态冲突，实际为 {state[tid]}")
            state[tid] = e["after"]
    if board.get("loop"):
        for tid, value in state.items():
            if board["tracks"][tid]["kind"] in ("look", "prop"):
                require(value == board["tracks"][tid]["initial"], f"{tid} 循环外观或道具没有复位")
    return dict(overall=overall, scenes=stats, threads=board.get("threads", {}), frames=frames)


def frame_plan(board, report, present=()):
    """Keep private memories and future reveals out of visual prompts."""
    plan = []
    for shot in board["shots"]:
        key = shot["id"]
        meta = report["frames"][key]
        visible = [k for k in meta["entry"] if board["tracks"][k]["kind"] in ("prop", "look")]
        cast = [board["characters"][k] for k in shot["assets"] if k in board.get("characters", {})]
        context = [c["name"] + " / " + c["identity"] for c in cast]
        context += [k + " / " + meta["entry"][k] for k in visible]
        refs = [x for x in meta["references"] if x != key]
        plan.append(dict(id=key, output=key+".png", status="present" if key in present else "pending",
                         references=refs, missing_refs=[x for x in refs if x not in present],
                         prompt="\n".join([shot.get("image") or shot["first"], *context]),
                         exit_changes={k: meta["changes"][k]["after"] for k in visible if k in meta["changes"]},
                         end_frame=shot["last"]))
    return plan
