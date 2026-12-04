#!/usr/bin/env python3
"""Build an SM-T110 boot.img with the same header layout as the stock T110XXUANI7 one.

usage: mkbootimg_t110.py <zImage> <ramdisk.img(gz cpio)> <out boot.img> [cmdline]
Stock layout: base 0x10000000, kernel +0x8000, ramdisk +0x1000000,
second +0xf00000, tags +0x100, pagesize 2048. (The 256-byte Samsung
signature on the stock image is not reproduced; the T110 bootloader
does not enforce it.)
"""
import hashlib, struct, sys

BASE, PAGE = 0x10000000, 2048
kernel = open(sys.argv[1], 'rb').read()
ramdisk = open(sys.argv[2], 'rb').read()
out = sys.argv[3]
cmdline = (sys.argv[4] if len(sys.argv) > 4 else '').encode()
assert len(cmdline) < 512

sha = hashlib.sha1()
for blob in (kernel, ramdisk, b''):
    sha.update(blob)
    sha.update(struct.pack('<I', len(blob)))
hdr = b'ANDROID!' + struct.pack('<8I', len(kernel), BASE + 0x8000,
                                len(ramdisk), BASE + 0x1000000,
                                0, BASE + 0xf00000,
                                BASE + 0x100, PAGE)
hdr += b'\0' * 8                       # unused[2]
hdr += b'\0' * 16                      # board name
hdr += cmdline.ljust(512, b'\0')
hdr += sha.digest().ljust(32, b'\0')   # id[8]
pad = lambda b: b + b'\0' * ((-len(b)) % PAGE)
img = pad(hdr) + pad(kernel) + pad(ramdisk)
open(out, 'wb').write(img)
print(f"{out}: {len(img)} bytes (kernel {len(kernel)}, ramdisk {len(ramdisk)})")
