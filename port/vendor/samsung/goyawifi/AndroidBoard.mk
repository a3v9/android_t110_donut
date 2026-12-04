LOCAL_PATH := $(call my-dir)

# Stock SM-T110 3.4.5 kernel (from T110XXUANI7 boot.img)
ifeq ($(TARGET_PREBUILT_KERNEL),)
TARGET_PREBUILT_KERNEL := $(LOCAL_PATH)/kernel
endif

file := $(INSTALLED_KERNEL_TARGET)
ALL_PREBUILT += $(file)
$(file): $(TARGET_PREBUILT_KERNEL) | $(ACP)
	$(transform-prebuilt-to-target)

# Board init.rc (TARGET_PROVIDES_INIT_RC := true)
file := $(TARGET_ROOT_OUT)/init.rc
ALL_PREBUILT += $(file)
$(file): $(LOCAL_PATH)/init.rc | $(ACP)
	$(transform-prebuilt-to-target)

# Samsung's CONFIG_SEC_RESTRICT_FORK forces every child of "/sbin/adbd" to
# uid 2000 (shell), which blocks logcat/dmesg/getevent. Run the same adbd
# binary from another path so `adb shell` stays root on this eng build.
file := $(TARGET_ROOT_OUT_SBIN)/donut_adbd
ALL_PREBUILT += $(file)
$(file): $(TARGET_ROOT_OUT_SBIN)/adbd | $(ACP)
	$(transform-prebuilt-to-target)
