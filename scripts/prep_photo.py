"""Isolate a photo, apply CLAHE, and composite it on a pure white background."""
import argparse
import cv2
import numpy as np
from PIL import Image, ImageOps
from common import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--keep-background", action="store_true", help="For already isolated images or the GitHub identicon")
    parser.add_argument("--output", default=str(ROOT / "source-prepped.png"))
    args = parser.parse_args()
    source = ImageOps.exif_transpose(Image.open(args.image)).convert("RGBA")
    if not args.keep_background:
        try:
            from rembg import remove
        except ImportError as exc:
            raise SystemExit("Photo background removal requires Python 3.11+ and scripts/requirements-portrait.txt") from exc
        source = remove(source)
    alpha = np.array(source.getchannel("A")) / 255.0
    gray = np.array(source.convert("L"))
    gray = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(gray)
    result = (gray * alpha + 255 * (1 - alpha)).astype(np.uint8)
    result = ImageOps.autocontrast(Image.fromarray(result), cutoff=1)
    result.save(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
