#!/usr/bin/env python3
"""news-image-20261205 entrypoint (Python 3.13, standard library only).

The entry is the broadsheet image entry.png beside this file: 40 verified
stories from Saturday 5 December 2026, composed with Python + PIL and
AI-generated illustrations. This program copies it to the output directory
the grader provides, so both runs write the same bytes.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(path):
    """(width, height) of a PNG or JPEG from its first bytes, else None."""
    with open(path, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    png_sig = b"\x89PNG\r\n\x1a\n"
    if len(head) >= 24 and head[:8] == png_sig and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", head[at + 5:at + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def gate_warnings(path):
    """Each gate limit the picture is past, as one line per limit."""
    size = os.path.getsize(path)
    dims = picture_size(path)
    found = []
    if size > MAX_BYTES:
        found.append(f"picture cap: entry.png is {size:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        found.append("picture: entry.png is neither a PNG nor a JPEG")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    return found


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print(f"main.py: {src} is missing — the entry image must sit beside main.py",
              file=sys.stderr)
        sys.exit(2)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    src_hash = hashlib.sha256(open(src, "rb").read()).hexdigest()
    dst_hash = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    if src_hash != dst_hash:
        print("main.py: copy mismatch: source and output differ", file=sys.stderr)
        sys.exit(1)
    for line in gate_warnings(dst):
        print(f"main.py: {line}", file=sys.stderr)
    size = os.path.getsize(dst)
    dims = picture_size(dst)
    print(f"main.py: copied entry.png ({size:,} bytes, {dims[0]}x{dims[1]} px)")


if __name__ == "__main__":
    main()
