#!/usr/bin/env python3
"""Entry point for the news-image-20261127 entry.

Validates the bundled entry.png (PNG magic, IHDR dimensions, chunk CRCs,
size limit) and copies its bytes unchanged to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure Python 3.13, standard library only. No network. The output is a byte
copy of the shipped image, so two runs always produce identical bytes.
Exits non-zero if the image fails validation.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def validate_png(data):
    """Validate a whole PNG: magic, IHDR size, every chunk CRC."""
    if len(data) < 8 or data[:8] != PNG_MAGIC:
        return "not a PNG (bad magic)"
    if len(data) > MAX_BYTES:
        return f"file is {len(data)} bytes, over the 1 MiB limit"
    pos = 8
    saw_ihdr = False
    saw_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            return "truncated chunk header"
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        if pos + 12 + length > len(data):
            return f"truncated chunk {tag!r}"
        chunk_data = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        actual_crc = zlib.crc32(tag + chunk_data) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            return f"bad CRC in chunk {tag!r}"
        if tag == b"IHDR":
            if length != 13:
                return "bad IHDR length"
            width, height = struct.unpack(">II", chunk_data[:8])
            bit_depth, color_type = chunk_data[8], chunk_data[9]
            if width > MAX_DIM or height > MAX_DIM:
                return f"image is {width}x{height}, over the 1024x1024 limit"
            if bit_depth != 8 or color_type != 2:
                return f"unsupported PNG format (bit depth {bit_depth}, "
                f"color type {color_type}); expected 8-bit RGB"
            saw_ihdr = True
        if tag == b"IEND":
            saw_iend = True
            pos += 12 + length
            break
        pos += 12 + length
    if not saw_ihdr:
        return "missing IHDR chunk"
    if not saw_iend:
        return "missing IEND chunk"
    if pos != len(data):
        return "trailing bytes after IEND"
    return None


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        return fail("entry.png not found next to main.py")
    data = source.read_bytes()
    problem = validate_png(data)
    if problem is not None:
        return fail(f"entry.png failed validation: {problem}")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
