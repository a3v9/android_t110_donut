$(call inherit-product, build/target/product/generic.mk)

PRODUCT_NAME := goyawifi
PRODUCT_DEVICE := goyawifi
PRODUCT_MODEL := SM-T110
PRODUCT_MANUFACTURER := samsung
PRODUCT_BRAND := samsung

PRODUCT_PACKAGES += \
    vtouch \
    lights.goyawifi

# 7" 1024x600 is ~170 dpi
ADDITIONAL_BUILD_PROPERTIES += ro.sf.lcd_density=160

# kernel 3.4 has no usable /dev/pmem for surfaceflinger
ADDITIONAL_BUILD_PROPERTIES += debug.sf.use_pmem=0

# old adbd, no auth; keep it running for bring-up logs
ADDITIONAL_BUILD_PROPERTIES += persist.service.adb.enable=1 ro.secure=0 ro.debuggable=1

PRODUCT_LOCALES := en_US pt_BR
