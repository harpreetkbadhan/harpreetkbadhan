"""Every card must be valid, self-contained, readable without animation, and keep its text inside the frame."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from pixel_profile import config, readme
from pixel_profile.build import render_all
from tests.sample import make_snapshot, make_weeks

SVG = "{http://www.w3.org/2000/svg}"
README = Path(__file__).resolve().parent.parent / "README.md"


def text_box(node):
    size = float(node.get("font-size"))
    width = len("".join(node.itertext())) * size * .6
    x = float(node.get("x"))
    left = {"start": x, "middle": x - width / 2, "end": x - width}[node.get("text-anchor", "start")]
    return left, left + width


class Cards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = render_all(make_snapshot())

    def test_expected_cards(self):
        expected = {"hero", "log", "stack", "stats", "streak", "merged", "projects", "budgetsum", "clients", "agents", "push", "review"}
        expected |= {f"upstream-{project.key}" for project in config.UPSTREAM}
        expected |= {f"more-{item.key}" for item in config.MORE}
        expected |= {f"link-{link.key}" for link in config.LINKS} | {f"project-{p.repo}" for p in config.PROJECTS}
        self.assertEqual(set(self.cards), expected)

    def test_well_formed_and_labelled(self):
        for name, svg in self.cards.items():
            with self.subTest(name):
                root = ET.fromstring(svg)
                self.assertEqual(root.get("role"), "img")
                self.assertTrue(root.get("aria-label"))
                self.assertEqual(root.get("viewBox"), f"0 0 {root.get('width')} {root.get('height')}")

    def test_self_contained(self):
        for name, svg in self.cards.items():
            with self.subTest(name):
                self.assertNotIn("<script", svg)
                self.assertNotRegex(svg, r'(href|src)="(?!data:)')
                self.assertNotRegex(svg, r"url\((?!data:|#)")
                self.assertLess(len(svg.encode()), 400_000)

    def test_motion_can_be_switched_off(self):
        for name, svg in self.cards.items():
            with self.subTest(name):
                self.assertIn("prefers-reduced-motion:reduce", svg)
                self.assertNotRegex(re.sub(r"<style>.*?</style>", "", svg, flags=re.S), r'\sopacity="0"')

    def test_text_stays_inside(self):
        for name, svg in self.cards.items():
            root = ET.fromstring(svg)
            width = float(root.get("width"))
            for node in root.iter(f"{SVG}text"):
                left, right = text_box(node)
                with self.subTest(card=name, text="".join(node.itertext())):
                    self.assertGreaterEqual(left, 12)
                    self.assertLessEqual(right, width - 12)

    def test_text_on_one_line_does_not_overlap(self):
        for name, svg in self.cards.items():
            lines = {}
            for node in ET.fromstring(svg).iter(f"{SVG}text"):
                lines.setdefault(node.get("y"), []).append((*text_box(node), "".join(node.itertext())))
            for boxes in lines.values():
                boxes = sorted(boxes)
                for (_, right, a), (left, _, b) in zip(boxes, boxes[1:]):
                    with self.subTest(card=name, a=a, b=b):
                        self.assertLessEqual(right, left + .5)

    def test_live_numbers_reach_the_cards(self):
        self.assertIn("5,870", self.cards["log"])
        self.assertIn("5,870", self.cards["streak"])
        self.assertIn("5,870/5,870", self.cards["push"])
        self.assertIn("21 day streak", self.cards["log"])
        self.assertIn("#9529", self.cards["log"])
        self.assertIn(f"{20 + len(config.EXTRA_MERGED)} pull requests", self.cards["merged"])

    def test_upstream_cards_show_every_fix_in_full(self):
        for project in config.UPSTREAM:
            words = " ".join("".join(node.itertext()) for node in ET.fromstring(self.cards[f"upstream-{project.key}"]).iter(f"{SVG}text"))
            with self.subTest(project.repo):
                self.assertNotIn("…", words)
                self.assertNotIn("`", words)
                for number, about in project.fixes:
                    self.assertIn(f"#{number}", words)
                    self.assertIn(about.replace("`", "").split()[-1], words)
        self.assertIn("127k", self.cards["upstream-react-native"])

    def test_project_descriptions_are_never_cut(self):
        for project in config.PROJECTS:
            with self.subTest(project.repo):
                self.assertNotIn("…", self.cards[f"project-{project.repo}"])

    def test_project_names_keep_clear_of_the_fixes(self):
        for project in config.UPSTREAM:
            nodes = list(ET.fromstring(self.cards[f"upstream-{project.key}"]).iter(f"{SVG}text"))
            name = next(node for node in nodes if node.text == project.name)
            number = next(node for node in nodes if (node.text or "").startswith("#"))
            with self.subTest(project.name):
                self.assertLessEqual(text_box(name)[1] + 28, text_box(number)[0])

    def test_a_newly_merged_pull_request_joins_its_project_card(self):
        new = {"repo": "expo/eas-cli", "number": 5999, "date": "2026-12-27", "sha": "fffffff", "title": "fix(cli): handle `odd` <names>"}
        snapshot = make_snapshot(merged=[new, *make_snapshot()["merged"]])
        card = render_all(snapshot)["upstream-eas-cli"]
        self.assertIn("#5999", card)
        self.assertIn("handle odd &lt;names&gt;", card)

    def test_more_cards_show_the_live_contributor_count(self):
        self.assertIn("22 PRs from 7 people", self.cards["more-contributors"])

    def test_a_package_without_a_repository_still_names_its_language(self):
        self.assertIn(">TypeScript<", self.cards["project-harpreet-calender"])
        self.assertNotIn(">Code<", self.cards["project-harpreet-calender"])

    def test_review_card_groups_open_pull_requests(self):
        words = ["".join(node.itertext()) for node in ET.fromstring(self.cards["review"]).iter(f"{SVG}text")]
        self.assertIn("3 open pull requests", words)
        self.assertIn("2 PRs", words)
        self.assertIn("#5006", words)

    def test_titles_from_github_are_escaped(self):
        self.assertNotIn("<wifi>", self.cards["log"])


class QuietYear(unittest.TestCase):
    def test_renders_with_no_activity(self):
        weeks = [[{**d, "count": 0, "level": 0} for d in week] for week in make_weeks()]
        snapshot = make_snapshot(contributions={"total": 0, "weeks": weeks}, merged=[], languages={}, repos={}, downloads={}, upstream_stars={}, open=[], community={"prs": 0, "people": 0},
                                 counts=dict.fromkeys(("commits", "prs", "issues", "upstream", "repos", "stars"), 0))
        for name, svg in render_all(snapshot).items():
            with self.subTest(name):
                ET.fromstring(svg)
        self.assertNotIn("0 day streak", render_all(snapshot)["log"])


class Readme(unittest.TestCase):
    def test_every_card_image_exists(self):
        used = set(re.findall(r"/cards/([\w-]+)\.svg", README.read_text(encoding="utf-8")))
        self.assertTrue(used)
        self.assertEqual(used - set(render_all(make_snapshot())), set())

    def test_generated_sections_match_the_config(self):
        for name, section in readme.sections().items():
            with self.subTest(name):
                self.assertIn(section, README.read_text(encoding="utf-8"))

    def test_project_cards_link_to_the_right_place(self):
        section = readme.projects_section()
        self.assertIn('<a href="https://github.com/harpreetkbadhan/release-lint">', section)
        self.assertIn('<a href="https://www.npmjs.com/package/harpreet-calender">', section)

    def test_no_badges_in_another_style(self):
        self.assertNotIn("img.shields.io", README.read_text(encoding="utf-8"))

    def test_every_image_has_alt_text(self):
        for tag in re.findall(r"<img [^>]*>", README.read_text(encoding="utf-8")):
            with self.subTest(tag[:90]):
                self.assertIn("alt=", tag)


if __name__ == "__main__":
    unittest.main()
