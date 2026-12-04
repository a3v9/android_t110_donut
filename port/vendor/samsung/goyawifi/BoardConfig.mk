#
# Samsung Galaxy Tab 3 Lite Wi-Fi (SM-T110, "goyawifi")
# Marvell PXA986 (Cortex-A9 x2), 1024x600 LCD on pxa168fb, eMMC, stock 3.4.5 kernel.
#

TARGET_BOARD_PLATFORM := pxa988
TARGET_BOOTLOADER_BOARD_NAME := goyawifi
TARGET_CPU_ABI := armeabi

TARGET_NO_BOOTLOADER := true
TARGET_NO_RADIOIMAGE := true
TARGET_PROVIDES_INIT_RC := true

# eMMC: build ext2 images (mounted by the ext4 driver)
TARGET_USERIMAGES_USE_EXT2 := true

BOARD_USES_GENERIC_AUDIO := true
BOARD_HAVE_BLUETOOTH := false
USE_CAMERA_STUB := true

# Stock boot.img: base 0x10000000, pagesize 2048, empty cmdline (bootloader supplies it)
BOARD_KERNEL_CMDLINE :=

# Real partition sizes are larger; these only bound the images we build.
BOARD_BOOTIMAGE_MAX_SIZE := 10485760
BOARD_RECOVERYIMAGE_MAX_SIZE := 10485760
BOARD_SYSTEMIMAGE_MAX_SIZE := 536870912
BOARD_USERDATAIMAGE_MAX_SIZE := 536870912
BOARD_FLASH_BLOCK_SIZE := 4096
BOARD_POWER_PANEL_BL_POWER := /sys/class/backlight/panel/bl_power
