# SPDX-License-Identifier: GPL-3.0-only
"""Build a separate, minimal board for external review."""
import re
from io import BytesIO

if __package__:
    from .check_privacy import findings
else:
    from check_privacy import findings


def visible(value):
    if any(findings(value.encode("utf-8"))) or re.search(
            r"(?i)(?:[a-z][a-z0-9+.-]*://|www\.|mailto:|data:|(?:^|\s)(?:/|~[/\\]|\.\.[/\\]|[a-z]:[/\\]))", value):
        raise ValueError("Review the selected text and IDs for links, paths or sensitive information")
    return value


def client_board(source, selection=None, dialogue=False):
    """Project validated input onto a fixed set of public fields."""
    ids = {shot["id"] for shot in source["shots"]}
    if selection is not None:
        keys = [key.strip() for key in selection.split(",")]
        if not set(keys) <= ids or len(keys) != len(set(keys)):
            raise ValueError("Specify unique, known shot IDs in --share-shots")
        ids = set(keys)
    shots = []
    cursor = 0
    for original in source["shots"]:
        if original["id"] not in ids:
            continue
        end = cursor + original["end_ms"] - original["start_ms"]
        shot = {key: visible(original[key]) for key in ("id", "camera", "first", "last")}
        shot.update(start_ms=cursor, end_ms=end, purpose="Preview", assets=[],
                    sound="Audio notes omitted", transition=None,
                    beats=[[t, visible(action)] for t, action in original["beats"]])
        if dialogue:
            shot["dialogue"] = [[a, b, visible(name), visible(line)]
                                for a, b, name, line in original.get("dialogue", [])]
        shots.append(shot)
        cursor = end
    loop = source.get("loop", False) and len(shots) == len(source["shots"])
    for shot, target in zip(shots, shots[1:] + (shots[:1] if loop else [])):
        shot["transition"] = {"to": target["id"], "anchor": "Preview", "cut": "Next shot"}
    return {"title": "Client preview", "ratio": str(source["ratio"]), "duration_ms": cursor,
            "coverage": "board", "loop": loop, "assets": {}, "shots": shots}


def clean_frame(data):
    """Rebuild a still from visible pixels. Never fall back to the original file."""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        raise ValueError("Install Pillow to share frames, or omit --frames") from None
    try:
        with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as image:
            if image.width * image.height > 16_000_000 or getattr(image, "n_frames", 1) != 1:
                raise ValueError
            pixels = ImageOps.exif_transpose(image).convert("RGBA")
            canvas = Image.new("RGB", pixels.size, "white")
            canvas.paste(pixels, mask=pixels.getchannel("A"))
            output = BytesIO()
            canvas.save(output, format="PNG")
            return output.getvalue()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise ValueError("Cannot share frame. Use a valid still image up to 16 megapixels.") from None
