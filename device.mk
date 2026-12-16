# SPDX-License-Identifier: Apache-2.0

LOCAL_PATH := device/itel/S685LN

PRODUCT_USE_DYNAMIC_PARTITIONS := true
PRODUCT_VIRTUAL_AB_OTA := true
# Recovery uses the Android 12.1 system SDK (32); stock vendor stays installed.
PRODUCT_SHIPPING_API_LEVEL := 32
PRODUCT_BUILD_BOOT_IMAGE := false
PRODUCT_BUILD_INIT_BOOT_IMAGE := false
PRODUCT_BUILD_VENDOR_BOOT_IMAGE := true

AB_OTA_UPDATER := true
AB_OTA_PARTITIONS += \
    boot \
    init_boot \
    vendor_boot \
    dtbo \
    vbmeta \
    vbmeta_system \
    vbmeta_vendor \
    system \
    system_ext \
    vendor \
    odm \
    product \
    vendor_dlkm \
    system_dlkm

PRODUCT_PACKAGES += \
    android.hardware.boot@1.2-impl.recovery \
    android.hardware.boot@1.2-service \
    bootctrl.default.recovery \
    fastbootd \
    update_engine_sideload

# Copy stock modules without stripping or regenerating their dependency order.
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(LOCAL_PATH)/prebuilt/vendor_ramdisk,$(TARGET_COPY_OUT_VENDOR_RAMDISK))

PRODUCT_PROPERTY_OVERRIDES += \
    ro.hardware=ums9230_S685LNV \
    ro.boot.dynamic_partitions=true \
    ro.virtual_ab.enabled=true \
    ro.debuggable=1 \
    ro.adb.secure=0 \
    persist.sys.usb.config=adb \
    sys.usb.controller=musb-hdrc.0.auto
