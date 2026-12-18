"""Arcanum .art pictures, enough to read a font: frames(data) -> palette, [(width, height, pixels)].

Header 132 bytes: flags, rate, bits, four palette marks, key frame, frame count, then 96 bytes of tables.
A static picture (flags bit 0) has one rotation, otherwise eight. Each palette present is 256 BGRA.
Then a 28-byte header a frame (width, height, size, four offsets), then the frames' pixels: raw where
size == width * height, else runs (a byte with its top bit set: that many literal bytes follow; without:
the next byte that many times).
"""
import struct


def frames(data):
    flags, rate, bits, p0, p1, p2, p3, key, count = struct.unpack_from('<9I', data, 0)
    rot = 1 if flags & 1 else 8
    at = 132
    pals = []
    for p in (p0, p1, p2, p3):
        if p:
            pals.append([tuple(data[at + i * 4:at + i * 4 + 4]) for i in range(256)])
            at += 1024
    heads = []
    for _ in range(count * rot):
        heads.append(struct.unpack_from('<7i', data, at)); at += 28
    out = []
    for w, h, size, cx, cy, dx, dy in heads:
        raw = data[at:at + size]; at += size
        if size != w * h:
            px = bytearray(); i = 0
            while i < len(raw):
                b = raw[i]; i += 1
                if b & 0x80:
                    n = b & 0x7f; px += raw[i:i + n]; i += n
                else:
                    px += bytes([raw[i]]) * b; i += 1
            raw = bytes(px)
        out.append((w, h, raw, (cx, cy, dx, dy)))
    return pals, out
