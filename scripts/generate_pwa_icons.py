#!/usr/bin/env python3
"""Generate the RESSAI PWA PNG icons using only the Python standard library."""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "app" / "web" / "icons"
GLYPH = (
    "11110",
    "10001",
    "10001",
    "11110",
    "10100",
    "10010",
    "10001",
)


def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def render(size: int) -> bytes:
    pixels = bytearray()
    scale = size / 192
    cx = cy = (size - 1) / 2
    radius = size * 0.39
    glyph_scale = max(1, int(size * 0.055))
    glyph_w = 5 * glyph_scale
    glyph_h = 7 * glyph_scale
    gx = (size - glyph_w) // 2
    gy = (size - glyph_h) // 2
    for y in range(size):
        pixels.append(0)
        for x in range(size):
            t = (x + y) / (2 * max(1, size - 1))
            r = int(224 + (202 - 224) * t)
            g = int(234 + (216 - 234) * t)
            b = int(248 + (232 - 248) * t)
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy <= radius * radius:
                r, g, b = 255, 255, 255
            col = (x - gx) // glyph_scale
            row = (y - gy) // glyph_scale
            if 0 <= row < 7 and 0 <= col < 5 and GLYPH[row][col] == "1":
                r, g, b = 65, 87, 119
            pixels.extend((r, g, b))
    raw = bytes(pixels)
    header = struct.pack(">2I5B", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    for size, name in ((192, "icon-192.png"), (512, "icon-512.png"), (180, "apple-touch-icon.png")):
        (ROOT / name).write_bytes(render(size))
        print(f"Generated {ROOT / name}")


if __name__ == "__main__":
    main()
