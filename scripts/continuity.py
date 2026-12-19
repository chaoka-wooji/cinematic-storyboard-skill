# SPDX-License-Identifier: GPL-3.0-only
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
                                            for k, v in values.items()), f"{key} must map IDs to objects")
    return values.items()


def pacing(shots, bounds=None):
    lengths = [s["end_ms"] - s["start_ms"] for s in shots]
    flags, holds = [], []
    if bounds is not None:
        require(isinstance(bounds, list) and len(bounds) == 2
                and all(type(x) is int for x in bounds) and 0 < bounds[0] <= bounds[1],
                "pace_ms must be an ordered pair of positive integer millisecond values")
    for s, ms in zip(shots, lengths):
        if "hold" in s:
            require(text(s["hold"]), f"{s['id']} needs a reason for the hold")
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
        return dict(issue="Short", advice="Allow time to read or let the action settle. Try combining adjacent shots.")
    cues = sorted(shot.get("dialogue", []), key=lambda cue: cue[0])
    points = {ms: "Action beat changes" for ms, _ in shot["beats"][:-1]}
    for prev, curr in zip(cues, cues[1:]):
        if prev[2] != curr[2]:
            points[curr[0]] = "Speaker changes. Try a reaction shot."
    safe = [ms for ms in points if low <= ms <= duration-low and
            not any(a < ms < b for a, b, _, _ in cues)]
    if not safe:
        return dict(issue="Long", advice="No suitable cut leaves each line intact. Try restaging the action or holding the take.")
    ms = min(safe, key=lambda t: (max(0, t-high, duration-t-high), abs(2*t-duration), t))
    return dict(issue="Long", advice=points[ms], offset_ms=ms, at_ms=shot["start_ms"]+ms)


def analyze(board):
    """Call after core validation. Changes take effect at the END of the given shot."""
    shots = board["shots"]
    order = {s["id"]: i for i, s in enumerate(shots)}
    scenes = board.get("scenes")
    require("pace_ms" not in board or board["pace_ms"] is not None, "pace_ms cannot be empty")
    overall = pacing(shots, board.get("pace_ms"))
    stats, frames = [], {}
    ranges = {key: board.get("pace_ms") for key in order}
    if "scenes" in board:
        require(isinstance(scenes, list) and scenes, "scenes cannot be empty")
        start, seen = 0, set()
        for sc in scenes:
            require(isinstance(sc, dict) and text(sc.get("title")), "Scene needs a title")
            n, ids = sc.get("n"), sc.get("ids")
            require(type(n) is int and n > 0 and n not in seen, "Scene numbers must be unique positive integers")
            seen.add(n)
            require(isinstance(ids, list) and ids, f"Scene {n} needs shot IDs")
            group = shots[start:start+len(ids)]
            require(ids == [s["id"] for s in group] and all(
                type(s.get("scene")) is int and s["scene"] == n for s in group),
                f"Scene {n} has incorrect shot IDs, order, or assignment")
            for k, end in (("start_ms", group[0]), ("end_ms", group[-1])):
                require(type(sc.get(k)) is int and sc[k] == end[k], f"Scene {n} has a mismatched {k}")
            require("pace_ms" not in sc or sc["pace_ms"] is not None, f"Scene {n} pace_ms cannot be empty")
            bounds = sc.get("pace_ms", board.get("pace_ms"))
            ranges.update(dict.fromkeys(ids, bounds))
            stats.append(dict(n=n, title=sc["title"], pace_ms=bounds, **pacing(group, bounds)))
            start += len(group)
        require(start == len(shots), "Scenes must cover every shot")
        overall["flags"] = [k for row in stats for k in row["flags"]]

    flagged = set(overall["flags"])
    for cid, char in entries(board, "characters"):
        require(cid in board["assets"] and text(char.get("name")) and text(char.get("identity")),
                f"Character {cid} needs a matching asset, a name, and stable traits")
        if "ref" in char:
            ref = char["ref"]
            require(text(ref) and ref in order and cid in shots[order[ref]]["assets"],
                    f"{cid} has an invalid reference shot or the shot omits this character")

    threads_at = {k: [] for k in order}
    for name, item in entries(board, "threads"):
        require(text(item.get("question")), f"{name} needs a question")
        clues = item.get("clues", [])
        require(isinstance(clues, list), f"{name} clues must be an array")
        closed = "payoff" in item
        require(closed == ("answer" in item) and closed != ("open_reason" in item) and
                (text(item.get("answer")) if closed else text(item.get("open_reason"))),
                f"{name} needs either a payoff and answer or a reason to leave the question open")
        chain = [item.get("plant"), *clues] + ([item["payoff"]] if closed else [])
        require(all(text(k) and k in order for k in chain), f"{name} references an unknown shot")
        indexes = [order[k] for k in chain]
        require(indexes == sorted(set(indexes)), f"{name} has an incorrect thread order or duplicate shot")
        for k in chain:
            threads_at[k].append(name)

    state, events = {}, {}
    for tid, track in entries(board, "tracks"):
        require(track.get("kind") in ("look", "prop", "memory", "relationship")
                and text(track.get("initial")), f"{tid} has an invalid track type or initial state")
        owners = track.get("owners")
        require(isinstance(owners, list) and owners and all(
            text(x) and x in board["assets"] for x in owners), f"{tid} has invalid asset links")
        state[tid] = track["initial"]
        prev = -1
        changes = track.get("changes")
        require(isinstance(changes, list), f"{tid} changes must be an array")
        for event in changes:
            require(isinstance(event, dict) and all(text(event.get(k)) for k in
                    ("at", "before", "after", "why")), f"{tid} is missing a change field")
            at = event["at"]
            require(order.get(at, -1) > prev, f"{tid} has an unknown, duplicate, or out-of-order change at {at}")
            prev = order[at]
            events.setdefault(at, {})[tid] = event

    for shot in shots:
        key = shot["id"]
        duration = shot["end_ms"] - shot["start_ms"]
        cues = shot.get("dialogue", [])
        require(isinstance(cues, list), f"{key} dialogue must be an array")
        for cue in cues:
            require(isinstance(cue, list) and len(cue) == 4
                    and type(cue[0]) is int and type(cue[1]) is int
                    and 0 <= cue[0] < cue[1] <= duration and text(cue[2]) and text(cue[3]),
                    f"{key} has invalid dialogue or timing outside the shot")
        expected = shot.get("expect", {})
        require(isinstance(expected, dict), f"{key} expect must be an object")
        for tid, value in expected.items():
            require(tid in state and value == state[tid], f"{key} {tid} entry state conflicts with the current value of {state.get(tid)}")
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
            require(state[tid] == e["before"], f"{key} {tid} state before the change conflicts with the current value of {state[tid]}")
            state[tid] = e["after"]
    if board.get("loop"):
        for tid, value in state.items():
            if board["tracks"][tid]["kind"] in ("look", "prop"):
                require(value == board["tracks"][tid]["initial"], f"{tid} must reset appearance or props at the end of a loop")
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
