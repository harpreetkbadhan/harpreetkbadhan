"""Pure helpers: streaks, chart scales and text fitting. No network, no SVG."""
import datetime as dt
import math
import re
from typing import NamedTuple


class Streak(NamedTuple):
    length: int = 0
    start: str = ""
    end: str = ""


def streaks(days):
    """(current, longest) for [(iso date, count)] in date order. An empty today does not end a streak yet."""
    runs, run = [], []
    for date, count in days:
        if count:
            run = [*run, date]
            continue
        runs, run = ([*runs, run] if run else runs), []
    last_run = run or (runs[-1] if runs and len(days) > 1 and runs[-1][-1] == days[-2][0] else [])
    runs = [*runs, run] if run else runs
    longest = max(runs, key=len, default=[])

    def as_streak(dates):
        return Streak(len(dates), dates[0], dates[-1]) if dates else Streak()

    return as_streak(last_run), as_streak(longest)


def best_day(days):
    date, count = max(days, key=lambda day: day[1], default=("", 0))
    return (date, count) if count else None


def waffle(sizes, cells=100, top=5):
    """Share `cells` squares between the biggest `top` entries (largest remainder), biggest first."""
    ranked = sorted(((n, s) for n, s in sizes.items() if s > 0), key=lambda item: -item[1])[:top]
    total = sum(size for _, size in ranked)
    if not total:
        return []
    exact = [(name, size * cells / total) for name, size in ranked]
    spare = cells - sum(int(share) for _, share in exact)
    rounded_up = {name for name, _ in sorted(exact, key=lambda item: int(item[1]) - item[1])[:spare]}
    counts = [(name, int(share) + (name in rounded_up)) for name, share in exact]
    return [(name, count) for name, count in counts if count]


def log_blocks(values, max_blocks):
    """Bar heights in blocks on a log scale; any non-zero value gets at least one block."""
    peak = math.log10(max([*values, 1]) + 1)
    return [max(1, round(math.log10(v + 1) / peak * max_blocks)) if v else 0 for v in values]


def compact(n):
    if n < 10_000:
        return f"{n:,}"
    return f"{n / 1000:.0f}k" if n >= 100_000 else f"{n / 1000:.1f}k"


def clip(text, width):
    return text if len(text) <= width else text[:width - 1].rstrip() + "…"


def visible(text):
    """Length without the ` marks around code."""
    return len(text.replace("`", ""))


def wrap(text, width, max_lines):
    lines = [""]
    for word in text.split():
        joined = f"{lines[-1]} {word}".strip()
        lines = [*lines[:-1], joined] if visible(joined) <= width else [*lines, word]
    if len(lines) <= max_lines and all(visible(line) <= width for line in lines):
        return lines
    plain = [line.replace("`", "") for line in lines]
    return [clip(line, width) for line in [*plain[:max_lines - 1], " ".join(plain[max_lines - 1:])]]


def pr_title(title):
    """Drop a conventional-commit or [scope] prefix."""
    return re.sub(r"^(?:[a-z]+(?:\([^)]*\))?!?:|\[[^\]]+\])\s*", "", title)


def short_date(iso):
    date = dt.date.fromisoformat(iso)
    return f"{date:%b} {date.day}"
