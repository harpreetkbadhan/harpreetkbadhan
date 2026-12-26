#!/usr/bin/env python3
"""One-time tool: turn a photo into data/portrait.txt (needs Pillow, the daily build does not).

    python3 scripts/pixel_profile/tools/make_portrait.py photo.png [--preview out.png]

Each character is one square: "." is empty, "0" (darkest) to "6" (brightest) is a step of the red ramp.
The background is removed by flood fill from the top corners, so it needs a plain coloured backdrop.
"""
import argparse
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

OUT = Path(__file__).resolve().parent.parent / "data" / "portrait.txt"
LEVELS = 7
RAMP = ["#2a0b0a", "#4d1210", "#7d1b17", "#ad271f", "#d63a2b", "#f0705f", "#ffb8aa"]


def is_backdrop(pixel, above_shoulders):
    """Blue backdrop. Above the shoulders nothing else is blue, so darker blues count there too."""
    r, _, b = pixel
    return b - r > (34 if above_shoulders else 62) and b > (44 if above_shoulders else 88)


def backdrop_mask(image):
    """Pixels connected to the top edge through backdrop-coloured pixels."""
    width, height = image.size
    px = image.load()

    def matches(x, y):
        return is_backdrop(px[x, y], above_shoulders=y < height * .45)

    seen = {(x, 0) for x in range(width) if matches(x, 0)}
    seen |= {(x, y) for x in (0, width - 1) for y in range(height) if matches(x, y)}
    queue = deque(seen)
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in seen and matches(nx, ny):
                seen.add((nx, ny))
                queue.append((nx, ny))
    return seen


def portrait_rows(image, box, cell, gamma):
    image = image.convert("RGB")
    backdrop = backdrop_mask(image.filter(ImageFilter.MedianFilter(3)))
    gray = ImageOps.autocontrast(image.convert("L").filter(ImageFilter.UnsharpMask(3, 90, 2)), cutoff=1)
    px = gray.load()
    left, top, right, bottom = box
    rows = []
    for y0 in range(top, bottom - cell + 1, cell):
        row = ""
        for x0 in range(left, right - cell + 1, cell):
            area = [(x, y) for y in range(y0, y0 + cell) for x in range(x0, x0 + cell)]
            solid = [p for p in area if p not in backdrop]
            if len(solid) < len(area) * .5:
                row += "."
                continue
            value = sum(px[p] for p in solid) / len(solid) / 255
            row += str(min(LEVELS - 1, int(value ** gamma * LEVELS)))
        rows.append(row)
    return rows


def preview(rows, path, pitch=10):
    canvas = Image.new("RGB", (len(rows[0]) * pitch, len(rows) * pitch), "#0b0404")
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            if char != ".":
                canvas.paste(RAMP[int(char)], (x * pitch, y * pitch, (x + 1) * pitch - 1, (y + 1) * pitch - 1))
    canvas.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo")
    parser.add_argument("--box", default="44,12,416,384", help="crop as left,top,right,bottom")
    parser.add_argument("--cell", type=int, default=5, help="photo pixels per square")
    parser.add_argument("--gamma", type=float, default=1.6)
    parser.add_argument("--preview")
    args = parser.parse_args()
    rows = portrait_rows(Image.open(args.photo), tuple(map(int, args.box.split(","))), args.cell, args.gamma)
    OUT.write_text("\n".join(rows) + "\n", encoding="utf-8")
    if args.preview:
        preview(rows, args.preview)
    print(f"wrote {len(rows[0])}x{len(rows)} squares to {OUT}")


if __name__ == "__main__":
    main()
