#!/bin/sh
# Assemble flashable SM-T110 Android 1.6 images into release/
#   release/boot.img            -> PIT "KERNEL"  (heimdall --KERNEL)
#   release/system.img          -> PIT "SYSTEM"  (heimdall --SYSTEM)
#   release/T110-donut.tar.md5  -> same two images for Odin (AP slot)
set -e
cd "$(dirname "$0")/.."
OUT=donut/out/target/product/goyawifi
mkdir -p release
python3 -I tools/mkbootimg_t110.py "$OUT/kernel" "$OUT/ramdisk.img" release/boot.img
# SYSTEM (mmcblk0p15) is 1557504 KiB: ship a full-partition ext4 image
tools/ext2_to_ext4.sh "$OUT/system.img" release/system.img 1557504 system
( cd release && tar -H ustar -c boot.img system.img > T110-donut.tar \
  && md5sum -t T110-donut.tar >> T110-donut.tar && mv T110-donut.tar T110-donut.tar.md5 )
python3 -I tools/mkflashzip.py release release/T110-Donut-1.6-flashable.zip
( cd release && sha256sum boot.img system.img T110-Donut-1.6-flashable.zip > SHA256SUMS )
ls -la release
