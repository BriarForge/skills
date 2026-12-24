#!/usr/bin/env python3
"""Compare two screenshots and say what changed (hover, focus, or nothing).

Usage:
  shot-diff.py BEFORE AFTER [--region X,Y,W,H] [--threshold N] [--out DIFF.png]

Prints the number of changed pixels, the largest change in any colour channel
(maxdiff, 0 to 255) and the box that holds all changes, in screen pixels.
--threshold ignores changes of N levels or less (default 2).
--out saves the AFTER image with changed pixels in red.

Exit codes: 0 something changed, 1 nothing changed, 2 usage or file error.
Needs Pillow.
"""
import argparse
import sys

try:
    from PIL import Image, ImageChops
except ImportError:
    print("shot-diff: Pillow is missing (python3 -m pip install pillow)", file=sys.stderr)
    sys.exit(2)


def region(text):
    try:
        x, y, w, h = (int(v) for v in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError("use X,Y,W,H in whole pixels")
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError("X and Y must be 0 or more, W and H above 0")
    return x, y, x + w, y + h


def main():
    p = argparse.ArgumentParser(description="Compare two screenshots.")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--region", type=region, metavar="X,Y,W,H")
    p.add_argument("--threshold", type=int, default=2)
    p.add_argument("--out")
    a = p.parse_args()

    try:
        before = Image.open(a.before).convert("RGB")
        after = Image.open(a.after).convert("RGB")
    except OSError as e:
        p.error(str(e))
    if before.size != after.size:
        p.error(f"sizes differ: {before.size} and {after.size}; the window may still be resizing")

    box = a.region or (0, 0, *before.size)
    if box[2] > before.width or box[3] > before.height:
        p.error(f"region is outside the {before.width}x{before.height} image")

    diff = ImageChops.difference(before.crop(box), after.crop(box))
    r, g, b = diff.split()
    strongest = ImageChops.lighter(ImageChops.lighter(r, g), b)
    mask = strongest.point(lambda v: 255 if v > a.threshold else 0)
    changed = mask.histogram()[255]
    if a.out:
        marked = after.copy()
        marked.paste((255, 0, 0), box, mask)
        marked.save(a.out)
    if not changed:
        print("changed=0")
        return 1
    x0, y0, x1, y1 = mask.getbbox()
    print(f"changed={changed} maxdiff={strongest.getextrema()[1]} "
          f"box={box[0] + x0},{box[1] + y0},{x1 - x0},{y1 - y0}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
