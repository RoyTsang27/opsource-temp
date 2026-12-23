#!/usr/bin/env python3
"""Check all Device Build presets, patch stacks and device trees without modifying .config."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUILD = runpy.run_path(str(ROOT / 'scripts/device-build.py'))
DEFAULTS = runpy.run_path(str(ROOT / 'scripts/check-device-defaults.py'))


def run(cmd, **kwargs):
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kwargs)
    if result.returncode:
        raise SystemExit(f'{cmd[0]} failed in {kwargs.get("cwd", ROOT)}\n{result.stdout[-3000:]}')
    return result.stdout


def configs(build, work, devices):
    providers = DEFAULTS['read_providers'](build / 'tmp/.packageinfo')
    presets = ROOT / 'configs/devices'
    common = (presets / 'common.config').read_text()
    seen = set()
    for name in devices:
        out = work / (name + '.config')
        out.write_text(common + '\n' + (presets / (name + '.config')).read_text())
        log = run(['scripts/config/conf', '--defconfig=' + str(out), 'Config.in'],
                  cwd=build, env=dict(os.environ, KCONFIG_CONFIG=str(out)))
        # conf can report dependency cycles in the feed catalog even when
        # it writes the requested profile. Report each diagnostic once.
        for block in log.split('\n\n'):
            if ('error:' in block or 'warning:' in block) and block not in seen:
                print(block, file=sys.stderr)
                seen.add(block)
        try:
            BUILD['check_config'](name, out)
            DEFAULTS['check_defaults'](DEFAULTS['read_config'](out), providers)
        except ValueError as exc:
            raise ValueError(f'{name}: {exc}') from exc
    print(f'Checked resolved package defaults for {len(devices)} profiles', flush=True)


def unpack(archive, checksum, directory):
    with archive.open('rb') as src:
        if hashlib.file_digest(src, 'sha256').hexdigest() != checksum:
            raise ValueError(f'Checksum mismatch for {archive.name}')
    directory.mkdir()
    run(['tar', '-xf', archive, '--strip-components=1', '-C', directory])


def apply(tree, series):
    count = 0
    for directory in series:
        for patch in sorted(directory.glob('*.patch')):
            run(['patch', '--batch', '--forward', '--fuzz=0', '--no-backup-if-mismatch',
                 '-p1', '-i', patch], cwd=tree)
            count += 1
    print(f'{tree.name} applied {count} patches without fuzz', flush=True)


def wireless(dl, work):
    packages = ROOT / 'package/kernel'
    bp, mt = work / 'backports', work / 'mt76'

    def recipe(package):
        return dict(re.findall(r'^(PKG_\w+):=(\S+)$', (packages / package / 'Makefile').read_text(), re.M))

    mac, driver = recipe('mac80211'), recipe('mt76')
    unpack(dl / ('backports-' + mac['PKG_SOURCE_VERSION'] + '.tar.zst'), mac['PKG_HASH'], bp)
    version = driver['PKG_SOURCE_DATE'].replace('-', '.') + '~' + driver['PKG_SOURCE_VERSION'][:8]
    unpack(dl / ('mt76-' + version + '.tar.zst'), driver['PKG_MIRROR_HASH'], mt)
    groups = re.findall(r'call PatchDir,.*?\$\(PATCH_DIR\)/(\w+),',
                        (packages / 'mac80211/Makefile').read_text())
    if 'subsys' not in groups:
        raise ValueError('Missing mac80211 subsystem patch series')
    apply(bp, [packages / 'mac80211/patches' / group for group in groups])
    apply(mt, [packages / 'mt76/patches'])
    uapi = (bp / 'include/uapi/linux/nl80211.h').read_text()
    features = set(re.findall(r'^\s*(NL80211_EXT_FEATURE_\w+)\b', uapi, re.M))
    for src in mt.rglob('*.c'):
        missing = set(re.findall(r'\bNL80211_EXT_FEATURE_\w+', src.read_text())) - features
        if missing:
            raise ValueError(f'{src.name} needs missing nl80211 features {sorted(missing)}')
    header = (bp / 'include/net/mac80211.h').read_text()
    rx = header.split('struct ieee80211_rx_status {', 1)[1].split('\n};', 1)[0]
    if 'status->no_flow_learn' in (mt / 'mac80211.c').read_text() and 'no_flow_learn' not in rx:
        raise ValueError('mt76 needs ieee80211_rx_status.no_flow_learn')


def compile_dtb(entry, tree, linux, work):
    board = entry['target']
    arch = BUILD['ZWRT_ARCH'].get(board, 'mips' if board == 'ramips' else 'arm64')
    src = BUILD['device_tree'](entry)
    dt = Path('arch') / arch / 'boot/dts'
    includes = [src.parent]
    for base in (tree, linux):
        includes.extend([base / dt / board, base / dt, base / 'include'])
    includes.append(linux / 'scripts/dtc/include-prefixes')
    preprocessed = work / (entry['dts'] + '.tmp')
    output = work / (entry['dts'] + '.dtb')
    run(['cc', '-E', '-nostdinc', '-x', 'assembler-with-cpp', '-undef', '-D__DTS__',
         *['-I' + str(inc) for inc in includes], src, '-o', preprocessed])
    run(['dtc', '-@', '-I', 'dts', '-O', 'dtb', '-i', src.parent, '-o', output, preprocessed])
    if entry['compatible'].encode() + b'\0' not in output.read_bytes():
        raise ValueError(f'{src.name} lost its compatible string during compilation')


def kernels(dl, work, data):
    version = data['kernel']
    series = version.rsplit('.', 1)[0]
    linux = work / 'linux'
    unpack(dl / f'linux-{version}.tar.xz', data['kernel_sha256'], linux)
    targets = ROOT / 'target/linux'
    devices = data['devices']
    for board in sorted({e['target'] for e in devices.values()} | {'airoha'}):
        common = 'zte/common' if board in BUILD['ZWRT_ARCH'] else 'generic'
        groups = [targets / common / (kind + '-' + series) for kind in ('backport', 'pending', 'hack')]
        groups.append(targets / board / ('patches-' + series))
        # Copy only the files touched by patches. Read untouched DTS includes
        # from the pristine tree, avoiding six full copies of Linux.
        tree = work / board
        for directory in groups:
            for patch in directory.glob('*.patch'):
                for path in re.findall(r'^--- a/(\S+)', patch.read_text(errors='replace'), re.M):
                    if (linux / path).is_file() and not (tree / path).exists():
                        (tree / path).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(linux / path, tree / path)
        for group in ('generic', board):
            for folder in ('files', 'files-' + series):
                overlay = targets / group / folder
                if overlay.is_dir():
                    shutil.copytree(overlay, tree, symlinks=True, dirs_exist_ok=True)
        apply(tree, groups)
        wed = Path('include/linux/soc/mediatek/mtk_wed.h')
        header = (tree / wed if (tree / wed).exists() else linux / wed).read_text()
        for api in ('mtk_wed_device_flow_flush', 'mtk_wed_device_flow_stats'):
            if api not in header:
                raise ValueError(f'{board} lacks {api} required by mt76')
        if board == 'zte':
            print(run([sys.executable, targets / 'zte/tests/test_pon_stale_gem.py', tree])
                  .strip().splitlines()[-1], 'ZTE PON reset tests')
        for entry in devices.values():
            if entry['target'] == board:
                compile_dtb(entry, tree, linux, work)
    print(f'Compiled {len(devices)} device trees')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--downloads', type=Path, default=ROOT / 'dl')
    parser.add_argument('--build-root', type=Path, default=ROOT,
                        help='Prepared OpenWrt tree with generated package and target metadata')
    args = parser.parse_args()
    BUILD['check_source']()
    data = BUILD['manifest']()
    with tempfile.TemporaryDirectory(prefix='device-preflight-') as tmp:
        work = Path(tmp)
        configs(args.build_root.resolve(), work, data['devices'])
        wireless(args.downloads.resolve(), work)
        kernels(args.downloads.resolve(), work, data)


if __name__ == '__main__':
    main()
