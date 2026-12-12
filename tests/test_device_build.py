import gzip
import hashlib
from io import BytesIO
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('device_build', ROOT / 'scripts/device-build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class SelectionTests(unittest.TestCase):
    def test_default_matrix_builds_three_devices_on_correct_targets(self):
        entries = builder.matrix('all')['include']
        self.assertEqual([(e['device'], e['target'], e['subtarget']) for e in entries],
                         [('ax3000t', 'mediatek', 'filogic'),
                          ('tr3000', 'mediatek', 'filogic'),
                          ('tr1200', 'ramips', 'mt76x8')])

    def test_optional_layouts_are_explicit_single_device_choices(self):
        for name in ['ax3000t-ubootmod', 'tr3000-256mb', 'tr3000-ubootmod',
                     'xg-040g-md-tcboot', 'xg-140g-tf-tcboot', 'sk-d840n']:
            with self.subTest(name=name):
                self.assertEqual([e['device'] for e in builder.matrix(name)['include']], [name])

    def test_unknown_device_is_rejected(self):
        for name in ['tr3000-v2', '../ax3000t', 'all; echo unsafe']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                builder.matrix(name)

    def test_device_sources_and_presets_exist(self):
        builder.check_source()

    def test_sg350h_matrix_uses_the_pinned_kernel(self):
        self.assertEqual(builder.matrix('sg350h')['include'], [{
            'device': 'sg350h', 'target': 'zte', 'subtarget': 'zx279133',
            'profile': 'star_sg350h', 'kernel': '6.18.60',
        }])

    def resolved_config(self):
        return '\n'.join([
            'CONFIG_TARGET_ramips=y', 'CONFIG_TARGET_ramips_mt76x8=y',
            'CONFIG_TARGET_ramips_mt76x8_DEVICE_cudy_tr1200-v1=y',
            'CONFIG_TARGET_ROOTFS_SQUASHFS=y', 'CONFIG_SIGN_FIRMWARE=y',
            'CONFIG_DOWNLOAD_CHECK_CERTIFICATE=y', 'CONFIG_USE_APK=y',
            'CONFIG_PACKAGE_kmod-mt7603=y', 'CONFIG_PACKAGE_kmod-mt7615e=y',
            'CONFIG_PACKAGE_kmod-mt7663-firmware-ap=y', 'CONFIG_PACKAGE_kmod-usb2=y',
            'CONFIG_PACKAGE_luci-ssl=y'])

    def test_resolved_config_requires_correct_device_and_wifi(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / '.config'
            good = self.resolved_config()
            path.write_text(good)
            builder.check_config('tr1200', path)
            cases = [good.replace('CONFIG_PACKAGE_kmod-mt7615e=y', ''),
                     good.replace('cudy_tr1200-v1', 'cudy_wr300-v1'),
                     good + '\nCONFIG_TARGET_ramips_mt76x8_DEVICE_cudy_wr300-v1=y',
                     good + '\nCONFIG_TARGET_ALL_PROFILES=y',
                     good.replace('CONFIG_SIGN_FIRMWARE=y', '')]
            for text in cases:
                with self.subTest(text=text):
                    path.write_text(text)
                    with self.assertRaises(ValueError): builder.check_config('tr1200', path)

    def test_sk_d840n_requires_jffs2_and_external_kernel(self):
        settings = '\n'.join([
            'CONFIG_TARGET_zte=y', 'CONFIG_TARGET_zte_zx279133=y',
            'CONFIG_TARGET_zte_zx279133_DEVICE_skyworth_sk-d840n=y',
            'CONFIG_TARGET_ROOTFS_JFFS2=y', 'CONFIG_SIGN_FIRMWARE=y',
            'CONFIG_DOWNLOAD_CHECK_CERTIFICATE=y', 'CONFIG_USE_APK=y',
            'CONFIG_KERNEL_CC_OPTIMIZE_FOR_SIZE=y',
            'CONFIG_PACKAGE_sk-layout-check=y', 'CONFIG_PACKAGE_luci-ssl-openssl=y',
            'CONFIG_EXTERNAL_KERNEL_TREE="/build/kernel"',
        ])
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / '.config'
            path.write_text(settings)
            builder.check_config('sk-d840n', path)
            for text in (
                settings.replace('CONFIG_TARGET_ROOTFS_JFFS2=y', ''),
                settings.replace('="/build/kernel"', '=""'),
                settings + '\nCONFIG_TARGET_ROOTFS_SQUASHFS=y',
            ):
                with self.subTest(text=text), self.assertRaises(ValueError):
                    path.write_text(text)
                    builder.check_config('sk-d840n', path)

    def test_tr1200_backup_partition_matches_its_address(self):
        source = (ROOT / 'target/linux/ramips/dts/mt7628an_cudy_tr1200-v1.dts').read_text()
        partition = source.split('partition@fe0000 {', 1)[1].split('};', 1)[0]
        self.assertIn('reg = <0xfe0000 0x10000>;', partition)


class ImageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name)
        payload = b'firmware test payload'
        (self.output / 'tr1200-sysupgrade.bin').write_bytes(payload)
        self.info = {
            'target': 'ramips/mt76x8', 'linux_kernel': {'version': builder.manifest()['kernel']},
            'profiles': {'cudy_tr1200-v1': {'images': [{
                'type': 'sysupgrade', 'name': 'tr1200-sysupgrade.bin',
                'size': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}]}}}

    def write_info(self):
        (self.output / 'profiles.json').write_text(json.dumps(self.info))

    def test_sg350h_requires_a_ram_boot_fit(self):
        fit = self.output / 'openwrt-zte-zx279133-star_sg350h-initramfs.itb'
        fit.write_bytes(b'FIT fixture')
        image = {
            'type': 'kernel', 'filesystem': 'initramfs', 'name': fit.name,
            'size': fit.stat().st_size, 'sha256': hashlib.sha256(fit.read_bytes()).hexdigest(),
        }
        self.info = {
            'target': 'zte/zx279133', 'linux_kernel': {'version': '6.18.60'},
            'profiles': {'star_sg350h': {'images': [image]}},
        }
        self.write_info()
        with patch.object(builder, 'check_sg350h_fit') as check_fit:
            builder.check_images('sg350h', self.output)
            check_fit.assert_called_once_with(fit)
        image['type'] = 'sysupgrade'
        self.write_info()
        with self.assertRaisesRegex(ValueError, 'requires one initramfs FIT'):
            builder.check_images('sg350h', self.output)

    def test_complete_correct_image_is_accepted(self):
        self.write_info()
        builder.check_images('tr1200', self.output)

    def test_missing_sysupgrade_is_rejected(self):
        self.info['profiles']['cudy_tr1200-v1']['images'][0]['type'] = 'initramfs'
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)

    def test_corrupted_image_is_rejected(self):
        self.write_info()
        (self.output / 'tr1200-sysupgrade.bin').write_bytes(b'x' * 21)
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)

    def test_wrong_kernel_or_profile_is_rejected(self):
        self.info['linux_kernel']['version'] = '6.18.52'
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)
        self.info['linux_kernel']['version'] = builder.manifest()['kernel']
        self.info['profiles']['other-device'] = self.info['profiles']['cudy_tr1200-v1']
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)

    def test_tcboot_requires_factory_and_sysupgrade(self):
        entry = builder.device('xg-040g-md-tcboot')
        self.info['target'] = 'airoha/an7581'
        self.info['profiles'][entry['profile']] = self.info['profiles'].pop('cudy_tr1200-v1')
        images = self.info['profiles'][entry['profile']]['images']
        self.write_info()
        with self.assertRaisesRegex(ValueError, 'No factory image'):
            builder.check_images('xg-040g-md-tcboot', self.output)
        factory = self.output / 'factory.bin'
        factory.write_bytes(b'factory image')
        images.append({'type': 'factory', 'name': factory.name, 'size': factory.stat().st_size,
                       'sha256': hashlib.sha256(factory.read_bytes()).hexdigest()})
        self.write_info()
        builder.check_images('xg-040g-md-tcboot', self.output)


class SkD840nImageTests(unittest.TestCase):
    def test_sysupgrade_requires_matching_boot_and_root_components(self):
        root = b'\x85\x19test rootfs'
        payload = gzip.compress(b'Linux version 6.18.60 (builder)\0')
        header = struct.pack('>7I4B32s', 0x27051956, 0, 0, len(payload),
                             0x80200000, 0x80200000, zlib.crc32(payload),
                             5, 22, 2, 1, b'SK-D840N')
        header = header[:4] + struct.pack('>I', zlib.crc32(header)) + header[8:]
        parts = {
            'CONTROL': b'BOARD=skyworth_sk-d840n\n',
            'kernel': header + payload,
            'dtb': b'\xd0\x0d\xfe\xed' + bytes(36) + b'skyworth,sk-d840n\0',
            'root': root,
        }

        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            image = output / 'sysupgrade.bin'
            rootfs = output / 'rootfs.jffs2'
            rootfs.write_bytes(root)

            def write_image(parts):
                with tarfile.open(image, 'w:') as archive:
                    for name, data in parts.items():
                        member = tarfile.TarInfo('sysupgrade-skyworth_sk-d840n/' + name)
                        member.size = len(data)
                        archive.addfile(member, BytesIO(data))
                # OpenWrt appends its image metadata after the tar stream.
                with image.open('ab') as stream:
                    stream.write(b'fwtool trailer')
                profile = builder.device('sk-d840n')['profile']
                info = {
                    'target': 'zte/zx279133', 'linux_kernel': {'version': '6.18.60'},
                    'profiles': {profile: {'images': [
                        {'type': kind, 'name': path.name, 'size': path.stat().st_size,
                         'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
                        for kind, path in (('sysupgrade', image), ('rootfs', rootfs))
                    ]}},
                }
                (output / 'profiles.json').write_text(json.dumps(info))

            write_image(parts)
            builder.check_images('sk-d840n', output)
            for name, data in (('kernel', header + payload[:-1]), ('root', root + b'x'),
                               ('dtb', bytes(64)), ('CONTROL', b'BOARD=another_board\n')):
                with self.subTest(member=name), self.assertRaises(ValueError):
                    write_image(dict(parts, **{name: data}))
                    builder.check_images('sk-d840n', output)


class TcbootUpgradeTests(unittest.TestCase):
    def test_both_shared_archives_and_existing_ubi_can_reach_flash(self):
        base = ROOT / 'package/base-files/files/lib/upgrade'
        platform = ROOT / 'target/linux/airoha/an7581/base-files/lib/upgrade/platform.sh'
        check = r'''
            . "$1/common.sh"
            eval "$(sed '/^\. \/lib\/functions\.sh$/d' "$1/nand.sh")"
            . "$2"
            test_board="$3"
            layout="$5"
            board_name() { echo "$test_board"; }
            nand_find_ubi() { [ "$layout" = absent ] || echo ubi0; }
            nand_find_volume() {
                [ "$layout" = "missing-$2" ] && return 0
                case "$2" in
                    kernel) echo ubi0_0 ;;
                    rootfs) [ "$layout" = wrong-id ] && echo ubi0_3 || echo ubi0_1 ;;
                esac
            }
            nand_do_upgrade() {
                [ "$CI_SKIP_KERNEL_MTD:$CI_UBIPART:$CI_KERNPART:$CI_ROOTPART" = 1:ubi:kernel:rootfs ] &&
                    echo "ready to write"
            }
            "$6" "$4"
        '''
        for name in ['xg-040g-md-tcboot', 'xg-140g-tf-tcboot']:
            entry = builder.device(name)
            with self.subTest(device=name), tempfile.TemporaryDirectory() as temporary:
                files = Path(temporary)
                directory = files / ('sysupgrade-' + entry['profile'])
                directory.mkdir()
                (directory / 'CONTROL').write_text('BOARD=' + entry['profile'] + '\n')
                (directory / 'kernel').write_bytes(bytes.fromhex('d00dfeed'))
                (directory / 'root').write_bytes(b'hsqs')
                archive = files / 'sysupgrade.bin'
                with tarfile.open(archive, 'w') as tar:
                    tar.add(directory, arcname=directory.name)
                broken = files / 'kernel-only.bin'
                with tarfile.open(broken, 'w') as tar:
                    tar.add(directory, arcname=directory.name, recursive=False)
                    for member in ['CONTROL', 'kernel']:
                        tar.add(directory / member, arcname=directory.name + '/' + member)

                def run(board, image, layout='attached', action='platform_do_upgrade'):
                    return subprocess.run(['bash', '-c', check, 'tcboot', str(base), str(platform),
                                           board, str(image), layout, action],
                                          capture_output=True, text=True)

                board = entry['compatible']
                result = run(board, archive, action='platform_check_image')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('ready to write', run(board, archive).stdout)
                other_board = ('nokia,xg-140g-tf-tcboot' if '040g' in board
                               else 'nokia,xg-040g-md-tcboot')
                result = run(other_board, archive, action='platform_check_image')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('ready to write', run(other_board, archive).stdout)
                for result in [run(board, archive, layout) for layout in
                               ['absent', 'missing-kernel', 'missing-rootfs', 'wrong-id']] + [
                               run(board, broken), run(board, directory / 'kernel')]:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertNotIn('ready to write', result.stdout)
                # A structurally valid archive for the stock bootloader is excluded.
                wrong = files / 'wrong-board.bin'
                with tarfile.open(wrong, 'w') as tar:
                    tar.add(directory, arcname='sysupgrade-nokia_xg-040g-md')
                self.assertNotEqual(run(board, wrong).returncode, 0)


class TcbootMacTests(unittest.TestCase):
    def test_environment_mac_is_validated_before_network_setup(self):
        system = ROOT / 'package/base-files/files/lib/functions/system.sh'
        network = ROOT / 'target/linux/airoha/an7581/base-files/etc/board.d/02_network'
        harness = r'''
            eval "$(sed '/^\. /d' "$1")"
            eval "$(sed -n '/^an7581_setup_interfaces()/,/^board_config_update/{ /^board_config_update/d; p; }' "$2")"
            layout="$5"
            find_mtd_index() { [ "$layout" != absent ] && echo 1; }
            contents="$4"
            strings() { printf '%s\n' "$contents"; }
            ucidef_set_network_device_mac() { echo "device $1 $2"; }
            ucidef_set_label_macaddr() { echo "label $1"; }
            an7581_xg040g_tcboot_ensure_mac "$3"
        '''
        for board in ['nokia,xg-040g-md-tcboot', 'nokia,xg-140g-tf-tcboot']:
            for env, layout, expected in [
                    ('ethaddr=00:11:22:AA:BB:CC\nethaddr=00:00:00:00:00:00', 'attached',
                     'device lan1 00:11:22:aa:bb:cc\ndevice br-lan 00:11:22:aa:bb:cd\nlabel 00:11:22:aa:bb:cc\n'),
                    ('ethaddr=invalid', 'attached', ''),
                    ('unrelated=value', 'attached', ''),
                    ('ethaddr=00:11:22:aa:bb:cc', 'absent', '')]:
                with self.subTest(board=board, env=env, layout=layout):
                    result = subprocess.run(['bash', '-c', harness, 'tcboot', str(system),
                                             str(network), board, env, layout],
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, expected)
        result = subprocess.run(['bash', '-c', harness, 'tcboot', str(system), str(network),
                                 'nokia,xg-040g-md', 'ethaddr=00:11:22:aa:bb:cc', 'attached'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, '')


if __name__ == '__main__':
    unittest.main()
