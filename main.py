"""news-image-20261204 entry (Python 3.13, standard library only).

The program copies the precomputed front page for Friday 4 December 2026,
entry.png beside this file, to /output/entry.png. Outside the grader's
container, MAKEFUN_OUTPUT_DIR stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels;
this program reports on stderr each limit entry.png is past, so a local run
shows it before submitting. Passing here is no promise: the gate checks the
whole file besides (every PNG chunk, the JPEG's segments).
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(head: bytes):
    """A PNG's or JPEG's width and height from its first bytes, or None."""
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return width, height
    if len(head) < 3 or head[0:2] != b"\xff\xd8":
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


def picture_refusals(path: str) -> list:
    """Each gate limit the picture at path is past, one line each."""
    name = os.path.basename(path)
    with open(path, "rb") as fh:
        head = fh.read(4 * 1024 * 1024)
    size = len(head)
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        total = fh.tell()
    dims = picture_size(head)
    found = []
    if total > MAX_BYTES:
        found.append(f"picture cap: {name} is {total:,} bytes (max {MAX_BYTES:,})")
    if dims is None:
        found.append(f"picture: {name} is neither a PNG nor a JPEG whose "
                     "size can be read (by its first bytes, whatever its name says)")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(f"picture cap: {name} is {dims[0]}x{dims[1]} pixels "
                     f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
    elif dims[0] < 1 or dims[1] < 1:
        found.append(f"picture cap: {name} is {dims[0]}x{dims[1]} pixels (min 1x1)")
    if not found:
        return []
    facts = f"{total:,} bytes" if dims is None else f"{total:,} bytes, {dims[0]}x{dims[1]} pixels"
    return [f"main.py: copied {name} ({facts}), but the gate refuses it "
            f"({len(found)} reason{'s' if len(found) != 1 else ''}):",
            *[f"  {line}" for line in found]]


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out_path)
    # The grader runs the program twice and both runs must write the same
    # bytes, so confirm the copy landed whole before reporting the gate.
    if os.path.getsize(out_path) != os.path.getsize(src):
        print("main.py: copy is incomplete", file=sys.stderr)
        raise SystemExit(1)
    for line in picture_refusals(src):
        print(line, file=sys.stderr)


if __name__ == "__main__":
    main()
