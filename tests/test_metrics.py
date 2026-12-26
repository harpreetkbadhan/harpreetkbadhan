import datetime as dt
import unittest

from pixel_profile import metrics
from tests.sample import make_weeks


def days(*counts, start=dt.date(2026, 1, 1)):
    return [((start + dt.timedelta(days=i)).isoformat(), c) for i, c in enumerate(counts)]


class Streaks(unittest.TestCase):
    def test_current_and_longest(self):
        current, longest = metrics.streaks(days(1, 1, 1, 0, 1, 1))
        self.assertEqual((current.length, current.start, current.end), (2, "2026-01-05", "2026-01-06"))
        self.assertEqual((longest.length, longest.start, longest.end), (3, "2026-01-01", "2026-01-03"))

    def test_an_empty_today_does_not_break_the_streak(self):
        current, _ = metrics.streaks(days(0, 2, 2, 0))
        self.assertEqual((current.length, current.end), (2, "2026-01-03"))

    def test_two_empty_days_end_it(self):
        self.assertEqual(metrics.streaks(days(2, 2, 0, 0))[0].length, 0)

    def test_no_activity(self):
        current, longest = metrics.streaks(days(0, 0, 0))
        self.assertEqual((current.length, longest.length), (0, 0))
        self.assertEqual(metrics.streaks([])[0].length, 0)

    def test_sample_year(self):
        flat = [(d["date"], d["count"]) for week in make_weeks(streak=21) for d in week]
        self.assertEqual(metrics.streaks(flat)[0].length, 21)

    def test_best_day(self):
        self.assertEqual(metrics.best_day(days(1, 9, 3)), ("2026-01-02", 9))
        self.assertIsNone(metrics.best_day(days(0, 0)))


class Waffle(unittest.TestCase):
    def test_always_fills_every_cell(self):
        for sizes in ({"A": 1}, {"A": 1, "B": 1, "C": 1}, {"A": 900, "B": 40, "C": 21, "D": 20, "E": 19, "F": 5, "G": 1}):
            self.assertEqual(sum(n for _, n in metrics.waffle(sizes)), 100)

    def test_biggest_first_and_limited(self):
        result = metrics.waffle({"B": 10, "A": 80, "C": 5, "D": 3, "E": 1, "F": 1}, top=3)
        self.assertEqual([name for name, _ in result], ["A", "B", "C"])

    def test_languages_too_small_for_a_square_are_left_out(self):
        self.assertEqual(metrics.waffle({"A": 100000, "B": 1}), [("A", 100)])

    def test_empty(self):
        self.assertEqual(metrics.waffle({}), [])


class Text(unittest.TestCase):
    def test_log_blocks(self):
        self.assertEqual(metrics.log_blocks([0, 1, 5870], 12), [0, 1, 12])
        blocks = metrics.log_blocks([580, 87, 44, 10], 12)
        self.assertEqual(blocks, sorted(blocks, reverse=True))

    def test_compact(self):
        self.assertEqual([metrics.compact(n) for n in (7, 2188, 12349, 124226)], ["7", "2,188", "12.3k", "124k"])

    def test_clip(self):
        self.assertEqual(metrics.clip("short", 10), "short")
        self.assertEqual(metrics.clip("a longer sentence", 9), "a longer…")
        self.assertLessEqual(len(metrics.clip("x" * 50, 20)), 20)

    def test_wrap(self):
        self.assertEqual(metrics.wrap("one two three", 7, 2), ["one two", "three"])
        lines = metrics.wrap("one two three four five six", 9, 2)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[1].endswith("…"))
        self.assertTrue(all(len(line) <= 9 for line in lines))

    def test_wrap_does_not_count_code_marks(self):
        self.assertEqual(metrics.wrap("set `CI` to `true`", 14, 2), ["set `CI` to `true`"])
        self.assertNotIn("`", metrics.wrap("a `very` long line that `will` not fit", 10, 1)[0])

    def test_pr_title(self):
        self.assertEqual(metrics.pr_title("fix(app)!: export types"), "export types")
        self.assertEqual(metrics.pr_title("[eas-cli] Stop crashing"), "Stop crashing")
        self.assertEqual(metrics.pr_title("Plain title: kept"), "Plain title: kept")

    def test_short_date(self):
        self.assertEqual(metrics.short_date("2026-12-06"), "Dec 6")


if __name__ == "__main__":
    unittest.main()
