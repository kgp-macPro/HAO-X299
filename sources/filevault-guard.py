"""Add a FileVault-off policy patch bound to the verified X299 Darwin 27 BootKC."""
import json
from pathlib import Path
import runpy
import struct
import uuid

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / 'build/intel-x299-image-result'
BOOT_KC = RESULT / 'work/kc/BootKernelExtensions.kc'
BOOT_KC_SHA256 = 'cd16f7f9b706916fddcfa22e560b5c8c2e33bb5dd717872a84492defd9b28d5d'
APFS_UUID = 'e8d6aa53-01c2-3832-9e8c-6fd5966a0d45'
IDENTIFIER = 'com.apple.filesystems.apfs'
BASE = '_apfs_filevault_allowed'
DARWIN = '27.2.0'
PROLOGUE = bytes.fromhex('554889e54156')
RETURN_FALSE = bytes.fromhex('b800000000c3')
COMMENT = 'X299 Darwin 27.2.0 FileVault off (verified APFS)'


def bind_apfs():
    parser = runpy.run_path(str(ROOT / 'upstream/hao-patcher/tools/kc-binder/src/kcbind.py'))
    collection = parser['Collection'](BOOT_KC.read_bytes())
    if collection.sha256 != BOOT_KC_SHA256 or collection.darwin_version() != DARWIN:
        raise ValueError('The BootKC differs from the validated X299 collection')
    member = collection.member(IDENTIFIER)
    if str(uuid.UUID(bytes=member.uuid)) != APFS_UUID:
        raise ValueError('The APFS UUID differs from the validated X299 member')
    data = collection.data
    commands = parser['commands'](data, member.offset)
    (table,) = [entry for command, entry, _ in commands if command == 2]
    symoff, count, stroff, strsize = struct.unpack_from('<IIII', data, table + 8)
    symbols = []
    for index in range(count):
        strx, kind, section, _, address = struct.unpack_from('<IBBHQ', data, symoff + 16 * index)
        if strx >= strsize or kind & 0x0e != 0x0e or not section:
            continue
        start = stroff + strx
        end = data.index(0, start, stroff + strsize)
        if data[start:end] == BASE.encode():
            symbols.append(address)
    (address,) = symbols
    offset = member.fileoff(address, len(PROLOGUE))
    if data[offset:offset + len(PROLOGUE)] != PROLOGUE:
        raise ValueError('The APFS function prologue differs from the disassembled bytes')
    return dict(boot_kc_sha256=collection.sha256, apfs_uuid=APFS_UUID, darwin=DARWIN,
                identifier=IDENTIFIER, symbol=BASE, virtual_address=hex(address), file_offset=hex(offset),
                original=PROLOGUE.hex(), replacement=RETURN_FALSE.hex())


def apply(config, report):
    record = bind_apfs()
    patches = config['Kernel']['Patch']
    (original,) = [patch for patch in patches if patch['Identifier'] == IDENTIFIER and patch['Base'] == BASE]
    if not (original['Enabled'] and original['Arch'] == 'x86_64' and original['Find'] == b''
            and original['Replace'] == RETURN_FALSE
            and (original['MinKernel'], original['MaxKernel']) == ('21.0.0', '25.99.99')):
        raise ValueError('The inherited Tahoe FileVault patch differs from the reference')
    patch = dict(original, Comment=COMMENT, MinKernel=DARWIN, MaxKernel=DARWIN,
                 Find=PROLOGUE, Count=1, Limit=len(PROLOGUE))
    patches.insert(patches.index(original) + 1, patch)
    record.update(comment=COMMENT, min_kernel=DARWIN, max_kernel=DARWIN, count=1, limit=len(PROLOGUE),
                  inherited_range=[original['MinKernel'], original['MaxKernel']])
    report.write_text(json.dumps(record, indent=2) + '\n')
    return record
