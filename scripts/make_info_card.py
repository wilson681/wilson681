"""Render editable public profile facts from profile.json."""
from common import ROOT, MUTED, GREEN, BORDER, frame, text, reveal, save_svg, profile


def main():
    data = profile()
    parts = frame(490, 356, "profile.conf / neofetch", f"{data['name']} (@{data['username']}). " + ". ".join(f"{k}: {v}" for k, v in data["rows"]))
    parts += [reveal(text(25, 78, f"{data['name']}@github", GREEN, 21), .1),
              reveal(text(25, 101, data["tagline"], MUTED, 11), .2),
              f'<path d="M25 117H465" stroke="{BORDER}"/>']
    for index, (key, value) in enumerate(data["rows"]):
        y = 143 + index * 24
        parts.append(reveal(text(25, y, key, GREEN, 11) + text(111, y, value, size=11), .3 + index * .13))
    parts.append(reveal(text(25, 278, "PUBLIC REPOSITORIES", MUTED, 9), 1))
    for index, name in enumerate(data["highlights"][:3]):
        parts.append(reveal(text(25, 298 + index * 18, f"↳ {name}", size=10), 1.1 + index * .12))
    save_svg(parts, ROOT / "info-card.svg")


if __name__ == "__main__":
    main()
