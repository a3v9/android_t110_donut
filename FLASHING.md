# Flashing Android 1.6 (Donut) on the SM-T110

Files are in `release/`:

| File | Goes to PIT partition | Block device |
|---|---|---|
| `boot.img` (stock 3.4.5 kernel + Android 1.6 ramdisk) | `KERNEL` | mmcblk0p10 |
| `system.img` (ext4, full 1.5 GB partition; TWRP can mount it) | `SYSTEM` | mmcblk0p15 |
| `T110-donut.tar.md5` | both of the above, for Odin's **AP** slot (Windows alternative) | |
| `T110-Donut-1.6-flashable.zip` | both, from a custom recovery (TWRP/CWM) | |

Nothing else is written. RECOVERY, EFS, MODEM, PARAM and the bootloaders stay as they are.

## 0. Before you start

- **Your 4.4.4 port gets replaced.** Make sure you still have its boot and system images.
- **`/data` must be wiped.** Android 1.6 can't use Android 4.4's `/data`. Copy off anything you want from internal storage first.
- The stock firmware zip (`SAMFW.COM_SM-T110_..._fac.zip`) can bring the tablet back with Odin at any time.

## 1. Wipe data (from your current recovery)

Boot into recovery: power off, then hold **Volume Up + Home + Power**. Run **wipe data / factory reset**, which also wipes cache. Then power off.

## 2a. Easiest: flash the zip from recovery (TWRP / CWM)

Still in your custom recovery after the wipe:

1. Copy `release/T110-Donut-1.6-flashable.zip` to the tablet: use the external SD card, or run `adb push release/T110-Donut-1.6-flashable.zip /sdcard/` while in recovery.
2. Choose **Install** and pick the zip.
3. Reboot to system, then go to step 4.

The zip writes only `KERNEL` and `SYSTEM`, then reads both back and checks their MD5s. If `/data` still holds Android 4.4, it stops before writing anything and asks you to factory reset. It does **not** work from stock Samsung recovery, which only accepts Samsung-signed zips.

## 2b. Alternative: Heimdall from download mode

Hold **Volume Down + Home + Power** until the warning screen appears, then press **Volume Up**. Plug in USB.

### Flash with Heimdall

```bash
cd ~/Downloads/sm-t110-android-1.6-port
heimdall detect
heimdall flash --KERNEL release/boot.img --SYSTEM release/system.img
```

If Heimdall says it can't claim the USB interface, run the flash command with `sudo` in front. The tablet reboots on its own when the flash finishes.

## 4. First boot

The first boot is slow: Dalvik optimises every app, which can take 3 to 5 minutes. A Samsung "not enforcing" warning at the top of the boot logo is harmless. ADB comes up early, even if the screen stays black:

```bash
adb devices
adb logcat -d > logcat.txt
adb shell dmesg > dmesg.txt
adb shell cat /tmp/vtouch.log > vtouch.log
```

Send me those three files whatever happens: they're how we debug display, touch and anything else that breaks.

If the tablet reboots in a loop instead, boot into recovery (step 1's key combo). If your recovery has ADB, run:

```bash
adb shell cat /proc/last_kmsg > last_kmsg.txt
```

## Touchscreen mapping

The Zinitix panel reports portrait coordinates (0–598 × 0–1022), but the framebuffer is 1024×600 landscape. `vtouch` therefore swaps X/Y and mirrors the new Y axis by default. If touches still land in the wrong place, try another mapping without rebuilding: create `/data/local/vtouch.conf`, then reboot.

```bash
adb shell
echo "swap_xy=1 invert_x=1 invert_y=0" > /data/local/vtouch.conf
exit
adb reboot
```

Each of the three keys is `0` or `1`. To go back to the built-in default, delete the file (`rm /data/local/vtouch.conf`). The mapping in use is logged at the top of `/tmp/vtouch.log`.

Note: Android 1.6's adbd doesn't run commands passed as arguments (`adb shell <cmd>` hangs). Open an interactive `adb shell`, or pipe commands in: `echo 'cat /tmp/vtouch.log; exit' | adb shell`.

## 5. Going back

- Your 4.4.4 port: flash its images back the same way.
- Stock: flash the SAMFW firmware with Odin (BL / AP / CP / CSC).
