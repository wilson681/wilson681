"""Shared paths and self-contained terminal SVG primitives."""
import json
import os
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BG, PANEL, BORDER = "#0d1117", "#10151d", "#26303c"
TEXT, MUTED, GREEN = "#d4dce6", "#8190a2", "#69f0a0"
STATIC = os.environ.get("STATIC") == "1"


def profile():
    return json.loads((ROOT / "profile.json").read_text())


def text(x, y, value, fill=TEXT, size=12, extra=""):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{escape(str(value))}</text>'


def frame(width, height, title, description):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        '<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace}'
        '@keyframes reveal{from{opacity:0;transform:translateY(-5px)}to{opacity:1;transform:translateY(0)}}'
        '.reveal{animation:reveal .35s ease-out both;animation-delay:var(--delay,0s)}'
        '@media(prefers-reduced-motion:reduce){.reveal{animation:none}.typing{display:none}.still{display:inline}}'
        '</style>',
        f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'<path d="M1 42H{width-1}" stroke="{BORDER}"/>',
        '<circle cx="20" cy="21" r="4" fill="#ff5f57"/><circle cx="35" cy="21" r="4" fill="#febc2e"/><circle cx="50" cy="21" r="4" fill="#28c840"/>',
        text(68, 25, title, MUTED, 10),
    ]


def reveal(content, delay):
    return content if STATIC else f'<g class="reveal" style="--delay:{delay:.3f}s">{content}</g>'


def save_svg(parts, path):
    Path(path).write_text("\n".join(parts + ["</svg>"]) + "\n")
