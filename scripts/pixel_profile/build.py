"""Builds every card: python3 -m pixel_profile.build --out dist [--snapshot data.json | --save data.json]"""
import argparse
import json
import sys
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

from . import config, github_data
from .cards import activity, intro, projects, upstream, work


def render_all(snapshot):
    return {
        "hero": intro.hero(), **intro.links(), "log": intro.log(snapshot), "stack": intro.stack(),
        "stats": activity.stats(snapshot), "streak": activity.streak(snapshot), "push": activity.push(snapshot),
        "merged": projects.merged_heading(snapshot), **upstream.cards(snapshot), "review": upstream.review(snapshot),
        "projects": projects.heading(), **projects.cards(snapshot),
        "budgetsum": work.budgetsum(), "clients": work.clients(), "agents": work.agents(),
    }


def write(cards, out):
    for svg in cards.values():
        ET.fromstring(svg)  # check them all before writing any
    out.mkdir(parents=True, exist_ok=True)
    for name, svg in cards.items():
        (out / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"wrote {len(cards)} cards to {out} ({sum(len(s.encode()) for s in cards.values()) // 1024} KB)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("dist"))
    parser.add_argument("--snapshot", type=Path, help="build from saved data instead of GitHub")
    parser.add_argument("--save", type=Path, help="also save the fetched data")
    args = parser.parse_args()
    try:
        snapshot = json.loads(args.snapshot.read_text(encoding="utf-8")) if args.snapshot else \
            github_data.fetch(config.USER, [p.npm for p in config.PROJECTS if p.npm], [p.repo for p in config.UPSTREAM],
                              config.COMMUNITY_REPO)
    except (github_data.DataError, urllib.error.URLError, TimeoutError) as error:
        sys.exit(f"error: {error}. Nothing was written.")
    if args.save:
        args.save.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")
    print(f"contributions {snapshot['contributions']['total']}, {snapshot['counts']}")
    write(render_all(snapshot), args.out)


if __name__ == "__main__":
    main()
