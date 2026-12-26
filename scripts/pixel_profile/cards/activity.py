"""Charts made of squares: stats, languages, streak and the closing push."""
import datetime as dt

from .. import config, metrics
from ..svg import (ACCENT, DIM, EMPTY, HEAT, HOT, PAD, RAMP, TEXT, W, card, cells_path, group, square, text, text_width, title)

LANGUAGE_COLORS = ["#d63a2b", "#ece6e2", "#f29a86", "#7d1b17", "#7a5a60"]


def bars(snapshot, x, base, blocks=12):
    counts = {**snapshot["counts"], "upstream": snapshot["counts"]["upstream"] + len(config.EXTRA_MERGED)}
    shown = [("commits", counts["commits"]), ("PRs", counts["prs"]), ("issues", counts["issues"]),
             ("upstream", counts["upstream"]), ("repos", counts["repos"])]
    parts = []
    for i, ((label, value), height) in enumerate(zip(shown, metrics.log_blocks([v for _, v in shown], blocks))):
        left, middle = x + i * 90, x + i * 90 + 31
        for block in range(height):
            fill = HOT if block == height - 1 else RAMP[4] if block >= height / 2 else RAMP[3]
            parts.append(group(f'<rect x="{left}" y="{base - (block + 1) * 11}" width="62" height="9.5" rx="2" fill="{fill}"/>',
                               i * .15 + block * .09))
        parts.append(text(middle, base - height * 11 - 9, metrics.compact(value), 17, TEXT, True, "middle"))
        parts.append(text(middle, base + 22, label, 13, DIM, anchor="middle"))
    return "".join(parts), "; ".join(f"{metrics.compact(v)} {name}" for name, v in shown)


def language_grid(snapshot, x, y, pitch=17):
    shares = metrics.waffle(snapshot["languages"])
    fills = [LANGUAGE_COLORS[i] for i, (_, count) in enumerate(shares) for _ in range(count)] or [EMPTY] * 100
    rows = "".join(group("".join(square(x + col * pitch, y + row * pitch, 15, fills[row * 10 + col], 2.5) for col in range(10)),
                         .3 + row * .14) for row in range(10))
    legend = "".join(square(x + 188, y + 2 + i * 27, 12, LANGUAGE_COLORS[i], 3) + text(x + 208, y + 12.5 + i * 27, name, 13, TEXT, True)
                     + text(W - PAD, y + 12.5 + i * 27, f"{count}%", 13, DIM, anchor="end") for i, (name, count) in enumerate(shares))
    return rows + legend, ", ".join(f"{name} {count}%" for name, count in shares)


def stats(snapshot):
    bar_marks, bar_label = bars(snapshot, PAD, 238)
    grid, grid_label = language_grid(snapshot, 512, 68)
    body = title("stats", "public work, log scale") + bar_marks + title("languages", x=512) + grid
    return card(284, f"Public work on GitHub: {bar_label}. Languages: {grid_label}.", body)


def month_labels(weeks, x, y, pitch):
    labels, last_x = "", -99
    for col, week in enumerate(weeks):
        first = dt.date.fromisoformat(week[0]["date"])
        previous = dt.date.fromisoformat(weeks[col - 1][0]["date"]) if col else None
        left = x + col * pitch
        if previous and first.month != previous.month and left - last_x > 30 and col < len(weeks) - 2:
            labels, last_x = labels + text(left, y, f"{first:%b}", 12, DIM), left
    return labels


def calendar(weeks, streak, x, y, pitch=11.7, size=10):
    parts = []
    for col, week in enumerate(weeks):
        by_level = {}
        for day in week:
            row = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            by_level.setdefault(day["level"], []).append((x + col * pitch, y + row * pitch))
        parts.append(cells_path([p for points in by_level.values() for p in points], size, EMPTY))
        lit = "".join(cells_path(points, size, HEAT[level]) for level, points in sorted(by_level.items()) if level)
        parts.append(group(lit, col * .045) if lit else "")
    today = weeks[-1][-1]
    if streak.length and today["count"]:
        row = (dt.date.fromisoformat(today["date"]).weekday() + 1) % 7
        parts.append(f'<rect class="p" x="{x + (len(weeks) - 1) * pitch - 1:.1f}" y="{y + row * pitch - 1:.1f}" width="{size + 2}" '
                     f'height="{size + 2}" rx="2" fill="none" stroke="{TEXT}" stroke-width="1.5"/>')
    return "".join(parts)


def streak_facts(snapshot, current, longest, days):
    def span(run):
        return f"{metrics.short_date(run.start)} - {metrics.short_date(run.end)}" if run.length else "none yet"

    best = metrics.best_day(days)
    same = current == longest
    rest = [(f"{longest.length} days", "longest streak", span(longest))] if not same else \
        [(f"{best[1]:,}", "on the best day", metrics.short_date(best[0]))] if best else []
    return [(f"{snapshot['contributions']['total']:,}", "in the last year", ""),
            (f"{current.length} days", "current and longest" if same and best else "current streak", span(current)), *rest]


def streak(snapshot):
    weeks = snapshot["contributions"]["weeks"]
    days = [(d["date"], d["count"]) for week in weeks for d in week]
    current, longest = metrics.streaks(days)
    x, y, pitch = 66, 104, 11.4
    weekdays = "".join(text(PAD, y + row * pitch + 9, name, 12, DIM) for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    facts, body_y = "", 46
    entries = streak_facts(snapshot, current, longest, days)
    for i, (value, label, note) in enumerate(entries):
        facts += text(690, body_y, value, 20, ACCENT if i == 0 else TEXT, True) + text(690, body_y + 18, label, 12, DIM)
        facts += text(690, body_y + 34, note, 12, DIM) if note else ""
        body_y += 68 if note else 52
    label = "Contributions: " + "; ".join(" ".join(filter(None, entry)) for entry in entries)
    return card(218, label, title("streak") + month_labels(weeks, x, y - 11, pitch) + weekdays
                + calendar(weeks, current, x, y, pitch) + facts)


def push(snapshot):
    total = f"{snapshot['contributions']['total']:,}"
    done = "Everything up-to-date"
    pitch = 14
    count = int((W - 2 * PAD - text_width(done, 14) - 14) // pitch)
    bar = "".join(square(PAD + i * pitch, 92, 12, EMPTY, 2.5) + group(square(PAD + i * pitch, 92, 12, HOT if i >= count - 8 else RAMP[4], 2.5), i * .06)
                  for i in range(count))
    body = (text(PAD, 48, "$", 19, ACCENT, True) + text(PAD + 22, 48, "git push origin main", 19, TEXT, True)
            + text(PAD, 76, f"Writing objects: 100% ({total}/{total}), done.", 14, DIM) + bar
            + text(W - PAD, 103, done, 14, ACCENT, anchor="end"))
    return card(132, "git push origin main. Everything up-to-date.", body)
