"""Section headings and one card per open-source project."""
from .. import config, metrics
from ..svg import ACCENT, DIM, HOT, PAD, RAMP, STAR, TEXT, card, group, icon, square, text, text_width, title


def merged_heading(snapshot):
    count = snapshot["counts"]["upstream"] + len(config.EXTRA_MERGED)
    repos = {pr["repo"] for pr in snapshot["merged"]} | {repo for repo, _ in config.EXTRA_MERGED}
    note = f"{count} pull requests in {len(repos)} projects I don't own"
    return card(68, f"Merged in: {note}", title("merged in", note, 41))


def heading():
    return card(68, "Open source projects", title("projects", "gh repo list", 41))


def details(project, repo, downloads):
    """Language, stars, downloads and tags on one line, as many as fit."""
    x, y, right = 24, 130, 406
    language = project.language or repo.get("language") or "Code"
    parts = [f'<circle cx="{x + 5}" cy="{y - 4.5}" r="5" fill="{ACCENT}"/>', text(x + 17, y, language, 13, TEXT, True)]
    x += 17 + text_width(language, 13) + 16
    if repo.get("stars"):
        stars = metrics.compact(repo["stars"])
        parts = [*parts, f'<path d="{STAR}" transform="translate({x:.1f} {y - 10.5})" fill="{HOT}"/>', text(x + 17, y, stars, 13, TEXT, True)]
        x += 17 + text_width(stars, 13) + 16
    extras = [f"↓ {metrics.compact(downloads)}/mo"] if downloads else []
    for item in [*extras, *project.tags]:
        if x + text_width(item, 12) > right:
            break
        parts = [*parts, text(x, y, item, 12, DIM)]
        x += text_width(item, 12) + 14
    return "".join(parts)


def project_card(project, snapshot):
    width = 430
    repo = snapshot["repos"].get(project.repo, {})
    lines = metrics.wrap(project.about, 46, 2)
    blink = "".join(f'<rect class="p" style="animation-delay:{i * .3:.1f}s" x="{width - 24 - (4 - i) * 14}" y="29" width="11" height="11" rx="2.5" '
                    f'fill="{RAMP[5 - i]}"/>' for i in range(4))
    body = (icon("repo", 22, 24, 21, DIM) + text(52, 41, project.repo, 17, HOT, True) + blink
            + "".join(text(24, 74 + i * 21, line, 13, DIM) for i, line in enumerate(lines))
            + details(project, repo, snapshot["downloads"].get(project.npm)))
    return card(152, f"{project.repo}: {project.about}", body, width)


def more_card(item, snapshot):
    """A small button: which project, and where it leads."""
    label = item.label.format(**snapshot["community"])
    body = (icon(item.icon, 20, 20, 26, ACCENT) + text(62, 28, item.project, 12, DIM) + text(62, 47, label, 14, TEXT, True)
            + f'<path class="p" d="M262 27l6 6-6 6" fill="none" stroke="{HOT}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    return card(66, f"{item.project}: {label}", body, 286)


def cards(snapshot):
    return {**{f"project-{project.repo}": project_card(project, snapshot) for project in config.PROJECTS},
            **{f"more-{item.key}": more_card(item, snapshot) for item in config.MORE}}
