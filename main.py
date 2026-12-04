#!/usr/bin/env python3
"""News-image entry (Python 3.13, standard library only).

The image is entry.png beside this file; the program copies it to
/output/entry.png. The image itself was drawn by generate.py
(Python + PIL) from four real stories of Friday 4 December 2026:
the strongest El Nino on record (WMO), Russia warning the U.S.
over a detained Channel One reporter, Nvidia's chief grilled by
the Senate, and gold hitting a record $3,756/oz.

Deterministic: copying a fixed file writes identical bytes.
No network, no third-party packages.
"""
import os
import shutil
import struct
import sys


def png_size(path):
    """Width/height from a PNG IHDR, or None if not a PNG."""
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 29 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    dims = png_size(dst)
    print("copied entry.png (%d bytes, %dx%d px) -> %s"
          % (size, dims[0], dims[1], dst))
    # Gate-limit self-check (warnings only, mirroring the kit starter).
    if size > 1048576:
        print("WARNING: picture cap: entry.png is %d bytes (max 1048576)"
              % size, file=sys.stderr)
    if dims is None:
        print("WARNING: picture: entry.png is not a PNG", file=sys.stderr)
    elif dims[0] > 1024 or dims[1] > 1024:
        print("WARNING: picture cap: entry.png is %dx%d px (max 1024x1024)"
              % dims, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
