# SPDX-License-Identifier: Apache-2.0

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product, vendor/twrp/config/common.mk)
$(call inherit-product, device/itel/S685LN/device.mk)

PRODUCT_DEVICE := S685LN
PRODUCT_NAME := twrp_S685LN
PRODUCT_BRAND := Itel
PRODUCT_MODEL := itel S25
PRODUCT_MANUFACTURER := itel
