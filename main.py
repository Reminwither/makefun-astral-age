#!/usr/bin/env python3
"""Copy the keyframe sheet next to this file to the output entry.png and print that path."""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DEST = os.path.join(OUT_DIR, "entry.png")


def main():
    parent = os.path.dirname(DEST)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "keyframes.jpg"), DEST)
    print(DEST)


if __name__ == "__main__":
    main()
