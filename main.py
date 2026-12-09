#!/usr/bin/env python3
"""make.fun entry point: publish the keyframe sheet as entry.png."""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DEST = os.path.join(OUT_DIR, "entry.png")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "keyframes.jpg"), DEST)
    print(DEST)


if __name__ == "__main__":
    main()
