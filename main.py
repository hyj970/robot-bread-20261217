#!/usr/bin/env python3
"""Write the entry image for 'A Friendly Robot Trying to Bake Bread'.

Copies the bundled robot.png to /output/entry.png after validating that it
is a whole PNG, at most 1 MiB, and at most 1024x1024 pixels. Stdlib only,
no network.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def validate_png(path):
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry size {size} outside 1..{MAX_BYTES} bytes")
    with open(path, "rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or not header.startswith(PNG_MAGIC):
        raise ValueError("entry is not a PNG (bad magic)")
    if header[12:16] != b"IHDR":
        raise ValueError("entry PNG missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
        raise ValueError(f"entry dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}")
    return width, height, size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "robot.png")
    dst = "/output/entry.png"
    if not os.path.isfile(src):
        print(f"error: bundled image not found: {src}", file=sys.stderr)
        return 1
    try:
        width, height, size = validate_png(src)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    # Re-validate what actually landed in /output.
    try:
        out_w, out_h, out_size = validate_png(dst)
    except (OSError, ValueError) as exc:
        print(f"error: output validation failed: {exc}", file=sys.stderr)
        return 1
    if (out_w, out_h, out_size) != (width, height, size):
        print("error: output does not match source", file=sys.stderr)
        return 1
    print(f"wrote {dst}: {out_w}x{out_h} PNG, {out_size} bytes (the lopsided loaf)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
