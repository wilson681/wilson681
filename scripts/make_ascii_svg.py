"""Render a monochrome portrait that types once, row by row."""
import argparse
from PIL import Image
from common import ROOT, STATIC, MUTED, GREEN, frame, text, save_svg, profile

RAMP = " .`:-=+*cs#%@"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(ROOT / "source-prepped.png"))
    parser.add_argument("--label", default="github avatar / ascii")
    args = parser.parse_args()
    # Character cells are roughly twice as tall as wide: resize the original accordingly.
    source = Image.open(args.source).convert("L")
    ratio = source.width / source.height
    width = min(90, round(46 * 2 * ratio))
    height = min(46, round(90 / ratio / 2))
    source = source.resize((width, height), Image.Resampling.LANCZOS)
    canvas = Image.new("L", (90, 46), 255)
    canvas.paste(source, ((90-width)//2, (46-height)//2))
    parts = frame(370, 356, "avatar.txt / ascii", f"ASCII rendering of {profile()['username']}'s {args.label}. Prints row by row.")
    parts.append(text(20, 67, "$ cat avatar.txt", GREEN, 11))
    rows, definitions, animated = [], [], []
    for row in range(46):
        chars = "".join(RAMP[min(len(RAMP)-1, round((255-canvas.getpixel((col, row))) / 255 * (len(RAMP)-1)))] for col in range(90))
        y, begin = 87 + row * 5.2, .15 + row * .035
        line = text(23, round(y, 2), chars, "#c9d1d9", 5.8, 'xml:space="preserve" textLength="324" lengthAdjust="spacingAndGlyphs"')
        rows.append(line)
        # The base state stays visible in viewers without animation support.
        definitions.append(f'<clipPath id="row-{row}"><rect x="22" y="{y-5.2:.2f}" width="326" height="5.6"><set attributeName="width" to="0" begin="0s" dur="{begin:.3f}s"/><animate attributeName="width" from="0" to="326" begin="{begin:.3f}s" dur=".20s" fill="freeze"/></rect></clipPath>')
        animated.append(f'<g clip-path="url(#row-{row})">{line}</g>')
        animated.append(f'<rect x="22" y="{y-4.5:.2f}" width="3" height="4.5" fill="{GREEN}" opacity="0"><set attributeName="opacity" to=".8" begin="{begin:.3f}s" dur=".20s"/><animate attributeName="x" from="22" to="346" begin="{begin:.3f}s" dur=".20s" fill="freeze"/></rect>')
    if STATIC:
        parts.extend(rows)
    else:
        parts += ['<defs>' + ''.join(definitions) + '</defs>', '<g class="typing">' + ''.join(animated) + '</g>', '<g class="still" display="none">' + ''.join(rows) + '</g>']
    parts.append(text(20, 339, args.label, MUTED, 9))
    save_svg(parts, ROOT / "avi-ascii.svg")


if __name__ == "__main__":
    main()
