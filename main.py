#!/usr/bin/env python3
"""Entrypoint for the Dec 5 2026 news-image entry.

Copies the pre-rendered entry.png (same folder) to /output/entry.png.
Stdlib only, no network, no randomness, no timestamps.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"),
                    "/output/entry.png")


if __name__ == "__main__":
    main()
