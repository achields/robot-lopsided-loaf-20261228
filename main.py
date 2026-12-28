#!/usr/bin/env python3
"""Flour-dusted robot, lopsided loaf, delivered to the gate.

The picture beside this script: a tiny cream-and-teal kitchen robot,
flour piled on its head like a chef hat gone wrong, proudly hoisting a
sourdough loaf nearly its own size. The loaf sags to one side, one
deflated ear flopping over; the flour mound leans the same way, so the two disasters rhyme. This
script proves the file is a whole 1024x1024 JPEG or PNG under 1 MiB,
copies it out, and re-reads the copy byte for byte.
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "robot.jpg"
CAP = 1024 * 1024


def loaf_frame(blob):
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", blob[16:24])
    if blob[:2] != b"\xff\xd8" or blob[-2:] != b"\xff\xd9":
        raise ValueError("robot.jpg is not a whole JPEG or PNG")
    at = 2
    while at + 9 < len(blob):
        marker = blob[at + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", blob[at + 5 : at + 9])
            return width, height
        step = 2 if marker == 0xD8 or 0xD0 <= marker <= 0xD9 else 2 + struct.unpack(">H", blob[at + 2 : at + 4])[0]
        at += step
    raise ValueError("robot.jpg has no frame header")


def main():
    blob = PICTURE.read_bytes()
    if len(blob) > CAP:
        print("robot.jpg is %d bytes, over the 1 MiB cap" % len(blob), file=sys.stderr)
        return 1
    if loaf_frame(blob) != (1024, 1024):
        print("robot.jpg must be exactly 1024x1024", file=sys.stderr)
        return 1
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(blob)
    if (out / "entry.png").read_bytes() != blob:
        print("the copied picture differs from robot.jpg", file=sys.stderr)
        return 1
    print("loaf presented: entry.png 1024x1024, %d bytes" % len(blob))
    return 0


if __name__ == "__main__":
    sys.exit(main())
