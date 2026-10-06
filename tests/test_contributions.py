import sys
import unittest
from pathlib import Path
from datetime import date, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fetch_contributions import parse_calendar, statistics


def calendar(counts, start=date(2026, 1, 1)):
    return [{"date": (start + timedelta(days=i)).isoformat(), "count": count,
             "level": min(count, 4)} for i, count in enumerate(counts)]


class CalendarTests(unittest.TestCase):
    def test_tooltips_and_chronological_order(self):
        html = '''<td id="b" data-date="2026-01-02" data-level="4"></td>
        <tool-tip for="b">1,234 contributions on January 2nd.</tool-tip>
        <td id="a" data-date="2026-01-01" data-level="0"></td>
        <tool-tip for="a">No contributions on January 1st.</tool-tip>'''
        days = parse_calendar(html)
        self.assertEqual([d["count"] for d in days], [0, 1234])

    def test_data_count_and_singular_aria_label(self):
        days = parse_calendar('''<rect data-date="2026-01-01" data-level="1" data-count="3"/>
        <td data-date="2026-01-02" data-level="1" aria-label="1 contribution on January 2nd."></td>''')
        self.assertEqual([d["count"] for d in days], [3, 1])

    def test_reject_empty_missing_counts_duplicates_and_gaps(self):
        for html in ["<html>Unavailable</html>",
                     '<td data-date="2026-01-01" data-level="0"></td>',
                     '<td data-date="2026-01-01" data-level="0" data-count="0"></td>' * 2,
                     '<td data-date="2026-01-01" data-level="0" data-count="0"></td><td data-date="2026-01-03" data-level="0" data-count="0"></td>']:
            with self.subTest(html=html), self.assertRaises(ValueError):
                parse_calendar(html)

    def test_streak_today_still_in_progress(self):
        result = statistics(calendar([0, 2, 3, 1, 0]))
        self.assertEqual(result["current_streak"], 3)
        self.assertEqual(result["longest_streak"], 3)
        self.assertEqual(result["total"], 6)

    def test_broken_streak_and_all_zero(self):
        self.assertEqual(statistics(calendar([3, 1, 0, 0]))["current_streak"], 0)
        self.assertEqual(statistics(calendar([0, 0]))["longest_streak"], 0)
        self.assertEqual(statistics(calendar([2, 3]))["current_streak"], 2)

    def test_month_boundaries_and_best_day(self):
        result = statistics(calendar([2, 7, 0], start=date(2025, 12, 31)))
        self.assertEqual(result["monthly_totals"], {"2025-12": 2, "2026-01": 7})
        self.assertEqual(result["best_day"]["date"], "2026-01-01")


if __name__ == "__main__":
    unittest.main()
