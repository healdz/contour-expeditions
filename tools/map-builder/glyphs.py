"""Make MapLibre glyph files (signed-distance-field PBFs) from our own fonts, so map labels use Oswald and Inter.

Same format as mapbox/node-fontnik: 24 px glyphs, 3 px buffer, radius 8, cutoff 0.25.
"""
import math
import os

import freetype
import numpy as np
from scipy.ndimage import distance_transform_edt

SIZE, BUFFER, RADIUS, CUTOFF, SS = 24, 3, 8, 0.25, 4  # SS: supersampling for smoother edges


def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def key(field, wire):
    return varint((field << 3) | wire)


def uint(field, n):
    return key(field, 0) + varint(n)


def sint(field, n):
    return key(field, 0) + varint((n << 1) ^ (n >> 31))  # zigzag


def blob(field, data):
    return key(field, 2) + varint(len(data)) + data


def render(face, code, ascender):
    face.load_char(chr(code), freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    g = face.glyph
    advance = round(g.advance.x / 64 / SS)
    bm = g.bitmap
    if bm.width == 0 or bm.rows == 0:
        return uint(1, code) + uint(3, 0) + uint(4, 0) + sint(5, 0) + sint(6, -ascender) + uint(7, advance)
    left = math.floor(g.bitmap_left / SS)
    top = math.ceil(g.bitmap_top / SS)
    right = math.ceil((g.bitmap_left + bm.width) / SS)
    bottom = math.floor((g.bitmap_top - bm.rows) / SS)
    w, h = right - left, top - bottom
    W, H = w + 2 * BUFFER, h + 2 * BUFFER
    canvas = np.zeros((H * SS, W * SS), dtype=np.uint8)
    src = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, : bm.width]
    ox = g.bitmap_left - (left - BUFFER) * SS
    oy = (top + BUFFER) * SS - g.bitmap_top
    canvas[oy: oy + bm.rows, ox: ox + bm.width] = src
    inside = canvas > 127
    d = (distance_transform_edt(~inside) - distance_transform_edt(inside)) / SS  # + outside, - inside (24 px units)
    d = d[SS // 2:: SS, SS // 2:: SS][:H, :W]
    sdf = np.clip(255 - 255 * (d / RADIUS + CUTOFF), 0, 255).round().astype(np.uint8)
    return (uint(1, code) + blob(2, sdf.tobytes()) + uint(3, w) + uint(4, h) + sint(5, left)
            + sint(6, top - ascender) + uint(7, advance))


def build(font_path, stack_name, out_dir, ranges):
    face = freetype.Face(font_path)
    face.set_pixel_sizes(0, SIZE * SS)
    ascender = round(face.size.ascender / 64 / SS)
    folder = os.path.join(out_dir, stack_name)
    os.makedirs(folder, exist_ok=True)
    have = {c for c, _ in face.get_chars()}
    for start in ranges:
        end = start + 255
        glyphs = b"".join(blob(3, render(face, c, ascender)) for c in range(start, end + 1) if c in have)
        stack = blob(1, stack_name.encode()) + blob(2, f"{start}-{end}".encode()) + glyphs
        with open(os.path.join(folder, f"{start}-{end}.pbf"), "wb") as f:
            f.write(blob(1, stack))
