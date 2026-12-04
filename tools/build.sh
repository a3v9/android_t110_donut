#!/bin/sh
# usage: tools/build.sh [make args...]   (run from anywhere)
# Capped so the build can't starve the desktop on this 4 GB machine:
# 1.5 GB RAM (+1.5 GB swap) hard limit, 2 CPUs, lowest CPU/IO priority, 2 jobs.
cd "$(dirname "$0")/.." || exit 1
rsync -a --delete port/vendor/samsung/ donut/vendor/samsung/ 2>/dev/null || { rm -rf donut/vendor/samsung && cp -r port/vendor/samsung donut/vendor/samsung; }
exec nice -n 19 ionice -c 3 podman run --rm \
    --memory 1500m --memory-swap 3000m --cpus 2 \
    -v "$PWD":/work -w /work/donut localhost/donut-build \
    sh -c "make ${*:--j2} 2>&1; echo BUILD_EXIT \$?"
