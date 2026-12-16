# TWRP for itel S25 (S685LN)

Recovery device tree for the Unisoc UMS9230/T620 itel S25. The build target is
**vendor_boot.img**, using boot header v4 and the stock 100 MiB partition size.
The stock `boot` kernel and `init_boot` ramdisk are required and stay installed.
There is no separate recovery partition.

## Build

```sh
repo init --depth=1 -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-12.1
repo sync -c -j4 --no-clone-bundle --no-tags
git clone -b recovery https://github.com/ganendra4u/android_device_itel_S685LN.git device/itel/S685LN
source build/envsetup.sh
lunch twrp_S685LN-eng
m vendorbootimage -j4
```

Output: `out/target/product/S685LN/vendor_boot.img`.
CI: [ganendra4u/mbgku](https://github.com/ganendra4u/mbgku/actions/workflows/build-twrp.yml).

## Stock layout

| Item | Value |
| --- | --- |
| Boot hardware | `ums9230_S685LNV` |
| Kernel | `5.15.178-android13-8-00009-g18a89f1307e2-ab13471816` |
| Boot / init_boot / vendor_boot | 64 MiB / 8 MiB / 100 MiB |
| Vendor boot header / page size | v4 / 4096 bytes |
| Ramdisk compression | legacy LZ4 |
| Ramdisk address / DTB address | `0x05400000` / `0x01f00000` |
| Vendor ramdisk table | one `PLATFORM` fragment |
| USB controller | `musb-hdrc.0.auto` |
| Data filesystem | F2FS, FBE v2 + metadata encryption |
| Logical partitions | system, system_ext, vendor, odm, product, vendor_dlkm, system_dlkm |

The DTB, first-stage fstab files, kernel modules and their load/dependency lists
come from the supplied `vendor_boot_a.bin`. Stock input hashes and component
hashes are recorded in `prebuilt/stock-info.json`. No persist, calibration,
modem NV, bootloader, or userdata dump is included.

Recovery resources are merged into the default PLATFORM ramdisk, matching
stock rather than introducing a bootloader-dependent RECOVERY fragment.

## Test installation

An unlocked bootloader and a backup of the original vendor_boot are required.
AVB verification must already permit modified images; the build's unsigned hash
footer is not an OEM signature. This tree does not generate a replacement vbmeta.

Check the active slot, then flash **only that slot's vendor_boot**:

```sh
fastboot getvar current-slot
# For current-slot: a (use vendor_boot_b instead if the active slot is b):
fastboot flash vendor_boot_a vendor_boot.img
fastboot reboot recovery
```

Do not use `fastboot boot vendor_boot.img`: vendor_boot does not contain a kernel.
Restore the matching stock `vendor_boot_a.bin` to the same partition if needed.

## Validation status

The [CI build and image validation passed](https://github.com/ganendra4u/mbgku/actions/runs/49802420275).
The image is available as artifact `TWRP-S685LN-vendor_boot-6` in that run.

Build validation and boot validation are separate. A successful CI build does
not confirm that the UI, touch, ADB/MTP, fastbootd, slot switching, or backups
work on hardware. These require an actual device test.

Android 15 `/data` decryption is **not implemented** in this initial tree.
The stock encryption flags are retained in fstab; an encrypted data partition
may remain inaccessible. Use a microSD card or ADB sideload for initial tests.
Do not format data to work around this limitation unless erasing it is intended.
