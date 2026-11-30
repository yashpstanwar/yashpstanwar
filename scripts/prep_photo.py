#!/usr/bin/env python3
"""
Prep a portrait photo into a clean high-contrast grayscale PNG on a pure white
background (source-prepped.png) ready for make_ascii_svg.py.

Usage:
  python scripts/prep_photo.py [source-photo.jpg] [--remove-bg]
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageEnhance, ImageOps


HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_IN = os.path.join(HERE, "..", "source-photo.jpg")
DEFAULT_OUT = os.path.join(HERE, "..", "source-prepped.png")


def prep_photo(src_path, out_path, remove_bg=False):
    im = Image.open(src_path)
    im = ImageOps.exif_transpose(im)

    if remove_bg:
        from rembg import remove
        import cv2

        rgba = remove(im.convert("RGBA"))
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        comp = Image.alpha_composite(bg, rgba).convert("L")
        arr = np.array(comp)
        clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
        arr = clahe.apply(arr)
        out = Image.fromarray(arr, mode="L")
    else:
        # Ideal for already clean / sketch / white-backdrop portraits:
        # convert to grayscale, gently clean near-white background noise, and
        # preserve crisp dark ink/hair strokes.
        gray = im.convert("L")
        gray = ImageEnhance.Contrast(gray).enhance(1.12)
        arr = np.array(gray, dtype=np.uint8)
        arr[arr >= 242] = 255
        out = Image.fromarray(arr, mode="L")

    out.save(out_path)
    print(f"wrote {out_path} ({out.size[0]}x{out.size[1]})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("src", nargs="?", default=DEFAULT_IN)
    parser.add_argument("-o", "--out", default=DEFAULT_OUT)
    parser.add_argument("--remove-bg", action="store_true")
    args = parser.parse_args()
    if not os.path.exists(args.src):
        print(f"source image not found: {args.src}", file=sys.stderr)
        sys.exit(1)
    prep_photo(args.src, args.out, remove_bg=args.remove_bg)
