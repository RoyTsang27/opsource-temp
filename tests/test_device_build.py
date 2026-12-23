import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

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
        for name in ['ax3000t-ubootmod', 'tr3000-256mb', 'tr3000-ubootmod']:
            with self.subTest(name=name):
                self.assertEqual([e['device'] for e in builder.matrix(name)['include']], [name])

    def test_every_profile_is_a_workflow_choice(self):
        workflow = (ROOT / '.github/workflows/device-build.yml').read_text()
        choices = re.findall(r'^          - ([a-z0-9_-]+)$', workflow.split('options:', 1)[1]
                             .split('permissions:', 1)[0], re.M)
        self.assertCountEqual(choices, ['all', *builder.manifest()['devices']])

    def test_zwrt_profile_coverage_and_ram_boot_only_boards(self):
        devices = builder.manifest()['devices']
        for target, count in [('zte', 32), ('zx279128', 1), ('zx279131', 4)]:
            profiles = builder.zwrt_recipes(target)
            self.assertEqual(len(profiles), count)
            for name in profiles:
                self.assertEqual(builder.matrix(name)['include'][0]['target'], target)
        self.assertEqual({name for name, entry in devices.items() if entry.get('initramfs_only')},
                         {'cmcc_fxm6000', 'star_sg651h', 'star_sg659hz', 'zte_g100s-17n3',
                          'zte_g7611v2', 'zte_zxslc-sr7420', 'zte_f4610u', 'zte_f7610m0',
                          'zte_f7610u'})

    def test_zwrt_config_requires_pon_and_wireless_support(self):
        packages = ['kmod-zte-npu', 'kmod-zte-fnoffload', 'zte-core', 'kmod-zte-direct-ge',
                    'kmod-zte-npu-pon', 'kmod-mt7915e', 'kmod-mt7916-firmware', 'zte-wlan-caldata']
        settings = ['TARGET_zte', 'TARGET_zte_zx279133', 'TARGET_zte_zx279133_DEVICE_zte_g7615',
                    'TARGET_ROOTFS_SQUASHFS', 'TARGET_ROOTFS_INITRAMFS', 'SIGN_FIRMWARE',
                    'DOWNLOAD_CHECK_CERTIFICATE', 'USE_APK'] + ['PACKAGE_' + p for p in packages]
        good = ''.join('CONFIG_' + setting + '=y\n' for setting in settings)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / '.config'
            path.write_text(good)
            builder.check_config('zte_g7615', path)
            for setting in ['PACKAGE_kmod-zte-npu-pon', 'PACKAGE_kmod-mt7915e',
                            'PACKAGE_zte-wlan-caldata', 'TARGET_ROOTFS_INITRAMFS']:
                path.write_text(good.replace('CONFIG_' + setting + '=y', ''))
                with self.subTest(setting=setting), self.assertRaisesRegex(ValueError, setting):
                    builder.check_config('zte_g7615', path)

    def test_unknown_device_is_rejected(self):
        for name in ['tr3000-v2', '../ax3000t', 'all; echo unsafe']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                builder.matrix(name)

    def test_device_sources_and_presets_exist(self):
        builder.check_source()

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

    def test_complete_correct_image_is_accepted(self):
        self.write_info()
        builder.check_images('tr1200', self.output)

    def test_missing_sysupgrade_is_rejected(self):
        self.info['profiles']['cudy_tr1200-v1']['images'][0]['type'] = 'initramfs'
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)

    def test_ram_boot_profile_rejects_missing_or_flash_images(self):
        profile = self.info['profiles'].pop('cudy_tr1200-v1')
        name = 'zte_f4610u'
        self.info.update(target='zx279131/generic', profiles={name: profile})
        image = profile['images'][0]
        dest = name + '-initramfs.bin'
        (self.output / image['name']).rename(self.output / dest)
        image.update(name=dest, type='kernel', filesystem='initramfs')
        self.write_info()
        builder.check_images(name, self.output)
        for images in [[], [dict(image, filesystem='squashfs')],
                       [image, dict(image, type='sysupgrade')], [dict(image, size=0)]]:
            profile['images'] = images
            self.write_info()
            with self.subTest(images=images), self.assertRaises(ValueError):
                builder.check_images(name, self.output)

    def test_corrupted_image_is_rejected(self):
        self.write_info()
        (self.output / 'tr1200-sysupgrade.bin').write_bytes(b'x' * 21)
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)

    def test_wrong_kernel_or_profile_is_rejected(self):
        self.info['linux_kernel']['version'] = '6.18.56'
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)
        self.info['linux_kernel']['version'] = builder.manifest()['kernel']
        self.info['profiles']['other-device'] = self.info['profiles']['cudy_tr1200-v1']
        self.write_info()
        with self.assertRaises(ValueError): builder.check_images('tr1200', self.output)


if __name__ == '__main__':
    unittest.main()
