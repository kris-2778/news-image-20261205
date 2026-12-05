#!/usr/bin/env python3
"""make.fun bounty: Sum up 5 December's world news in one image.

Writes one image to /output/entry.png. The image is bundled in this
repository (entry.png) and is copied verbatim: no network access, no
randomness, no timestamps — running this program twice produces
byte-identical output. See render.py for how entry.png was drawn and
brief.md for the sources behind every headline.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    sys.exit(main())
