"""Writes the "merged in" part of README.md from config.py: PYTHONPATH=scripts python3 -m pixel_profile.readme"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from . import config

README = Path(__file__).resolve().parents[2] / "README.md"
START, END = "<!-- merged:start (python3 -m pixel_profile.readme) -->", "<!-- merged:end -->"
CARDS = f"https://raw.githubusercontent.com/{config.USER}/{config.USER}/cards"
OPEN_PRS = f"https://github.com/search?q=is%3Apr+is%3Aopen+author%3A{config.USER}+-user%3A{config.USER}&type=pullrequests"


def pull_url(repo, number):
    return f"https://github.com/{repo}/pull/{number}"


def card_link(url, name, alt):
    safe = escape(alt.replace("`", ""), {'"': "&quot;"})
    return f'<a href="{escape(url)}"><img src="{CARDS}/{name}.svg" width="100%" alt="{safe}" /></a>'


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
    return "\n".join([START, *cards, card_link(OPEN_PRS, "review", "In review: my open pull requests in other projects"), "",
                      "<details><summary>Every merged pull request, with links</summary>", "", *items, "", "</details>", END])


def main():
    current = README.read_text(encoding="utf-8")
    updated, found = re.subn(f"{re.escape(START)}.*?{re.escape(END)}", lambda _: merged_section(), current, flags=re.S)
    if found != 1:
        raise SystemExit("error: the merged:start and merged:end marks are missing from README.md")
    README.write_text(updated, encoding="utf-8")
    print("README.md updated" if updated != current else "README.md was already up to date")


if __name__ == "__main__":
    main()
