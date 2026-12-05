#!/usr/bin/env python3
"""Entrypoint for the Dec 5 2026 news-image bounty: copy entry.png to /output."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = "/output/entry.png"

os.makedirs("/output", exist_ok=True)
shutil.copyfile(SRC, DST)
print(DST)
