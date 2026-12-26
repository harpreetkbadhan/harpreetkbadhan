import copy
import unittest

from pixel_profile import github_data as gd
from tests.sample import make_snapshot


def response():
    day = {"date": "2026-12-26", "contributionCount": 4, "contributionLevel": "FIRST_QUARTILE"}
    repo = {"name": "release-lint", "stargazerCount": 4, "primaryLanguage": {"name": "TypeScript"},
            "languages": {"edges": [{"size": 10, "node": {"name": "TypeScript"}}]}}
    own = {**repo, "name": "me", "stargazerCount": 0, "primaryLanguage": None,
           "languages": {"edges": [{"size": 99, "node": {"name": "Python"}}]}}
    pr = {"number": 1, "title": "fix: a", "mergedAt": "2026-12-22T16:59:01Z", "mergeCommit": {"oid": "abcdef1234"},
          "repository": {"nameWithOwner": "a/b"}}
    return {
        "user": {"contributionsCollection": {"contributionCalendar": {"totalContributions": 4, "weeks": [{"contributionDays": [day]}]}},
                 "repositories": {"totalCount": 2, "nodes": [repo, own]}},
        "merged": {"issueCount": 2, "nodes": [{**pr, "mergedAt": "2026-12-01T00:00:00Z", "number": 2}, pr]},
        "open": {"nodes": [{"number": 7, "repository": {"nameWithOwner": "c/d"}}, {}]},
        "up0": {"nameWithOwner": "a/b", "stargazerCount": 12}, "up1": None,
        "community": {"issueCount": 4, "nodes": [{"author": {"login": n, "__typename": kind}} for n, kind in
                                                  (("ann", "User"), ("ann", "User"), ("bo", "User"), ("dependabot", "Bot"))]},
        "prs": {"issueCount": 87}, "issues": {"issueCount": 44},
    }


class Snapshot(unittest.TestCase):
    def test_shapes_the_response(self):
        snap = gd.to_snapshot(response(), commits=580, downloads={"x": 1}, user="me")
        self.assertEqual(snap["today"], "2026-12-26")
        self.assertEqual(snap["contributions"]["weeks"], [[{"date": "2026-12-26", "count": 4, "level": 1}]])
        self.assertEqual(snap["counts"], {"commits": 580, "prs": 87, "issues": 44, "upstream": 2, "repos": 2, "stars": 4})
        self.assertEqual(snap["merged"][0], {"repo": "a/b", "number": 1, "title": "fix: a", "date": "2026-12-22", "sha": "abcdef1"})

    def test_the_profile_repo_does_not_count_as_a_language(self):
        self.assertEqual(gd.to_snapshot(response(), 1, {}, "me")["languages"], {"TypeScript": 10})

    def test_community_counts_people_not_bots(self):
        self.assertEqual(gd.to_snapshot(response(), 1, {}, "me")["community"], {"prs": 3, "people": 2})

    def test_open_pull_requests_and_upstream_stars(self):
        snap = gd.to_snapshot(response(), 1, {}, "me")
        self.assertEqual(snap["open"], [{"repo": "c/d", "number": 7}])
        self.assertEqual(snap["upstream_stars"], {"a/b": 12})

    def test_query_asks_for_each_upstream_repo(self):
        query = gd.build_query(["a/b", "c/d.e"])
        self.assertIn('up0: repository(owner: "a", name: "b")', query)
        self.assertIn('up1: repository(owner: "c", name: "d.e")', query)
        with self.assertRaises(ValueError):
            gd.build_query(['a/b") { x }'])

    def test_missing_user_fails(self):
        with self.assertRaises(gd.DataError):
            gd.to_snapshot({**response(), "user": None}, 1, {}, "me")

    def test_validate(self):
        gd.validate(make_snapshot())
        broken = copy.deepcopy(make_snapshot())
        broken["contributions"]["weeks"] = []
        with self.assertRaises(gd.DataError):
            gd.validate(broken)
        with self.assertRaises(gd.DataError):
            gd.validate(make_snapshot(counts={"commits": None}))


if __name__ == "__main__":
    unittest.main()
