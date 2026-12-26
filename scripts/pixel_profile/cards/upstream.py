"""Work in other people's projects: one card per project, and everything still in review."""
from collections import Counter
from xml.sax.saxutils import escape

from .. import config, metrics
from ..svg import (ACCENT, BORDER, DIM, EMPTY, HOT, LINE, PAD, RAMP, STAR, TEXT, W, card, group, num, square, text, text_width,
                   title)

RIGHT, NUMBER_W, STEP = 254, 56, 20
ROOM = int((W - PAD - RIGHT - NUMBER_W) / (13 * .6))


def all_fixes(project, snapshot):
    """Fixes described by hand, then any newer merged pull request under its own title."""
    known = {number for number, _ in project.fixes}
    new = [(pr["number"], metrics.pr_title(pr["title"]).replace("`", "")) for pr in snapshot["merged"]
           if pr["repo"] == project.repo and pr["number"] not in known]
    return [*new, *project.fixes]


def code_line(x, y, line):
    """`code` words are brighter than the words around them."""
    spans = "".join(text_span(part, TEXT if i % 2 else DIM) for i, part in enumerate(line.split("`")) if part)
    return f'<text x="{num(x)}" y="{num(y)}" font-size="13" fill="{DIM}" xml:space="preserve">{spans}</text>'


def text_span(content, fill):
    return f'<tspan fill="{fill}">{escape(content)}</tspan>'


def project_card(project, snapshot):
    fixes = all_fixes(project, snapshot)
    right, y = "", 36
    for number, about in fixes:
        right += text(RIGHT, y, f"#{number}", 13, ACCENT, True)
        for line in metrics.wrap(about, ROOM, 3):
            right += code_line(RIGHT + NUMBER_W, y, line)
            y += STEP
        y += 6
    stars = snapshot["upstream_stars"].get(project.repo)
    left, x = text(PAD, 38, project.name, 16, HOT, True), PAD
    if stars:
        count = metrics.compact(stars)
        left += f'<path d="{STAR}" transform="translate({PAD} 50.5)" fill="{HOT}"/>' + text(PAD + 17, 61, count, 13, TEXT, True)
        x += 17 + text_width(count, 13) + 14
    left += "".join(square(x + i * 14, 50.5, 11, EMPTY, 2.5) + group(square(x + i * 14, 50.5, 11, RAMP[4], 2.5), .2 + i * .25)
                    for i in range(min(len(fixes), 10)))
    label = f"{project.name}: " + "; ".join(f"#{number} {about.replace('`', '')}" for number, about in fixes)
    divider = f'<path d="M{RIGHT - 12} 22V{max(80, y - 8) - 20}" stroke="{BORDER}"/>'
    return card(max(80, y - 8), label, left + divider + right)


def cards(snapshot):
    return {f"upstream-{project.key}": project_card(project, snapshot) for project in config.UPSTREAM}


def review(snapshot):
    """Open pull requests, one chip per project."""
    pulls = snapshot["open"]
    counts = Counter(pr["repo"] for pr in pulls)
    x, y, body, names = PAD, 64, "", []
    for i, (repo, count) in enumerate(sorted(counts.items(), key=lambda item: (-item[1], item[0].lower()))):
        name = repo.split("/")[1]
        note = f"{count} PRs" if count > 1 else f"#{next(pr['number'] for pr in pulls if pr['repo'] == repo)}"
        name_w, width = text_width(name, 13), text_width(name + note, 13) + 46
        if x + width > W - PAD:
            x, y = PAD, y + 38
        body += (f'<rect x="{num(x)}" y="{y}" width="{num(width)}" height="30" rx="5" fill="#160908" stroke="{LINE}"/>'
                 + square(x + 9, y + 10.5, 9, EMPTY, 2) + group(square(x + 9, y + 10.5, 9, RAMP[3], 2), i * .2)
                 + text(x + 25, y + 19.5, name, 13, TEXT) + text(x + 25 + name_w + 10, y + 19.5, note, 13, ACCENT, True))
        x, names = x + width + 8, [*names, f"{name} {note}"]
    note = f"{len(pulls)} open pull request{'' if len(pulls) == 1 else 's'}"
    return card(y + 52 if pulls else 68, f"In review: {note}. {', '.join(names)}", title("in review", note, 41) + body)
