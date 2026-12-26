"""Writes the merged and projects parts of README.md from config.py: PYTHONPATH=scripts python3 -m pixel_profile.readme"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from . import config

README = Path(__file__).resolve().parents[2] / "README.md"
CARDS = f"https://raw.githubusercontent.com/{config.USER}/{config.USER}/cards"
OPEN_PRS = f"https://github.com/search?q=is%3Apr+is%3Aopen+author%3A{config.USER}+-user%3A{config.USER}&type=pullrequests"


def pull_url(repo, number):
    return f"https://github.com/{repo}/pull/{number}"


def marked(name, lines):
    return "\n".join([f"<!-- {name}:start (python3 -m pixel_profile.readme) -->", *lines, f"<!-- {name}:end -->"])


def card_link(url, name, alt, width="100%"):
    safe = escape(alt.replace("`", ""), {'"': "&quot;"})
    return f'<a href="{escape(url)}"><img src="{CARDS}/{name}.svg" width="{width}" alt="{safe}" /></a>'


def project_link(project):
    """One fix opens its pull request; several open the filtered list."""
    if len(project.fixes) == 1:
        return pull_url(project.repo, project.fixes[0][0])
    return f"https://github.com/{project.repo}/pulls?q=is%3Apr+is%3Amerged+author%3A{config.USER}"


def merged_section():
    cards = [card_link(project_link(p), f"upstream-{p.key}", f"{p.name}: " + "; ".join(about for _, about in p.fixes))
             for p in config.UPSTREAM]
    items = [f"- [**{p.name}**](https://github.com/{p.repo}): "
             + " · ".join(f"[#{number}]({pull_url(p.repo, number)}) {about}" for number, about in p.fixes) for p in config.UPSTREAM]
    return marked("merged", [*cards, card_link(OPEN_PRS, "review", "In review: my open pull requests in other projects"), "",
                      "<details><summary>Every merged pull request, with links</summary>", "", *items, "", "</details>"])


def projects_section():
    cards = [card_link(p.url or f"https://github.com/{config.USER}/{p.repo}", f"project-{p.repo}", f"{p.repo}: {p.about}", "49%")
             for p in config.PROJECTS]
    more = [card_link(item.url, f"more-{item.key}", f"{item.project}: {item.alt or item.label}", "32%") for item in config.MORE]
    return marked("projects", ['<div align="center">', "", *cards, "", *more, "", "</div>"])


def sections():
    return {"merged": merged_section(), "projects": projects_section()}


def main():
    current = README.read_text(encoding="utf-8")
    updated = current
    for name, section in sections().items():
        updated, found = re.subn(f"<!-- {name}:start .*?<!-- {name}:end -->", lambda _, new=section: new, updated, flags=re.S)
        if found != 1:
            raise SystemExit(f"error: the {name}:start and {name}:end marks are missing from README.md")
    README.write_text(updated, encoding="utf-8")
    print("README.md updated" if updated != current else "README.md was already up to date")


if __name__ == "__main__":
    main()
