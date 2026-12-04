# Android 1.6 (Donut) for the Samsung Galaxy Tab 3 Lite SM-T110 — source

This package holds everything needed to rebuild the ROM on top of AOSP `android-1.6_r2`.
It doesn't include the AOSP tree or any Samsung binaries.

## Contents

- `port/vendor/samsung/goyawifi/`: the device tree. It goes to `vendor/samsung/goyawifi` in the AOSP tree.
  - `BoardConfig.mk`, `goyawifi.mk`, `AndroidProducts.mk`, `AndroidBoard.mk`, `Android.mk`
  - `init.rc`: eMMC ext4 mounts, the USB ADB gadget, `vtouch`, and backlight permissions
  - `vtouch/`: a multi-touch to single-touch uinput proxy. It's based on MLX's `vtouch` and adds an axis swap/mirror for the SM-T110's portrait touch panel.
  - `liblights/`: a lights HAL for `/sys/class/backlight/panel` and the touch-key LEDs
  - `kernel`: **not included**. Extract it from the stock T110XXUANI7 `boot.img` with `tools/unpackboot.py`.
- `port/patches/`: changes to the AOSP projects (`git diff` per project):
  - **bionic:** TLS through the kernel's `__kuser_get_tls` helper (needed on ARMv7 kernels)
  - **frameworks/base:** framebuffer format detection, SurfaceFlinger with pmem disabled, touchscreen wake handling, and the GLES TLS fast path
  - **hardware/libhardware_legacy:** screen on/off through the backlight's `bl_power`, since the kernel uses autosleep instead of earlysuspend
  - **build, dalvik, development:** fixes so it builds on a 32-bit Ubuntu 14.04 host with JDK 6, plus `KEY_HOMEPAGE` added to `qwerty.kl`
- `tools/`:
  - `Containerfile`: the build host (i386 Ubuntu 14.04, gcc 4.4, OpenJDK 6, make 3.81)
  - `fetch_donut.py`: downloads `android-1.6_r2` without the `repo` tool
  - `build.sh`: a memory-capped podman build (`tools/build.sh -j2`)
  - `mkbootimg_t110.py`: builds a boot image with the stock T110 header layout
  - `ext2_to_ext4.sh`: converts genext2fs output into a full-partition ext4 that kernel 3.4 can mount
  - `package.sh`, `mkflashzip.py`, `update-binary.in`: build the release images and the TWRP zip
  - `unpackboot.py`, `simg2img.py`: helpers for the stock firmware

## Building

```bash
podman build -t donut-build -f tools/Containerfile tools
python3 tools/fetch_donut.py default.xml donut        # android-1.6_r2 manifest
# apply port/patches/*.patch to their projects (git -C donut/<project> apply ...)
# place the stock T110 zImage at port/vendor/samsung/goyawifi/kernel
cp buildspec.mk donut/                                 # TARGET_PRODUCT := goyawifi
tools/build.sh -j2
tools/package.sh
```

## Credits

- The Android Open Source Project (Android 1.6, Apache 2.0)
- MLXProjects, android_vendor_mlx (Apache 2.0): the original patch set and `vtouch`
- FroyoComb project, for making old AOSP releases buildable again
- Samsung: the stock SM-T110 kernel (GPLv2). Its source is published on opensource.samsung.com.
