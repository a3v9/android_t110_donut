#!/usr/bin/env python3
"""Build a custom-recovery flashable zip from release/boot.img and release/system.img.

usage: mkflashzip.py <release_dir> <out.zip>
"""
import hashlib, os, sys, zipfile

rel, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))


def info(path):
    # streamed: system.img is a full 1.5 GB partition image
    h, n = hashlib.md5(), 0
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk); n += len(chunk)
    assert n % 1024 == 0, f"{path} size not a multiple of 1 KiB"
    return n, h.hexdigest()


bsize, bmd5 = info(os.path.join(rel, 'boot.img'))
ssize, smd5 = info(os.path.join(rel, 'system.img'))
script = open(os.path.join(here, 'update-binary.in')).read()
for k, v in {'@BOOT_SIZE@': bsize, '@BOOT_MD5@': bmd5,
             '@SYSTEM_SIZE@': ssize, '@SYSTEM_MD5@': smd5}.items():
    script = script.replace(k, str(v))
assert '@' not in script.replace('@ ', '')

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    zi = zipfile.ZipInfo('META-INF/com/google/android/update-binary')
    zi.external_attr = 0o100755 << 16
    zi.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(zi, script)
    # dummy updater-script: some recoveries refuse zips without one
    z.writestr('META-INF/com/google/android/updater-script', '# dummy - see update-binary\n')
    z.write(os.path.join(rel, 'boot.img'), 'boot.img')
    z.write(os.path.join(rel, 'system.img'), 'system.img')
print(f"{out}: {os.path.getsize(out)} bytes (boot {bsize} {bmd5}, system {ssize} {smd5})")
