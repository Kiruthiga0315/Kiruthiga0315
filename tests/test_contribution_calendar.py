from datetime import date, timedelta
from http.client import IncompleteRead
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from xml.etree import ElementTree

from scripts import contribution_calendar as calendar


FIRST = date(2025, 12, 7)
LAST = date(2026, 12, 8)


def calendar_html(missing=None):
    parts = ['<h2 id="js-contribution-activity-description">1 contribution in the last year</h2>']
    for offset in range((LAST - FIRST).days + 1):
        day = FIRST + timedelta(days=offset)
        if day == missing:
            continue
        key = f"contribution-day-component-{offset}"
        level = int(day == LAST)
        detail = "1 contribution" if level else "No contributions"
        parts.append(
            f'<td class="ContributionCalendar-day" data-date="{day}" '
            f'data-level="{level}" id="{key}"></td>'
            f'<tool-tip for="{key}">{detail} on {day}</tool-tip>'
        )
    return "".join(parts)


class ContributionCalendarTests(TestCase):
    def test_inclusive_range_renders_all_367_dates(self):
        activity, total = calendar.parse_calendar(calendar_html(), LAST)
        self.assertEqual((min(activity), max(activity), len(activity), total), (FIRST, LAST, 367, 1))
        svg = ElementTree.fromstring(calendar.render(activity, total))
        titles = svg.findall(".//{http://www.w3.org/2000/svg}rect/{http://www.w3.org/2000/svg}title")
        self.assertEqual(len(titles), 367)
        self.assertEqual(titles[-1].text, "2026-12-08 · 1 contribution")

    def test_missing_interior_date_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing dates"):
            calendar.parse_calendar(calendar_html(missing=FIRST + timedelta(days=1)), LAST)

    def test_truncated_http_response_is_retried(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "calendar.svg"
            truncated = BytesIO()
            truncated.read = Mock(side_effect=IncompleteRead(b"<h2>", 100))
            responses = [truncated, BytesIO(calendar_html().encode("utf-8"))]
            with (
                patch.object(calendar, "urlopen", side_effect=responses) as fetch,
                patch.object(calendar, "sleep"),
                patch.object(calendar, "datetime") as clock,
                patch("sys.argv", ["contribution_calendar.py", str(output)]),
            ):
                clock.now.return_value.date.return_value = LAST
                calendar.main()
            self.assertEqual(fetch.call_count, 2)
            ElementTree.parse(output)
