#!/usr/bin/env python3
"""Minimal Android sparse image -> raw image converter (streams input).

usage: simg2img.py <sparse in | -> <raw out>
"""
import struct, sys

f = sys.stdin.buffer if sys.argv[1] == '-' else open(sys.argv[1], 'rb')
out = open(sys.argv[2], 'wb')
hdr = f.read(28)
magic, major, minor, fhs, chs, blksz, nblk, nchunk, _ = struct.unpack('<IHHHHIIII', hdr)
assert magic == 0xed26ff3a, hex(magic)
f.read(fhs - 28)
for _ in range(nchunk):
    ctype, _, csz, total = struct.unpack('<HHII', f.read(12))
    f.read(chs - 12)
    data_len = total - chs
    if ctype == 0xCAC1:            # raw
        left = data_len
        while left:
            buf = f.read(min(left, 1 << 20)); out.write(buf); left -= len(buf)
    elif ctype == 0xCAC2:          # fill
        fill = f.read(4) * (blksz // 4)
        for _ in range(csz):
            out.write(fill)
    elif ctype == 0xCAC3:          # don't care
        out.seek(csz * blksz, 1)
    elif ctype == 0xCAC4:          # crc32
        f.read(data_len)
    else:
        raise SystemExit(f"unknown chunk {ctype:#x}")
out.truncate(nblk * blksz)
print(f"{sys.argv[2]}: {nblk * blksz} bytes, {nchunk} chunks")
