"""Render the same rolling activity calendar shown on the signed-out GitHub profile."""
import argparse
import re
from calendar import month_abbr
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from http.client import IncompleteRead
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

SOURCE = "https://github.com/users/Kiruthiga0315/contributions"
PALETTE = ("#423550", "#967AC1", "#C3A4E9", "#E9B0D2", "#FFE0EB")


class ContributionPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tooltips = {}
        self.heading = ""
        self.target = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if fields.get("id") == "js-contribution-activity-description":
            self.target = (tag, None)
        elif tag == "tool-tip" and fields.get("for", "").startswith("contribution-day-component-"):
            key = fields["for"]
            self.tooltips[key] = ""
            self.target = (tag, key)
        elif tag == "td" and "data-date" in fields and "data-level" in fields:
            if "ContributionCalendar-day" in fields.get("class", "").split():
                day = date.fromisoformat(fields["data-date"])
                if day in self.cells:
                    raise ValueError(f"Duplicate calendar date {day}")
                self.cells[day] = int(fields["data-level"]), fields["id"]

    def handle_data(self, text):
        if self.target:
            _, key = self.target
            if key is None:
                self.heading += text
            else:
                self.tooltips[key] += text

    def handle_endtag(self, tag):
        if self.target and self.target[0] == tag:
            self.target = None


def parse_calendar(html, today):
    page = ContributionPage()
    page.feed(html)
    summary = re.fullmatch(r"\s*([\d,]+)\s+contributions?\s+in the last year\s*", page.heading)
    days = sorted(page.cells)
    if not summary or not days:
        raise ValueError(f"GitHub calendar is missing its summary or day cells ({len(days)} dates)")
    first, last = days[0], days[-1]
    # A rolling year can start on the Sunday of its first week.
    earliest = last - timedelta(days=366)
    earliest -= timedelta(days=(earliest.weekday() + 1) % 7)
    latest = last - timedelta(days=364)
    if not earliest <= first <= latest or abs((today - last).days) > 1:
        raise ValueError(f"Unexpected rolling-year calendar range: {first} through {last}")
    if (last - first).days != len(days) - 1:
        raise ValueError("GitHub calendar has missing dates")
    activity = {}
    for day in days:
        level, key = page.cells[day]
        detail = re.match(r"(No|[\d,]+)\s+contributions?\s+on\s+", page.tooltips.get(key, "").strip())
        if not detail or not 0 <= level < len(PALETTE):
            raise ValueError(f"GitHub contribution details missing for {day}")
        value = detail[1]
        count = 0 if value == "No" else int(value.replace(",", ""))
        if bool(count) != bool(level):
            raise ValueError(f"Contribution level and count disagree for {day}")
        activity[day] = (level, count)
    total = int(summary[1].replace(",", ""))
    if sum(count for _, count in activity.values()) != total:
        raise ValueError("Daily contribution sum differs from GitHub’s total")
    return activity, total


def render(activity, total):
    first, last = min(activity), max(activity)
    start_row = (first.weekday() + 1) % 7
    last_week = ((last - first).days + start_row) // 7
    week_spacing = 15 if last_week <= 52 else 14
    colors = "\n".join(f".level-{i}{{fill:{color}}}" for i, color in enumerate(PALETTE))
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="245" viewBox="0 0 900 245" role="img" aria-labelledby="title description">
<title id="title">Moonlit contribution calendar</title>
<desc id="description">{total:,} public GitHub contributions in the last year through {last:%B %d, %Y}.</desc>
<defs>
  <linearGradient id="night"><stop stop-color="#211A31"/><stop offset="1" stop-color="#3E2C50"/></linearGradient>
  <linearGradient id="comet"><stop stop-color="#F6BADA" stop-opacity="0"/><stop offset="1" stop-color="#F6BADA"/></linearGradient>
  <clipPath id="window"><rect x="70" y="97" width="806" height="100" rx="5"/></clipPath>
</defs>
<style>
{colors}
.paw-glow,.comet,.twinkle{{opacity:0}}
@media (prefers-reduced-motion:no-preference){{
  .active{{animation:shimmer 8s ease-in-out infinite;animation-delay:var(--phase)}}
  .comet{{animation:glide 14s ease-in-out infinite}}
  .twinkle{{animation:glimmer 4s ease-in-out infinite}}
  .paw-glow{{animation:glimmer 7s ease-in-out infinite;animation-delay:var(--phase)}}
}}
@keyframes shimmer{{0%,35%,100%{{opacity:0}}16%{{opacity:.85}}}}
@keyframes glimmer{{0%,100%{{opacity:0}}50%{{opacity:1}}}}
@keyframes glide{{
  0%,66%{{transform:translateX(-125px);opacity:0}}
  69%,86%{{opacity:.8}}
  91%,100%{{transform:translateX(900px);opacity:0}}
}}
</style>
<rect x="1" y="1" width="898" height="243" rx="17" fill="url(#night)" stroke="#836993"/>
<rect x="21" y="72" width="858" height="133" rx="11" fill="#251D35" stroke="#564365"/>
<path d="M43 22h13v5H46v7h-5v12h5v6h13v-5h7v10h-6v5H40v-5h-7v-7h-5V35h6v-7h9z" fill="#F6D9A2"/>
<path class="twinkle" d="M70 19h3v7h7v3h-7v7h-3v-7h-7v-3h7z" fill="#FFE0EB"/>
<g font-family="system-ui,sans-serif">
  <text x="88" y="41" font-size="26" font-weight="650" fill="#FFF5F9">Moonlit contribution calendar</text>
  <text x="90" y="61" font-size="14" fill="#E5CEE9">Public activity over the past year</text>
  <text x="864" y="48" text-anchor="end" font-size="24" font-weight="650" fill="#F9C2DE">{total:,} contributions</text>
  <g font-size="12" fill="#DCC9EC">
    <text x="34" y="124">Mon</text><text x="34" y="152">Wed</text><text x="34" y="180">Fri</text>
  </g>
</g>''']
    for day, (level, count) in sorted(activity.items()):
        week, weekday = divmod((day - first).days + start_row, 7)
        x, y = 73 + week_spacing * week, 99 + 14 * weekday
        if day.day == 1 or (day == first and first.day <= 12):
            parts.append(f'<text x="{x}" y="91" fill="#DCC9EC" font-family="system-ui,sans-serif" font-size="12">{month_abbr[day.month]}</text>')
        parts.append(f'<rect class="level-{level}" x="{x}" y="{y}" width="11" height="11" rx="2"><title>{day.isoformat()} · {count} {"contribution" if count == 1 else "contributions"}</title></rect>')
        if level:
            phase = -((week * 2 + weekday) % 17) * .38
            parts.append(f'<rect class="active" style="--phase:{phase:.2f}s" opacity="0" x="{x-1}" y="{y-1}" width="13" height="13" rx="3" fill="none" stroke="#FFE0EB"/>')
    parts.append('''<g clip-path="url(#window)"><g class="comet">
  <path d="M-49 145h63v2h-63z" fill="url(#comet)"/><path d="M14 140h2v5h5v2h-5v5h-2v-5H9v-2h5z" fill="#FFF4DF"/>
</g></g>
<g fill="#E8B4CB">
  <g class="paw-glow" style="--phase:-1s" transform="translate(28 213)"><path d="M0 8h4V4h5v4h4v5H0zM0 0h3v3H0zm6-2h3v4H6zm6 2h3v3h-3z"/></g>
  <g class="paw-glow" style="--phase:-2s" transform="translate(49 220) scale(.7)"><path d="M0 8h4V4h5v4h4v5H0zM0 0h3v3H0zm6-2h3v4H6zm6 2h3v3h-3z"/></g>
</g>
<g fill="#E5CEE9" font-family="system-ui,sans-serif" font-size="14">
  <text x="71" y="229">GitHub public calendar</text>
  <text x="693" y="229">Less</text><text x="818" y="229">More</text>
</g>''')
    for level in range(len(PALETTE)):
        parts.append(f'<rect class="level-{level}" x="{733 + 16 * level}" y="218" width="12" height="12" rx="2"/>')
    return "\n".join([*parts, "</svg>", ""])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    request = Request(SOURCE, headers={"Accept": "text/html", "User-Agent": "Kiruthiga0315-profile-calendar"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=35) as response:
                activity, total = parse_calendar(response.read().decode("utf-8"), datetime.now(timezone.utc).date())
        except (OSError, ValueError, IncompleteRead) as error:
            if attempt == 2:
                raise
            print(f"Calendar fetch or validation failed (attempt {attempt + 1}): {error}", flush=True)
            sleep(5 * (attempt + 1))
        else:
            break
    args.output.write_text(render(activity, total), encoding="utf-8")


if __name__ == "__main__":
    main()
