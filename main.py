#!/usr/bin/env python3
"""Render the world news of Sunday 6 December 2026 as one infographic PNG.

make.fun bounty: "Sum up 6 December's world news in one image"
(https://make.fun/bounty/news-image-20261206)

- Reads the baked-in news data from news.json next to this file.
- Writes exactly one image to /output/entry.png (or ./output/entry.png
  when /output does not exist, e.g. when run locally).
- No network access, no randomness, no timestamps: running this program
  twice produces byte-identical output.
- Output: PNG, 1024 x 1024 pixels, well under the 1 MiB limit.

Requires: Python 3.13 (also runs on 3.12) and Pillow.
Fonts: Liberation Sans (SIL OFL) embedded base64 in fonts_b64.py so the
repository stays plain UTF-8 text and rendering does not depend on the
fonts installed in the sandbox; falls back to fonts/ on disk, then to
system DejaVu, then to Pillow's built-in bitmap font.
"""

import io
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    import fonts_b64  # embedded Liberation Sans (base64), repo stays UTF-8
except ImportError:  # pragma: no cover - module is shipped in the repo
    fonts_b64 = None

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "news.json"

# Canvas
W, H = 1024, 1024
PAPER = (248, 246, 239)   # warm off-white newsprint
INK = (20, 20, 20)
MUTED = (74, 74, 68)
HAIRLINE = (201, 196, 180)
WHITE = (255, 255, 255)

MARGIN = 56
TEXT_X = 84               # left edge of story text (after the colour bar)
TEXT_W = W - MARGIN - TEXT_X   # 884 px


def load_font(filename, size):
    """Load a font: embedded copy first, then fonts/ dir, then system.

    The embedded copy makes rendering identical on any machine, even one
    with no fonts installed; the other sources are fallbacks.
    """
    if fonts_b64 is not None:
        try:
            return ImageFont.truetype(
                io.BytesIO(fonts_b64.font_bytes(filename)), size)
        except Exception:
            pass
    candidates = [
        BASE / "fonts" / filename,
        Path("/usr/share/fonts/truetype/liberation") / filename,
    ]
    if "Bold" in filename:
        candidates.append(
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
    else:
        candidates.append(
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size)


def wrap(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_tracked(draw, cx, y, text, font, tracking, fill):
    """Draw text centred on cx with extra letter spacing."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def measure(data, sizes):
    """Measure every story block at the given font sizes.

    Returns (list of per-story dicts with line lists and heights, total).
    """
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    tag_f = load_font("LiberationSans-Bold.ttf", sizes["tag"])
    head_f = load_font("LiberationSans-Bold.ttf", sizes["headline"])
    sum_f = load_font("LiberationSans-Regular.ttf", sizes["summary"])
    blocks = []
    total = 0
    for story in data["stories"]:
        head_lines = wrap(draw, story["headline"], head_f, TEXT_W)
        sum_lines = wrap(draw, story["summary"], sum_f, TEXT_W)
        # chip 26 + gap + headline lines + gap + summary lines + padding
        height = (26 + 8 + len(head_lines) * (sizes["headline"] + 7)
                  + 4 + len(sum_lines) * (sizes["summary"] + 6) + 14)
        blocks.append({
            "story": story,
            "head_lines": head_lines,
            "sum_lines": sum_lines,
            "height": height,
        })
        total += height
    return blocks, total


def render(data):
    # Font sizes; shrink uniformly if the measured content is too tall.
    sizes = {"tag": 17, "headline": 27, "summary": 20}
    header_h = 224   # masthead + subtitle + date + rules + margins
    footer_h = 44
    available = H - header_h - footer_h
    blocks, total = measure(data, sizes)
    while total > available and sizes["headline"] > 23:
        sizes = {k: v - 1 for k, v in sizes.items()}
        blocks, total = measure(data, sizes)

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # ---- Masthead ----
    mast_f = load_font("LiberationSans-Bold.ttf", 84)
    sub_f = load_font("LiberationSans-Bold.ttf", 21)
    date_f = load_font("LiberationSans-Bold.ttf", 27)
    foot_f = load_font("LiberationSans-Regular.ttf", 17)
    tag_f = load_font("LiberationSans-Bold.ttf", sizes["tag"])
    head_f = load_font("LiberationSans-Bold.ttf", sizes["headline"])
    sum_f = load_font("LiberationSans-Regular.ttf", sizes["summary"])

    y = 30
    draw.text((W / 2, y), data["title"], font=mast_f, fill=INK, anchor="ma")
    y += 104
    draw_tracked(draw, W / 2, y, data["subtitle"], sub_f, 4, MUTED)
    y += 32
    # date line with rules on both sides
    date_w = draw.textlength(data["date_line"], font=date_f)
    gap = 18
    rule_y = y + 14
    draw.line([(MARGIN, rule_y), (W / 2 - date_w / 2 - gap, rule_y)],
              fill=INK, width=2)
    draw.line([(W / 2 + date_w / 2 + gap, rule_y), (W - MARGIN, rule_y)],
              fill=INK, width=2)
    draw.text((W / 2, y), data["date_line"], font=date_f, fill=INK,
              anchor="ma")
    y += 52
    draw.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=3)
    draw.line([(MARGIN, y + 5), (W - MARGIN, y + 5)], fill=INK, width=1)

    # ---- Stories ----
    y += 14
    for i, block in enumerate(blocks):
        story = block["story"]
        top = y
        # colour bar at the left edge of the row
        draw.rectangle([MARGIN, top + 2, MARGIN + 10,
                        top + block["height"] - 16], fill=story["color"])
        ty = top
        # tag chip
        tag = story["tag"]
        chip_w = int(draw.textlength(tag, font=tag_f)) + 22
        draw.rounded_rectangle([TEXT_X, ty, TEXT_X + chip_w, ty + 26],
                               radius=4, fill=story["color"])
        draw.text((TEXT_X + 11, ty + 3), tag, font=tag_f, fill=WHITE)
        ty += 34
        # headline
        for line in block["head_lines"]:
            draw.text((TEXT_X, ty), line, font=head_f, fill=INK)
            ty += sizes["headline"] + 7
        ty += 4
        # summary
        for line in block["sum_lines"]:
            draw.text((TEXT_X, ty), line, font=sum_f, fill=MUTED)
            ty += sizes["summary"] + 6
        y = top + block["height"]
        # hairline separator between stories
        if i < len(blocks) - 1:
            draw.line([(MARGIN, y - 6), (W - MARGIN, y - 6)],
                      fill=HAIRLINE, width=1)

    # ---- Footer ----
    fy = H - 34
    draw.line([(MARGIN, fy - 10), (W - MARGIN, fy - 10)], fill=INK, width=1)
    draw.text((W / 2, fy), "Sources: " + data["sources"],
              font=foot_f, fill=MUTED, anchor="ma")
    return img


def output_path():
    """The brief requires /output/entry.png; fall back to ./output/."""
    if os.path.isdir("/output"):
        return Path("/output/entry.png")
    return Path.cwd() / "output" / "entry.png"


def main():
    with open(DATA_FILE, encoding="utf-8") as fh:
        data = json.load(fh)
    img = render(data)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")
    print(f"Wrote {path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
