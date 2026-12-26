"""A small made-up snapshot, so tests never touch the network."""
import datetime as dt


def make_weeks(today=dt.date(2026, 12, 26), streak=21, weeks=53):
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 7 * (weeks - 1))
    days = [start + dt.timedelta(days=i) for i in range((today - start).days + 1)]
    cells = []
    for day in days:
        age = (today - day).days
        count = 40 + age if age < streak else (7 if age % 9 == 0 and age > streak else 0)
        cells.append({"date": day.isoformat(), "count": count, "level": min(4, (count + 19) // 20)})
    return [cells[i:i + 7] for i in range(0, len(cells), 7)]


def make_snapshot(**overrides):
    weeks = make_weeks()
    base = {
        "today": "2026-12-26",
        "contributions": {"total": 5870, "weeks": weeks},
        "counts": {"commits": 580, "prs": 87, "issues": 44, "upstream": 20, "repos": 10, "stars": 7},
        "languages": {"TypeScript": 9000, "Swift": 400, "Shell": 200, "CSS": 200, "JavaScript": 200, "HTML": 5},
        "merged": [
            {"repo": "invertase/react-native-firebase", "number": 9529, "date": "2026-12-22", "sha": "abcdef1",
             "title": "fix(crashlytics): pass setCrashlyticsCollectionEnabled to the native SDK immediately"},
            {"repo": "react-native-netinfo/react-native-netinfo", "number": 825, "date": "2026-12-15", "sha": "1234567",
             "title": "fix(android): mark the <wifi> hardware & feature as not required"},
        ],
        "repos": {
            "release-lint": {"stars": 4, "language": "TypeScript"},
            "exercise-moose": {"stars": 1, "language": "Swift"},
        },
        "downloads": {"app-release-lint": 2188},
        "community": {"prs": 22, "people": 7},
        "upstream_stars": {"expo/eas-cli": 1412, "react/react-native": 127246},
        "open": [{"repo": "react/react-native", "number": 60432}, {"repo": "react/react-native", "number": 60399},
                 {"repo": "wix/Detox", "number": 5006}],
    }
    return {**base, **overrides}
