"""Fetch the public GitHub calendar. No credentials or API tokens required."""
import argparse
import json
import re
from collections import defaultdict
from datetime import date, timedelta

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from common import ROOT, profile


def parse_calendar(html):
    soup = BeautifulSoup(html, "html.parser")
    tips = {t.get("for"): t.get_text(" ", strip=True) for t in soup.select("tool-tip[for]")}
    days = []
    for cell in soup.select("[data-date][data-level]"):
        day = date.fromisoformat(cell["data-date"])
        level = int(cell["data-level"])
        label = tips.get(cell.get("id"), cell.get("aria-label", ""))
        if cell.has_attr("data-count"):
            count = int(cell["data-count"])
        else:
            match = re.search(r"\b(No|[\d,]+) contributions?\b", label, re.I)
            if not match:
                raise ValueError(f"Missing contribution count for {day}; GitHub markup may have changed")
            count = 0 if match[1].lower() == "no" else int(match[1].replace(",", ""))
        if count < 0 or level not in range(5) or (count == 0) != (level == 0):
            raise ValueError(f"Invalid calendar cell for {day}")
        days.append({"date": day.isoformat(), "count": count, "level": level})
    days.sort(key=lambda d: d["date"])
    if not days:
        raise ValueError("No contribution cells found; refusing to replace existing data")
    for previous, current in zip(days, days[1:]):
        if date.fromisoformat(current["date"]) - date.fromisoformat(previous["date"]) != timedelta(days=1):
            raise ValueError("Calendar has duplicate or missing dates")
    return days


def statistics(days):
    longest = run = 0
    monthly = defaultdict(int)
    for day in days:
        run = run + 1 if day["count"] else 0
        longest = max(longest, run)
        monthly[day["date"][:7]] += day["count"]
    # A zero today does not break yesterday's active streak until today ends.
    current = 0
    streak_days = days if days[-1]["count"] else days[:-1]
    for day in reversed(streak_days):
        if not day["count"]:
            break
        current += 1
    return {"total": sum(d["count"] for d in days), "current_streak": current,
            "longest_streak": longest, "active_days": sum(d["count"] > 0 for d in days),
            "best_day": max(days, key=lambda d: d["count"]), "monthly_totals": dict(monthly)}


def fetch(username):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username):
        raise ValueError("Invalid GitHub username")
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
    url = f"https://github.com/users/{username}/contributions"
    response = session.get(url, headers={"User-Agent": "github-profile-art/1.0", "Accept-Language": "en-US"}, timeout=(10, 40))
    response.raise_for_status()
    days = parse_calendar(response.text)
    # The public endpoint includes its current week-aligned, roughly yearly window.
    if not 350 <= len(days) <= 378:
        raise ValueError(f"Unexpected calendar size: {len(days)} days")
    return {"username": username, "source": url, "as_of": days[-1]["date"],
            "from": days[0]["date"], "days": days, "stats": statistics(days)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default=profile()["username"])
    args = parser.parse_args()
    result = fetch(args.username)
    target = ROOT / "data/contributions.json"
    target.parent.mkdir(exist_ok=True)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(target)
    print(f"{result['username']}: {result['stats']['total']} contributions, through {result['as_of']}")
