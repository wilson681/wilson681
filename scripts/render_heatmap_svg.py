"""Render the public calendar with a one-shot diagonal reveal."""
import json
from datetime import date, timedelta
from common import ROOT, MUTED, GREEN, BORDER, frame, text, reveal, save_svg

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353", "#69f0a0"]


def render(data):
    days, stats = data["days"], data["stats"]
    first = date.fromisoformat(days[0]["date"])
    start = first - timedelta(days=(first.weekday() + 1) % 7)
    columns = (date.fromisoformat(days[-1]["date"]) - start).days // 7 + 1
    step = min(14.4, 764 / columns)
    size = step - 3.5
    parts = frame(860, 282, "activity.log / public contributions", f"{data['username']}: {stats['total']} contributions from {data['from']} to {data['as_of']}.")
    parts += [text(24, 70, "$ git log --graph --since=1.year", GREEN, 12), text(650, 70, f"as of {data['as_of']}", MUTED, 10)]
    for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        parts.append(text(24, 113 + row * step, label, MUTED, 9))
    previous_month = None
    last_label_x = -100
    for day in days:
        current = date.fromisoformat(day["date"])
        offset = (current - start).days
        col, row = divmod(offset, 7)
        x, y = 64 + col * step, 104 + row * step
        month = (current.year, current.month)
        if month != previous_month and x - last_label_x >= 35:
            parts.append(text(round(x, 2), 94, current.strftime("%b"), MUTED, 9))
            last_label_x = x
        previous_month = month
        level = day["level"]
        if level == 4 and day["count"] == stats["best_day"]["count"]:
            level = 5
        rect = f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" rx="2.4" fill="{PALETTE[level]}"><title>{day["date"]}: {day["count"]} contributions</title></rect>'
        parts.append(reveal(rect, col * .019 + row * .046))
    parts += [text(64, 222, f"{stats['total']:,} contributions in the last year", size=12), text(681, 221, "Less", MUTED, 9)]
    for index, color in enumerate(PALETTE):
        parts.append(f'<rect x="{710+index*14}" y="212" width="10" height="10" rx="2" fill="{color}"/>')
    parts += [text(799, 221, "More", MUTED, 9), f'<path d="M24 237H836" stroke="{BORDER}"/>',
              text(24, 261, f"CURRENT  {stats['current_streak']}d", GREEN, 10),
              text(205, 261, f"LONGEST  {stats['longest_streak']}d", MUTED, 10),
              text(394, 261, f"ACTIVE  {stats['active_days']} days", MUTED, 10),
              text(638, 261, "github.com / daily sync", MUTED, 10)]
    save_svg(parts, ROOT / "contrib-heatmap.svg")


if __name__ == "__main__":
    render(json.loads((ROOT / "data/contributions.json").read_text()))
