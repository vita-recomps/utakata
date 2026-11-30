"""Prepare a PCSH00001 1.01 MaiDump ZIP for Utakata's normal importer.

    python -I tools/prepare-asia-dump.py <game.zip> <new-output-folder>

Use the full game ZIP. It already contains the 1.01 update and, if present,
the Mirror Spirit add-on. The source ZIP is opened read-only.
"""

import argparse
import hashlib
import shutil
import struct
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


TITLE_ID = 'PCSH00001'
EBOOT_SHA256 = '2eb579045c3bc1b374e20f3a351ff26df6ea8e8542f52f922cad6b2323cf2d2a'
ADDON_ID = 'DLC001X000000000'
MAI_MODULES = {'sce_module/libc_m.suprx', 'sce_module/libfios2_m.suprx',
               'sce_module/libfios2_mx.suprx'}


def app_sfo(data):
    """The merged dump has update metadata. Give the full game the app category."""
    if data[:4] != b'\0PSF':
        raise ValueError('invalid app param.sfo')
    keys, values, count = struct.unpack_from('<III', data, 8)
    offsets = {}
    for i in range(count):
        key, _, length, _, value = struct.unpack_from('<HHIII', data, 20 + 16 * i)
        name = data[keys + key:data.index(0, keys + key)]
        offsets[name] = (values + value, length)
    for name, expected in ((b'TITLE_ID', b'PCSH00001\0'), (b'APP_VER', b'01.01\0'),
                           (b'CATEGORY', b'gp\0')):
        start, length = offsets[name]
        if data[start:start + length] != expected:
            raise ValueError('expected PCSH00001 app data with update 1.01 already merged')
    start, _ = offsets[b'CATEGORY']
    return data[:start] + b'gd\0' + data[start + 3:]


def prepare(archive, output):
    if output.exists():
        raise ValueError(f'output already exists: {output}')
    with zipfile.ZipFile(archive) as source:
        members = {info.filename: info for info in source.infolist() if not info.is_dir()}
        suffix = 'mai_moe/eboot_origin.bin'
        roots = [name[:-len(suffix)] for name in members if name.endswith(suffix)
                 and name[:-len(suffix)] + 'volume.dat' in members]
        if len(roots) != 1:
            raise ValueError('expected a full game ZIP with volume.dat and mai_moe/eboot_origin.bin')
        prefix = roots[0]
        if members[prefix + suffix].file_size != 5_357_568:
            raise ValueError('the preserved executable does not match PCSH00001 1.01')
        eboot = source.read(prefix + suffix)
        if hashlib.sha256(eboot).hexdigest() != EBOOT_SHA256:
            raise ValueError('the preserved executable does not match PCSH00001 1.01')
        sfo = members[prefix + 'sce_sys/param.sfo']
        if sfo.file_size > 65536:
            raise ValueError('invalid app param.sfo')
        metadata = app_sfo(source.read(sfo))
        if prefix + 'patch.dat' not in members:
            raise ValueError('the full game must already contain the 1.01 patch data')

        with tempfile.TemporaryDirectory(dir=output.parent, prefix='.utakata-asia-') as work:
            staged = Path(work) / 'dump'
            app = staged / 'app' / TITLE_ID
            addon = staged / 'addcont' / TITLE_ID / ADDON_ID
            for name, member in members.items():
                if not name.startswith(prefix):
                    continue
                relative = name[len(prefix):]
                path = PurePosixPath(relative)
                if not path.parts or path.is_absolute() or '..' in path.parts or ':' in relative or '\\' in relative:
                    raise ValueError(f'unsafe path in game ZIP: {relative}')
                if relative.startswith(('mai_moe/', 'sce_sys/package/')) or relative in MAI_MODULES:
                    continue
                if relative in ('eboot.bin', 'sce_sys/param.sfo'):
                    continue
                if path.parts[0] == 'dlc':
                    if path.parts[1:2] != (ADDON_ID,):
                        continue
                    dest = addon.joinpath(*path.parts[2:])
                else:
                    dest = app.joinpath(*path.parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with source.open(member) as infile, dest.open('xb') as outfile:
                    shutil.copyfileobj(infile, outfile)
            (app / 'eboot.bin').write_bytes(eboot)
            (app / 'sce_sys').mkdir(exist_ok=True)
            (app / 'sce_sys/param.sfo').write_bytes(metadata)
            staged.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('game_zip', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        prepare(args.game_zip, args.output)
    except (OSError, ValueError, KeyError, struct.error, zipfile.BadZipFile) as error:
        parser.exit(1, f'Could not prepare the Asia dump: {error}\n')
    print(f'Give {args.output} to Utakata as the Game folder.')


if __name__ == '__main__':
    main()
