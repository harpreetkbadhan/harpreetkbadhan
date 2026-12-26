"""Top of the profile: portrait and name, links, log, stack."""
from pathlib import Path

from .. import config, metrics, pixelfont
from ..svg import (ACCENT, BORDER, DIM, EMPTY, HOT, LINE, PAD, RAMP, TEXT, W, card, cells_path, group, icon, square, text,
                   text_width, title)

PORTRAIT = Path(__file__).resolve().parent.parent / "data" / "portrait.txt"


def portrait(x, y, pitch=3.9, size=3.4, band=5):
    """The squares appear in diagonal bands, each band one animated group."""
    bands = {}
    for row, line in enumerate(PORTRAIT.read_text(encoding="utf-8").split()):
        for col, level in enumerate(line):
            if level != ".":
                bands.setdefault((row + col) // band, {}).setdefault(int(level), []).append((x + col * pitch, y + row * pitch))
    return "".join(
        group("".join(cells_path(points, size, RAMP[level]) for level, points in sorted(shades.items())), index * .07)
        for index, shades in sorted(bands.items()))


def name_squares(word, x, y, width):
    pitch = width / pixelfont.columns(word)
    by_column = {}
    for col, row in pixelfont.squares(word):
        by_column.setdefault(col, []).append(square(x + col * pitch, y + row * pitch, pitch - 1.4, RAMP[4], 1.8))
    return "".join(group("".join(cells), .4 + col * .045) for col, cells in sorted(by_column.items()))


def hero():
    height, x = 300, 344
    label = f"{config.TAGLINE}. {'. '.join(config.INTRO)}. {config.LOCATION}."
    body = (portrait(28, height - 74 * 3.9)
            + text(x, 50, "$ whoami", 14, DIM)
            + name_squares(config.NAME, x, 70, W - PAD - x)
            + text(x, 180, config.TAGLINE, 15, TEXT, True)
            + "".join(text(x, 206 + i * 23, line, 14, DIM) for i, line in enumerate(config.INTRO))
            + square(x, 249, 10, ACCENT, 2.5, ' class="p"') + text(x + 20, 259, config.LOCATION, 14, TEXT))
    return card(height, label, body)


def link(item):
    width, height = 208, 64
    left = (width - 34 - text_width(item.label, 16)) / 2
    dashes = int(text_width(item.label, 16) // 9)
    underline = "".join(group(f'<rect x="{left + 34 + i * 9:.1f}" y="43" width="7" height="3" rx="1" fill="{HOT if i >= dashes - 2 else RAMP[4]}"/>',
                              i * .12) for i in range(dashes))
    return card(height, item.label, icon(item.icon, left, 20, 24, ACCENT) + text(left + 34, 37, item.label, 16, TEXT, True) + underline,
                width)


def links():
    return {f"link-{item.key}": link(item) for item in config.LINKS}


def log_rows(snapshot):
    days = [(d["date"], d["count"]) for week in snapshot["contributions"]["weeks"] for d in week]
    current, _ = metrics.streaks(days)
    merged = [(pr["sha"], f"merged in {pr['repo'].split('/')[1]} #{pr['number']}: {metrics.pr_title(pr['title'])}",
               metrics.short_date(pr["date"])) for pr in snapshot["merged"][:2]]
    year = [("year", f"made {snapshot['contributions']['total']:,} contributions in the last year", "12 months")]
    streak = [("streak", f"kept a {current.length} day streak going", metrics.short_date(current.end))] if current.length > 1 else []
    return [*merged, *year, *streak, *config.MILESTONES]


def log(snapshot):
    rows, step, top = log_rows(snapshot), 34, 86
    height = top + (len(rows) - 1) * step + 34
    line = f'<path d="M{PAD + 6.5} {top - 5}V{top - 5 + (len(rows) - 1) * step}" stroke="{BORDER}" stroke-width="2"/>'
    items = []
    for i, (ref, message, date) in enumerate(rows):
        y = top + i * step
        room = int((W - PAD - text_width(date, 13) - 20 - 132) / (14 * .6))
        items.append(square(PAD, y - 11.5, 13, EMPTY, 3) + group(square(PAD, y - 11.5, 13, ACCENT, 3), (len(rows) - 1 - i) * .25)
                     + group(text(PAD + 28, y, ref, 14, DIM) + text(132, y, metrics.clip(message, room), 14, TEXT, True)
                             + text(W - PAD, y, date, 13, DIM, anchor="end"), i * .08, "r"))
    label = "Log: " + "; ".join(f"{message} ({date})" for _, message, date in rows)
    return card(height, label, title("log", "git log --oneline --graph") + line + "".join(items))


def stack():
    x0, chip_h, gap, size = 172, 28, 5, 12
    y, body, count = 72, "", 0
    for row, (label, items) in enumerate(config.STACK):
        body += text(PAD, y + 18.5, label, 13, DIM)
        x = x0
        for item in items:
            width = text_width(item, size) + 26
            if x + width > W - PAD:
                x, y = x0, y + chip_h + gap
            shade = RAMP[5 - min(3, row % 4)]
            body += (f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="{chip_h}" rx="5" fill="#160908" stroke="{LINE}"/>'
                     + square(x + 7, y + 10, 8, EMPTY, 2) + group(square(x + 7, y + 10, 8, shade, 2), count * .06)
                     + text(x + 20, y + 18.5, item, size, TEXT))
            x, count = x + width + gap, count + 1
        y += chip_h + 14
    label = "Tech stack. " + " ".join(f"{group_name}: {', '.join(items)}." for group_name, items in config.STACK)
    return card(y + 12, label, title("stack", f"ls ~/stack | wc -l  {count}") + body)
