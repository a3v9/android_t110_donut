#!/bin/sh
# Convert Donut's genext2fs system.img into a full-partition ext4 image that
# kernel 3.4 (Android and TWRP) can mount, keeping owners, modes and setuid bits.
#
# usage: tools/ext2_to_ext4.sh <in ext2 img> <out ext4 img> <size in KiB> [label]
# Runs the unpack/repack inside `podman unshare` so file owners (0, 1000, 2000...)
# can be preserved without real root.
set -e
IN=$(readlink -f "$1"); OUT=$(readlink -f "$2"); KIB=$3; LABEL=${4:-system}
WORK=$(mktemp -d "$(dirname "$OUT")/.ext4conv.XXXXXX")
trap 'podman unshare rm -rf "$WORK"' EXIT

podman unshare sh -e -c '
  IN=$1; OUT=$2; KIB=$3; LABEL=$4; WORK=$5
  mkdir "$WORK/root"
  /sbin/debugfs -R "rdump / $WORK/root" "$IN" >/dev/null 2>&1
  rm -rf "$WORK/root/lost+found"
  rm -f "$OUT"
  # ext4 features limited to what kernel 3.4 supports
  /sbin/mke2fs -q -F -t ext4 -b 4096 -m 0 -L "$LABEL" \
      -O ^metadata_csum,^metadata_csum_seed,^64bit,^orphan_file,^inline_data,uninit_bg \
      -E lazy_itable_init=0,lazy_journal_init=0 \
      -d "$WORK/root" "$OUT" "$((KIB / 4))"
  /sbin/e2fsck -fn "$OUT" >/dev/null
  # compare owner/group/mode/size of every entry between the two images
  mkdir "$WORK/check"
  /sbin/debugfs -R "rdump / $WORK/check" "$OUT" >/dev/null 2>&1
  rm -rf "$WORK/check/lost+found"
  (cd "$WORK/root"  && find . -printf "%p %U %G %m %s %y\n" | sort) > "$WORK/a"
  (cd "$WORK/check" && find . -printf "%p %U %G %m %s %y\n" | sort) > "$WORK/b"
  cmp -s "$WORK/a" "$WORK/b" || { echo "ext4 contents differ from ext2!"; diff "$WORK/a" "$WORK/b" | head; exit 1; }
  echo "ext4 OK: $(wc -l < "$WORK/a") entries match (owner/group/mode/size)"
' sh "$IN" "$OUT" "$KIB" "$LABEL" "$WORK"
