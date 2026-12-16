#!/usr/bin/env python3
"""Check the built vendor_boot against stock geometry and required payloads."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def require(condition, message):
    if not condition:
        raise ValueError(message)


def align(value, page):
    return (value + page - 1) // page * page


def cpio_files(data):
    files = {}
    offset = 0
    while offset + 110 <= len(data):
        if not data[offset:].strip(b'\0'):
            break
        require(data[offset:offset + 6] in (b'070701', b'070702'),
                f'Invalid CPIO entry at {offset}')
        fields = [int(data[offset + 6 + i * 8:offset + 14 + i * 8], 16)
                  for i in range(13)]
        size, name_size = fields[6], fields[11]
        name = data[offset + 110:offset + 110 + name_size - 1].decode()
        offset = align(offset + 110 + name_size, 4)
        require(offset + size <= len(data), f'Truncated CPIO entry: {name}')
        if name == 'TRAILER!!!':
            offset = align(offset, 512)
            continue
        files[name.removeprefix('./')] = data[offset:offset + size]
        offset = align(offset + size, 4)
    return files


def validate(image, tree):
    stock = json.loads((tree / 'prebuilt/stock-info.json').read_text())
    data = image.read_bytes()
    require(data[:8] == b'VNDRBOOT', 'Image is not vendor_boot')
    version, page, kernel_addr, ramdisk_addr, size = struct.unpack_from('<5I', data, 8)
    require(version == 4 and page == 4096, 'Expected vendor_boot v4, 4096-byte pages')
    require(kernel_addr == 0x8000 and ramdisk_addr == 0x05400000,
            'Stock kernel/ramdisk addresses changed')
    require(len(data) == stock['vendor_boot_partition_size'], 'Wrong partition size')
    require(data[-64:-60] == b'AVBf', 'Missing AVB footer')
    header_size, dtb_size, dtb_addr = struct.unpack_from('<IIQ', data, 2096)
    require(header_size == 2128 and dtb_addr == 0x01f00000, 'Wrong DTB address/header size')
    dtb_offset = page + align(size, page)
    require(data[dtb_offset:dtb_offset + dtb_size] ==
            (tree / 'prebuilt/dtb/ums9230_S685LNV.dtb').read_bytes(), 'DTB differs from stock')
    table_size, entries, entry_size, config_size = struct.unpack_from('<4I', data, 2112)
    require(entries == 1 and entry_size == 108 and table_size == 108,
            'Expected one PLATFORM vendor ramdisk fragment, matching stock')
    table_offset = dtb_offset + align(dtb_size, page)
    fragment_size, fragment_offset, fragment_type = struct.unpack_from('<3I', data, table_offset)
    require((fragment_size, fragment_offset, fragment_type) == (size, 0, 1),
            'Vendor ramdisk fragment differs from stock layout')
    config_offset = table_offset + align(table_size, page)
    config = data[config_offset:config_offset + config_size]
    require(b'androidboot.hardware=ums9230_S685LNV' in config, 'Missing stock hardware bootconfig')
    ramdisk = data[page:page + size]
    require(ramdisk[:4] == b'\x02\x21\x4c\x18', 'Expected legacy LZ4 ramdisk')
    unpacked = subprocess.run(['lz4', '-d', '-c'], input=ramdisk, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout
    files = cpio_files(unpacked)
    require(files.get('system/bin/recovery', b'')[:4] == b'\x7fELF', 'Missing compiled recovery')
    require(files.get('system/etc/recovery.fstab') == (tree / 'recovery.fstab').read_bytes(),
            'TWRP fstab missing or altered')
    for name in ['init.recovery.ums9230_S685LNV.rc', 'system/bin/load_s685ln_modules.sh']:
        require(name in files, f'Missing recovery file: {name}')
    for relative, expected in stock['components'].items():
        path = Path(relative)
        if path.parts[:2] != ('prebuilt', 'vendor_ramdisk'):
            continue
        name = path.relative_to('prebuilt/vendor_ramdisk').as_posix()
        require(name in files, f'Missing stock ramdisk file: {name}')
        require(hashlib.sha256(files[name]).hexdigest() == expected['sha256'],
                f'Stock ramdisk file changed: {name}')
    print(f'PASS: vendor_boot v4, {len(data)} bytes, stock DTB, PLATFORM ramdisk, '
          f'{sum(name.endswith(".ko") for name in files)} modules, TWRP executable and fstab')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--tree', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    validate(args.image, args.tree)
