"""Reads the live numbers. Only public data is requested, so the result is the same for every token."""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """
query($login: String!, $merged: String!, $open: String!, $community: String!, $prs: String!, $issues: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions
      weeks { contributionDays { date contributionCount contributionLevel } } } }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { totalCount
      nodes { name stargazerCount primaryLanguage { name }
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } } }
  }
  merged: search(query: $merged, type: ISSUE, first: 100) { issueCount
    nodes { ... on PullRequest { number title mergedAt mergeCommit { oid } repository { nameWithOwner } } } }
  open: search(query: $open, type: ISSUE, first: 100) {
    nodes { ... on PullRequest { number repository { nameWithOwner } } } }
  community: search(query: $community, type: ISSUE, first: 100) { issueCount
    nodes { ... on PullRequest { author { login __typename } } } }
  prs: search(query: $prs, type: ISSUE, first: 1) { issueCount }
  issues: search(query: $issues, type: ISSUE, first: 1) { issueCount }
UPSTREAM
}"""


def build_query(repos):
    """Adds one star count per upstream project."""
    bad = [repo for repo in repos if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo)]
    if bad:
        raise ValueError(f"not a repository name: {bad}")
    parts = [f'  up{i}: repository(owner: "{repo.split("/")[0]}", name: "{repo.split("/")[1]}") {{ nameWithOwner stargazerCount }}'
             for i, repo in enumerate(repos)]
    return QUERY.replace("UPSTREAM", "\n".join(parts))


class DataError(RuntimeError):
    """GitHub answered, but not with something worth publishing."""


def request_json(url, token=None, payload=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "pixel-profile"}
    if token:
        headers = {**headers, "Authorization": f"Bearer {token}"}
    body = json.dumps(payload).encode() if payload else None
    with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=30) as reply:
        return json.load(reply)


def npm_downloads(packages):
    """Downloads in the last month. Optional: a package that cannot be read is left out, with a warning."""
    result = {}
    for package in packages:
        try:
            reply = request_json(f"https://api.npmjs.org/downloads/point/last-month/{package}")
            result = {**result, package: int(reply["downloads"])}
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as error:
            print(f"warning: no npm downloads for {package}: {error}", file=sys.stderr)
    return result


def community(result):
    """Merged pull requests by other people, without bots."""
    authors = [pr["author"] for pr in result["nodes"] if pr and pr.get("author")]
    bots = [author for author in authors if author["__typename"] == "Bot"]
    return {"prs": result["issueCount"] - len(bots), "people": len({a["login"] for a in authors if a not in bots})}


def to_snapshot(data, commits, downloads, user):
    if not data.get("user"):
        raise DataError(f"GitHub returned no user {user}")
    calendar = data["user"]["contributionsCollection"]["contributionCalendar"]
    repos = data["user"]["repositories"]
    weeks = [[{"date": d["date"], "count": d["contributionCount"], "level": LEVELS[d["contributionLevel"]]}
              for d in week["contributionDays"]] for week in calendar["weeks"]]
    edges = [edge for repo in repos["nodes"] if repo["name"] != user for edge in repo["languages"]["edges"]]
    names = {edge["node"]["name"] for edge in edges}
    merged = sorted((pr for pr in data["merged"]["nodes"] if pr), key=lambda pr: pr["mergedAt"], reverse=True)
    return {
        "today": weeks[-1][-1]["date"] if weeks else "",
        "contributions": {"total": calendar["totalContributions"], "weeks": weeks},
        "counts": {"commits": commits, "prs": data["prs"]["issueCount"], "issues": data["issues"]["issueCount"],
                   "upstream": data["merged"]["issueCount"], "repos": repos["totalCount"],
                   "stars": sum(repo["stargazerCount"] for repo in repos["nodes"])},
        "languages": {name: sum(e["size"] for e in edges if e["node"]["name"] == name) for name in sorted(names)},
        "merged": [{"repo": pr["repository"]["nameWithOwner"], "number": pr["number"], "title": pr["title"],
                    "date": pr["mergedAt"][:10], "sha": (pr["mergeCommit"] or {}).get("oid", "")[:7]} for pr in merged],
        "repos": {repo["name"]: {"stars": repo["stargazerCount"], "language": (repo["primaryLanguage"] or {}).get("name", "")}
                  for repo in repos["nodes"]},
        "downloads": downloads,
        "community": community(data["community"]),
        "open": [{"repo": pr["repository"]["nameWithOwner"], "number": pr["number"]} for pr in data["open"]["nodes"] if pr],
        "upstream_stars": {value["nameWithOwner"]: value["stargazerCount"]
                           for key, value in data.items() if re.fullmatch(r"up\d+", key) and value},
    }


def validate(snapshot):
    """Stop before publishing half an answer; the previous cards then stay online."""
    if len(snapshot["contributions"]["weeks"]) < 50:
        raise DataError("the contribution calendar is incomplete")
    bad = [name for name, value in snapshot["counts"].items() if not isinstance(value, int) or value < 0]
    if bad:
        raise DataError(f"missing counts: {', '.join(bad)}")
    return snapshot


def fetch(user, packages, upstream_repos, community_repo):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise DataError("set GITHUB_TOKEN")
    elsewhere = f"is:public author:{user} -user:{user}"
    variables = {"login": user, "merged": f"is:pr is:merged {elsewhere}", "open": f"is:pr is:open {elsewhere}",
                 "community": f"is:pr is:merged is:public repo:{community_repo} -author:{user}",
                 "prs": f"is:pr is:public author:{user}",
                 "issues": f"is:issue is:public author:{user}"}
    reply = request_json(f"{API}/graphql", token, {"query": build_query(upstream_repos), "variables": variables})
    if reply.get("errors"):
        raise DataError("; ".join(error["message"] for error in reply["errors"]))
    search = urllib.parse.urlencode({"q": f"author:{user} is:public", "per_page": 1})
    commits = request_json(f"{API}/search/commits?{search}", token)
    if commits.get("incomplete_results"):
        raise DataError("the commit search timed out")
    return validate(to_snapshot(reply["data"], commits["total_count"], npm_downloads(packages), user))
