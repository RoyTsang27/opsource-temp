# op-source provenance and validation

## Source baselines

| Item | Recorded value |
| --- | --- |
| Repository | `RoyTsang27/opsource-temp`, branch `main` |
| Base | Official `openwrt/openwrt`, branch `main` |
| Current upstream snapshot | `de933ffecbf4f8be32bcc78d5e26170c1317245a` (2026-12-06) |
| Original base commit | `0ad1348fb2a7f49c9c5941d4d8c98f88b6974e8d` |
| Customization reference | `tdsafgen1888asd/Device-Build`, branch `main` |
| Reference commit | `db96277fbc98282751cb1d70b83bc1cd8156eb4d` |
| Import date | 2026-10-13, Asia/Shanghai |
| Kernel | Linux 6.18.71 |
| Kernel archive SHA256 | `d11c81147c62c5e79497a5b21c53e157cc76ffca768b677f52d8433664896536` |

The source is an independent snapshot of the official OpenWrt tree with the
listed customizations. Upstream history is available at the recorded base
commit. All source copyright notices and licenses are retained.

The December sync refreshed the core build system, tools, packages and target
patch series and retired the OpenWrt 6.12 targets. Local profiles, tcboot image
and upgrade logic, and build workflows were carried forward. The snapshot keeps
the downstream netifd WAN teardown fix and the mt76 security patch series.

The [2026-11-06 upstream security audit](UPSTREAM-SECURITY-2026-11-06.md)
records the earlier kernel updates and selected package fixes. The
[Linux 6.18.63 migration kit](../updates/kernel-6.18.63/) covers the earlier
6.18.63 kernel and mt76 update from an op-source 6.18.60 build directory.
The [6.18.71 update](#linux-61871-2026-12-23) records changes to the shared kernel patch stack.

## Device-Build customizations

- Import six one-device presets and the manifest-driven device selector, with
  AX3000T stock, TR3000 v1 stock and TR1200 v1 as the default build matrix.
- Port isolated Ubuntu builds, metadata/hash checks and source provenance
  artifacts. Verify actual firmware signatures before uploading artifacts.
- Preserve OpenWrt's device trees, image recipes, drivers, network configuration
  and calibration mappings for these profiles.
- Correct TR1200's `partition@fe0000` address to `0xfe0000`, matching its unit
  address and end-of-flash backup partition.
- Port verified TLS, archive-member validation, private temporary download
  directories and safe cache handling from the audited download helper.
- Generate firmware signing material and install the trust anchor for APK
  builds. Port the optional trusted-signature policy and fail-closed signing
  recipes into current OpenWrt files while retaining upstream's other changes.
- Port the ucert append exit-status and buffered-close error fix, retaining the
  upstream source pin and raising the package release to 2.
- Replace the reference's ImmortalWrt feeds with pinned official OpenWrt feeds.
  Firmware distribution and manufacturer defaults remain OpenWrt.

The original three-device port used the official OpenWrt definitions for the
other targets.

## Nokia tcboot builds

Select `xg-040g-md-tcboot` or `xg-140g-tf-tcboot` in **OpenWrt Device Build**.
For a local build on a supported Linux host, install the pinned feeds first.
Pass the same device name to the configurator before building.

```sh
cp feeds.conf.release feeds.conf
./scripts/feeds update -a
./scripts/feeds install -a
python3 scripts/device-build.py configure xg-040g-md-tcboot
make -j"$(nproc)"
```

Firmware appears under `bin/targets/airoha/an7581/`. The `factory.bin` is
for the matching device's installed N-WRT tcboot Web recovery. Back up the
original NAND and retain the device's `ri` and `bosa` data before using Web
recovery. The factory image contains an 8 MiB FIT area followed by UBI with
`kernel`, `rootfs` and `rootfs_data` volumes. Use the signed
`sysupgrade.bin` for updates from the same tcboot profile. Sysupgrade
replaces those three firmware volumes and leaves any existing `ri` and
`bosa` volumes in place.

The MD retains both USB controllers and defaults to four LAN ports. Its
**with PON** profile also sets up an optical WAN after board data is
restored. The TF uses its 2.5 GbE port (`lan1`) as WAN and the other three
as LAN. See the [PonWrt profile guide](../README.PonWrt.md).

The [2026-11-18 tcboot remake](TCBOOT-REMAKE.md) follows the active source used
by the owner's [XG-040G-MD reference project](https://github.com/xiangtailiang/OpenWrt-for-XG-040G-MD).
It records the exact source revisions, TF adaptation, preserved stock/UBI
menuconfig entries and local validation for the owner's six main devices.

## Skyworth SK-D840N

Select `sk-d840n` in **Actions → OpenWrt Device Build → Run workflow**. For
a local build, install the pinned feeds and the host `zopfli` package on the
Linux build machine.

```sh
python3 scripts/device-build.py configure sk-d840n
make download -j4
make -j"$(nproc)"
python3 scripts/device-build.py check-images sk-d840n bin/targets/zte/zx279133
```

The preset uses a pinned ZX279133 kernel with checksum-verified updates to
Linux 6.18.60. The firmware artifact includes the kernel provenance, a signed
sysupgrade archive, and a standalone JFFS2 root filesystem. The sysupgrade
archive contains a gzip uImage, a separate DTB, and the JFFS2 root filesystem.
It requires an SK-D840N already running a compatible bootloader and the
`native241` NAND layout. Fresh configurations use `192.168.9.1` on the four
RJ45 LAN ports. Boot, upgrades, and optical service still require hardware
validation for this build.

The [community OpenWrt project](https://github.com/huxiangjs/SK-D840N-OpenWRT)
documents the NAND layout that the [ZX279133 board port](https://github.com/woodnaonly/zx279133-ponwrt-build/tree/7995c29197b8dc47d9282892520693cf060cb964)
uses. The board port documents the compatible bootloader, first installation,
and recovery procedures. The device manifest pins the board and kernel source
commits used here.

## STAR SG350H

Select **ZTE SoCs → ZX279133 → STAR SG350H** in single-device mode in
`make menuconfig`, or choose `sg350h` in the **OpenWrt Device Build** workflow.
The profile defaults to a separate gzip initramfs, the SG350H PPU firmware,
GPIO button hotplug, and USB storage and UAS with their USB/SCSI dependencies.
It also selects block tools, loop devices, ext4 and VFAT for removable media.
The ZX279133 kernel config supplies serial, clocks, GPIO, pinctrl, PWM,
watchdog, and the USB xHCI host driver.

On a Linux build host, install the pinned feeds and `device-tree-compiler`.
The configurator prepares the pinned Linux 6.18.60 tree before resolving
the profile and its kernel dependencies.

```sh
python3 scripts/device-build.py configure sg350h
make -j"$(nproc)"
python3 scripts/device-build.py check-images sg350h bin/targets/zte/zx279133
```

The source build produces `*-star_sg350h-initramfs.itb` for serial bring-up.
It uses `conf@00080002` with kernel load and entry at `0x80200000` and
installs the SG350H PPU firmware to `/lib/firmware/zte/zx279133/mcode_intel.bin`.
The source profile leaves NAND, Ethernet and PON disabled and rejects
sysupgrade.

ZWRT's SG350H profile is on Linux 7.3. The board DTS identifies a MaxLinear
GPY211C, so this profile selects OpenWrt's `kmod-phy-maxlinear` for that PHY.
Ethernet still needs the board's direct-port datapath. ZWRT's native PON,
NPU offload, hardware crypto and dual-NAND image support depend on its
kernel patches and board-specific userspace and flash integration.
[ZWRT board DTS](https://github.com/fxfall/ZWRT/blob/2bd455ae2e792ed7a202d88676479e1860d759ab/target/linux/zte/files/arch/arm64/boot/dts/zte/zx279133-star-sg350h.dts)
[ZWRT ONU profiles](https://github.com/fxfall/ZWRT/blob/2bd455ae2e792ed7a202d88676479e1860d759ab/target/linux/zte/image/pon-onus.mk)
[ZWRT kernel patches](https://github.com/fxfall/ZWRT/tree/2bd455ae2e792ed7a202d88676479e1860d759ab/target/linux/zte/patches-7.3)

For the original SG350H NPU, direct Ethernet, PON and offload stack, build
the donor RAM FIT using the untouched SG350H 1.0.0 ZIP or initramfs ITB.
It preserves the donor kernel, DTB, microcode and ABI-matched modules.

```sh
make -f target/linux/zte/image/sg350h-npu-donor.mk sg350h-npu-initramfs \
    DONOR="/path/to/SG350H 1.0.0.zip"
```

The donor target verifies the input FIT checksum and writes
`bin/targets/zte/zx279133/star_sg350h-npu-donor-initramfs.itb`. Pass
`OVERLAY=/path/to/files` to add or replace eligible files in the ramdisk,
or `OUTPUT=/path/to/image.itb` to override the output path. Without an
overlay, the output matches the donor FIT byte for byte.

## Linux 6.18.55 to 6.18.56

The official source snapshot selects Linux 6.18.55 for MediaTek and Ralink.
Update the generic kernel version/hash to 6.18.56 and retain current official
OpenWrt kernel patches, with these stable-kernel adjustments:

1. Remove `438-v7.3-mtd-spinand-Do-not-update-the-QE-bit-on-devices-without-one.patch`.
   Linux 6.18.56 already limits quad-enable register updates to devices with
   `SPINAND_HAS_QE_BIT` and returns zero from successful chip configuration.
2. Remove `782-v7.3-USB-serial-option-add-Quectel-EG060W.patch`, whose USB serial
   device support is already present in 6.18.56.
3. Remove `787-v7.3-net-usb-qmi_wwan-add-Quectel-EG120K-EA.patch`, whose Quectel
   `2c7c:030b` QMI device entry is already present in 6.18.56.
4. Refresh the LoongArch vDSO prefix-map patch around the stable kernel's
   `CONFIG_CC_OPT_INLINE_MEMSET` line using Device-Build's tested context.

Removing duplicate backports preserves the fixes present in the stable kernel.
The Ralink PWM fixes in current OpenWrt already match the corrected reference.

## Linux 6.18.57 update, 2026-10-15

The manifest and generic kernel pin now select Linux 6.18.57. The source checker
reads the version and SHA256 from the manifest and rejects inconsistent kernel
metadata. Workflow step labels and firmware archive names use the manifest's
kernel version as well.

The official kernel archive was downloaded and verified against kernel.org's
published SHA256. All 592 generic/MediaTek patches and all 498 generic/Ralink
patches applied to the new kernel without rejects. No additional patch changes
were required.

The initial 6.18.56 firmware run compiled all three default devices and passed
the image metadata checks, then failed during standalone signature verification
because ucert could not find `usign`. The verifier now prepends the built host
tool directory to PATH. Regression coverage exercises verification without the
build process's host-tool PATH.

The owner stopped cloud testing after GitHub blocked jobs with an account
billing/spending-limit error, then requested local macOS testing. This update
uses `[skip ci]`; no new GitHub Actions builds are started by this commit.
Future builds can be started manually through **OpenWrt Device Build**.

`docs/OPENWRT-CHANGES.patch` records the original 6.18.56 import. Later source
updates are recorded in Git history.

## mac80211 compatibility fix and preflight, 2026-10-16

Linux 6.18.57 adds `struct sockaddr_unsized`, but backports 7.2 provides its own
definition for kernels older than 6.19. The duplicate definition stops
`net/wireless/core.c` from compiling. The mac80211 build patch now stops defining
the compatibility structure at 6.18.57, and its package release increases to 6.
The separate `kernel_connect` wrapper retains its 6.19 cutoff: that function
still takes `struct sockaddr *` in Linux 6.18.57.

Local preflight on Apple Silicon macOS:

- Verified the backports 7.2 archive against the package's SHA256.
- Reproduced the original duplicate-definition compiler error before patching.
- Applied all 191 mac80211 patches in build-system order without rejects.
- Passed eight AArch64 compiler probes for the socket wrapper, covering version
  cases 6.6.0, 6.12.0, 6.18.0, 6.18.56, 6.18.57, 6.18.58, 6.19.0 and 7.0.0.
- Passed three AArch64 compiler probes for the `kernel_connect` wrapper using
  native declarations from Linux 6.18.56, 6.18.57 and 6.19.
- Passed source checks for Linux 6.18.57 and all six device profiles, 41
  regression tests and shell syntax validation of the release verifier. Five
  signing integration tests were skipped because their temporary native tools
  were unavailable; the previous day's signing results remain recorded below.

The compiler probes use the actual patched backports wrappers, the socket type
from Linux 6.18.57 and the listed native function declarations, with minimal
include stubs and simulated version codes. They verify this compatibility fix;
they do not compile a complete mac80211 module, kernel or firmware image.
Results are recorded in `docs/validation/mac80211-preflight.json`. No additional
errors were found within these checks. This fix uses `[skip ci]` to respect the
owner's request to stop cloud builds.

After updating an existing Linux build tree, clean and rebuild mac80211 before
resuming the firmware build:

```sh
git pull --ff-only
make package/kernel/mac80211/clean
make package/kernel/mac80211/compile -j1 V=s
make -j"$(nproc)"
```

## LLVM host-tool build recovery, 2026-10-17

LLVM source builds now use an explicit single-job Ninja limit. Linux x86-64
owners can instead run `python3 scripts/setup-llvm-bpf.py` to verify and select
OpenWrt's matching prebuilt BPF tools. The helper preserves device/package
selection and checks the complete BPF compiler pipeline on the Linux host.
See `docs/LLVM-BPF.md` for recovery commands, local checks and their limits.

## Linux 6.18.58 update and 6.18.55 migration kit, 2026-10-22

The manifest and generic kernel metadata now select Linux 6.18.58. The official
154,851,680-byte archive was downloaded and its SHA256 matched kernel.org's
published checksum list. Two OpenWrt patches needed refreshing: bridge ARP
suppression now compares the stable kernel's neighbour-address snapshot, and
the FQ-CoDel defaults patch uses the updated MTU/quantum context.

All 592 MediaTek and 498 Ralink kernel patches applied in build-system order
with zero fuzz and no rejects. All 191 mac80211 patches also applied with zero
fuzz. An AArch64 compiler probe reproduced the original socket-type conflict
against Linux 6.18.58's native structure and passed with the compatibility fix.
The probes use minimal include stubs and do not compile a complete module.

`updates/kernel-6.18.58/` is a standalone migration kit for an existing compatible
6.18.55 build directory, with support for the known 6.18.56/57 states. It checks
file hashes, backs up changed files, preserves configuration and toolchains,
and includes a readable unified source patch. See its README for update and
rebuild commands. Kernel objects and kernel modules must be rebuilt for 6.18.58.

The local checks cover patch application and migration behavior. Full firmware
generation and physical-device testing remain unverified. This update uses
`[skip ci]` to keep cloud builds stopped as requested.

The regression run passed 65 tests, including 12 migration checks. Seven tests
were skipped because their native Ninja/signing tools were unavailable. The
packaged kit passed a standalone CLI upgrade from reconstructed 6.18.55 files,
verified download-cache reuse and a second no-op check. Detailed results and
the kit checksum are in `docs/validation/kernel-6.18.58-preflight.json`.

## Linux 6.18.59 update and migration kit, 2026-10-28

The manifest and generic kernel metadata now select Linux 6.18.59. The official
154,844,772-byte archive matched kernel.org's published SHA256 over HTTPS.
The cgroup CLONE_INTO_CGROUP fix is now part of the stable kernel, so its
duplicate OpenWrt backport is removed. The previous bridge, FQ-CoDel, LoongArch
and wireless socket compatibility adjustments are retained.

OpenWrt's separate backports 7.2 wireless source still needed the upstream p54
firmware validation fix for CVE-2026-99100. The new wireless patch makes its
parser identical to Linux 6.18.59 and increases the package release to 7.
See [the dated CVE report](KERNEL-6.18.59-SECURITY.md) for the seven assigned
security fixes mapped to this release and their relevance to these profiles.

Local preflight applied all 591 MediaTek and 497 Ralink kernel patches and all
192 mac80211 patches with zero fuzz and no rejects. The actual socket wrapper
compiled to an AArch64 Linux object against the native 6.18.59 type after
reproducing the original duplicate-definition error. This probe uses minimal
include stubs; it does not compile a complete wireless module.

`updates/kernel-6.18.59/` contains a standalone Python updater, hash-checked
replacement files and a unified patch from the original 6.18.55 snapshot. It
also accepts the compatible 6.18.56/57/58 states. Unknown local edits abort the
update before source writes. Backups, device selection, toolchains and download
caches are retained. Follow the included README to rebuild kernel outputs and
modules together.

Source checks passed for all six published device profiles. The regression
suite passed 67 tests, including 14 migration/bundle checks; seven native
Ninja/signing integration checks were skipped because their tools were absent.
The packaged delivery was also exercised through its standalone CLI against
reconstructed 6.18.55 files, including verified download-cache reuse and a
repeat no-op run. Detailed results are in
`docs/validation/kernel-6.18.59-preflight.json`.

Full firmware compilation and hardware boot remain unverified on this macOS
host. This update uses `[skip ci]`, preserving the request to stop cloud builds.
The separate unpublished PON integration draft is outside these results.

## Local macOS checks on 2026-10-15

- Passed source checks for Linux 6.18.57 and all six device profiles.
- Passed 41 regression tests covering device selection, image metadata/hashes,
  archive extraction, download/cache handling and signature-verification
  orchestration, including the missing host-tool PATH regression.
- Built the repository-pinned json-c, libubox, usign, ucert and fwtool sources
  natively on Apple Silicon, after verifying source checksums and applying the
  package patches. The temporary build used CMake 3.31.6, pkgconf 2.5.1 and the
  macOS 15.4 SDK with Apple Clang 21.
- Passed four real signing-tool integration tests: certificate append and
  verification, failed certificate writes, truncated signatures, and the real
  image signing recipes plus standalone release verification. Verification
  succeeds with the signing tools removed from the inherited PATH and rejects
  tampered images. The fifth test needs Linux's `/dev/full` and was skipped.
  Overall, 45 tests passed and one Linux-only test was skipped.
- Passed `actionlint` 1.7.12 for both active workflows and shell syntax checks
  for the signature verification helper.

The local host is Apple Silicon macOS, with a case-insensitive workspace and
GNU make 3.81. A full native build needs a case-sensitive build volume and the
build prerequisites, including GNU make 4.1 or newer. No Linux VM or container
runtime was found. Full Linux 6.18.57 firmware generation remains unverified.

## Checks on 2026-10-13

- Verified the downloaded official `linux-6.18.56.tar.xz` against the recorded
  SHA256 and kernel.org's published list.
- Applied all 592 active generic/MediaTek patches and all 498 active
  generic/Ralink patches in build-system order, with generic and target file
  overlays. Every patch applied and no `.rej` files remained.
- Passed source checks for all six device profiles.
- Passed 41 local regression tests for selection, image metadata/hashes,
  archive extraction, TLS/cache handling and signing orchestration. The five
  real-host-signing-tool integration tests were skipped locally because their
  compiled tools were unavailable.
- Passed `actionlint` for both active workflows and shell syntax validation for
  the signature verification helper.

Patch applicability and source assertions do not establish successful kernel or
firmware compilation. TR1200 image size,
physical boot, calibration, Wi-Fi, USB and upgrade behavior require completed
firmware builds and hardware testing.

The local checks use original kernel contents of all patch-referenced files,
plus target overlays. They do not compile the kernel. Signed-image integration
CI builds the actual pinned json-c, libubox, usign, ucert and fwtool sources,
applies their package patches and tests successful verification, write/flush
errors, truncated signatures and tampered firmware.

## Linux 6.18.63 and latest mt76, 2026-11-11

Linux 6.18.63 was released on 2026-11-10. The downloaded archive matches
kernel.org's SHA-256. Four carried OpenWrt patches are redundant with stable
fixes to QPIC NAND, IPQ5018 clocks, Airoha cpufreq and the MT7986 timer and
have been removed.

The default mt76 package now pins upstream HEAD
`0936617dc529ff9da0385221d3fa6de732231177`, checked on 2026-11-11. This is
OpenWrt's official 2026-10-28 source snapshot, with its two subsequent
mt76x02/mt76x2u fixes. The official source archive was verified against the
package checksum and its files compared with the commit's GitHub archive.

The matching official mac80211 subsystem patches and MediaTek WED/PPE flow
interfaces are included. Kernel and backports copies of the shared flow
structures retain the upstream layout assertions. Both copies passed an
AArch64 object compile and MIPS syntax check. The socket compatibility guard
continues to handle the stable API reversal in Linux 6.18.61.

The standalone kit under `updates/kernel-6.18.63/` updates the recorded
op-source 6.18.60 build tree without replacing its configuration, feeds,
device definitions, toolchains or download cache. The source patch is based
on commit `a8854f0e7dcacd2b21ccbccaf0dd9d2fd93f4ae1`; the hash-checked updater
also accepts the published op-source 6.18.62 file states.

All 42 kernel patch stacks, all 247 mac80211 patches and both mt76 patches
passed local application with zero fuzz and no rejects. The 79-test Python
suite passed with one platform-specific skip. The extracted delivery kit was
applied to the actual historical 6.18.60 and 6.18.62 source files. Full Linux
firmware compilation and hardware boot have not been verified. The detailed
check record is [kernel-6.18.63-preflight.json](validation/kernel-6.18.63-preflight.json).

## Linux 6.18.64, 2026-11-18

Update the latest `RoyTsang27/opsource-temp` main branch, including its
MT7981 survey fix, to Linux 6.18.64. The release is dated 2026-11-17 in the
[official changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.64).
The source archive SHA256 matches the
[kernel.org checksum list](https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc).
Both the kernel selector and device/image validation manifest select 6.18.64.

Four carried patches are already implemented by the new stable kernel and
are removed: the Macronix MX25L12805D fallback parameters, the two Microchip
QSPI initialization callback prerequisites, and the BCM2712 HDMI PHY disable
implementation. Their native kernel implementations remain in place.

Refresh the Rockchip OTP word-size patch around the new read mutex, retaining
the unlock path after clock-enable errors and the clock/mutex cleanup after
allocation or read errors. Refresh the Raspberry Pi HDMI clock-release patch
around the new scrambling shutdown order. Refresh both the IMX219 binning
patch and its later revert to retain the stable kernel's 1706-line defaults.

All 42 generic/platform patch stacks applied to the verified 6.18.64 archive
with zero fuzz and no rejects. The actual mac80211 forward-path guard compiled
against the prepared MediaTek, Ralink and Airoha kernel declarations, passed
host execution, and passed AArch64/MIPS syntax checks. The fully patched
Rockchip OTP read function passed host checks for byte/16-bit/32-bit reads and
clock-enable, allocation and read failures, with locks and clocks released.
The 93-test regression suite passed with two skips: Linux `/dev/full` and the
optional current-version migration-kit comparison (there is no 6.18.64 kit).
Full Linux firmware compilation and device boot remain unverified.

After updating an existing checkout, rebuild its kernel and wireless modules:

```sh
make defconfig
make target/linux/clean
make package/kernel/mac80211/clean
make package/kernel/mt76/clean
make target/linux/prepare -j1 V=s
make -j2 V=s
```

## Linux 6.18.65, 2026-11-24

Update `RoyTsang27/opsource-temp` from main commit
`82e5038ab8397119446564ffa70734e542be0590` to Linux 6.18.65, retaining the
2026-11-22 MD/TF tcboot boot fix. The kernel selector and device manifest
both use the kernel.org archive SHA256
`c92606f956f09dc50b5a0e2af9e86763fce27ada1647de97f8d1ac8cfc95801d`.

The [official changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.65)
is dated 2026-11-23 and contains 2,145 change entries plus the release commit
`4700e3adf3b24b39dd4929e9c6d62811ba3ccea8`. Changes most relevant to routers
include:

- IPv6 conntrack retains the full next-header offset during fragment
  reassembly. Previously, offsets above 255 could wrap, making conntrack
  classify a packet differently from IPv6 local delivery.
- Flowtable lookup masks VLAN tags to the 12-bit VID. Priority-tagged VLAN
  traffic can consequently match its offload entry instead of missing it.
  Bridge forwarding also distinguishes foreign DSA ports when deciding
  whether VLAN untagging is performed by hardware.
- TCP rechecks an unaccepted child's state under the BH lock to prevent a
  double destruction/use-after-free during listener teardown. Conntrack's
  garbage collector waits for running work during network-namespace cleanup.
- BPF fixes cover split-BTF bounds, extension-program context limits, object
  lifetimes, socket-buffer writes and stream buffer accounting.
- SMB server fixes include listener and interface-list lifetimes, RPC pipe
  handle validation, allocation accounting and read-only stream creation.
  The release also includes USB, storage, filesystem and architecture fixes.

OpenWrt builds mac80211 backports and mt76 from separate package sources.
The Linux changelog's wireless entries do not by themselves replace those
packages. This update retains the selected package versions and validates
compatibility with the new kernel interfaces.

Remove six obsolete carried patches: the two ksmbd listener backports,
ST1202 hardware blinking, the Rockchip PCIe RX-termination workaround,
the Armada 38x Cortex-A9 errata selection, and
OpenWrt's earlier `modules.builtin.modinfo` extraction workaround. Linux
6.18.65 contains the first five implementations and fixes `.modinfo`
retention/extraction with `KEEP`, non-allocatable metadata and `--dump-section`.

The bridge BPDU-filter patch now uses its own enum bit 25 and atomic flag
reads. Bit 24 belongs to the new upstream gratuitous-neighbour forwarding
control, so reusing the previous numeric bit would couple two independent
settings. Native and AArch64/MIPS compiler probes verify their independence.

Refresh EcoNet, Rockchip and Raspberry Pi patch contexts while retaining
stable changes: clock reference cleanup, existing PCIe reset pins, default
disabled display blocks, VC4 component cleanup, bounded DMA descriptor dumps,
and length-minus-one DMA burst encoding. Broadcom Ethernet coalescing defaults
are now set through the stable driver's per-ring fields so user-selected
ethtool values survive ring reinitialization.

The [preflight record](validation/kernel-6.18.65-preflight.json) records the
kernel patch stacks, compiler probes, device trees, packaging and regression
results. All 42 generic/platform patch stacks passed with zero fuzz and no
rejects. Twelve device trees, four tcboot image packaging checks and both
sysupgrade signatures passed. The regression suite passed 97 tests with two
expected skips (Linux `/dev/full` and a current-version migration kit).
Local source preparation uses the previously verified 6.18.64 archive
and kernel.org's checksum-verified
[6.18.64-to-6.18.65 incremental patch](https://cdn.kernel.org/pub/linux/kernel/v6.x/incr/patch-6.18.64-65.xz).
The full 6.18.65 archive download was incomplete; its published SHA256 is used
for normal OpenWrt downloads, and the local check does not claim to have
verified that incomplete archive. Both the complete changelog and incremental
patch match kernel.org's published checksums.

Device-tree and packaging checks cover the owner's AX3000T, XG-040G-MD,
XG-040G-MF, XG-140G-TF, TR3000 and TR1200 profiles. Factory/sysupgrade tests use
fixture kernel/rootfs payloads. Full Linux firmware compilation and hardware
boot remain unverified. Commits use `[skip ci]`; cloud builds are not started.

## Linux 6.18.66, 2026-11-30

This update moves the shared OpenWrt kernel from 6.18.65 to 6.18.66.
The ZX279133 profiles use their separate, prepared 6.18.60 kernel.

The [upstream changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.66)
contains 985 changes plus the release commit. Router fixes include:

- MediaTek PPE cleanup preserves flows bound to other slots in the same hardware
  hash bucket. The WED updates fix ring setup, reset and detach on affected chips.
- Flow offloading keeps the correct transport header after removing VLAN, PPPoE
  or tunnel headers and extends the connection tracking timeout for GRE flows.
- Bridge VLAN deletion handles switch offload errors, and nftables releases
  resources when hardware offload rule deletion fails.
- Airoha EN7581 registers the thermal zone before requesting its interrupt.
  This fixes a crash reported on the Nokia XG-040G-MD.

Remove the duplicate bridge VLAN patch and refresh the carried MediaTek PPE,
Airoha thermal, compiler header and GPT patches. The refreshed patches preserve
the new upstream behavior alongside the OpenWrt changes.

Local preflight applied all 42 generic and platform patch stacks with zero
fuzz or rejects, compiled 12 device trees, and verified the Nokia tcboot
factory and sysupgrade packaging with test payloads. The regression suite
passed 101 tests and skipped 2.

The preflight used a checksum-verified 6.18.64 archive and the two official,
checksum-verified incremental patches through 6.18.66. The pinned SHA256 is
from kernel.org's checksum list. A complete firmware build and hardware boot
remain unverified.

## Linux 6.18.67, 2026-12-07

The shared OpenWrt kernel moves to Linux 6.18.67. The STAR SG350H and Skyworth
SK-D840N profiles use their separately pinned ZX279133 kernel at 6.18.60.

The stable release includes the bridge fix for queued link-local frames,
STMMAC receive checksum fixes and dedicated DRM DMA device support. The OpenWrt
bridge patch now passes accepted frames from disabled ports to the local stack
and lets the kernel reinjection callback consume queued frames. The kernel
replaces five carried DRM, STMMAC and tg3 patches. The Broadcom VC4 and Realtek
PCS patches were refreshed for the stable tree.
[Linux 6.18.67 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.67)

Local preflight applied 45 generic and platform patch stacks, plus the
mac80211, mt76, hostapd and dnsmasq package patch series, without fuzz or
rejects. AArch64 and MIPS compiler probes exercised the mac80211 WEXT caller.
A bridge probe checked accepted, queued and rejected frame ownership.
All 12 device trees compiled. Four Nokia tcboot packaging fixtures passed
image validation, including both sysupgrade signatures. The regression
suite passed 101 tests and skipped 2.

The kernel patch checks used files from the verified Linux 6.18.64 archive
with checksum-verified stable increments through 6.18.67. A complete Linux
firmware build and hardware boot remain unverified.

## Linux 6.18.68, 2026-12-15

Linux 6.18.68 is the shared OpenWrt kernel. STAR SG350H and Skyworth SK-D840N
use their separately pinned ZX279133 kernel at 6.18.60. The stable release
includes fixes for connection tracking, PHY teardown, and STMMAC checksum
capability reporting.
[Linux 6.18.68 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.68)

The PHY detach backport preserves the stable kernel's timestamp-provider
locking rule. The ath79 IPv6 alignment, Broadcom DWC3, and MediaTek HDMI
patches were refreshed for the updated source.
[OpenWrt kernel update proposal](https://github.com/openwrt/openwrt/pull/27523)

Local preflight applied all 45 kernel patch stacks and the mac80211 and
mt76 patch series without fuzz or rejects. AArch64 and MIPS compiler probes
checked the mac80211 WEXT caller. The preflight compiled 25 device trees,
including 13 from the PonWrt port, and validated four Nokia tcboot packaging
fixtures. The regression suite passed 101 tests and skipped 2.

The kernel patch checks used files from the verified Linux 6.18.64 archive
with checksum-verified stable increments through 6.18.68. A complete Linux
firmware build and hardware boot remain unverified.

## Linux 6.18.70, 2026-12-20

The shared OpenWrt kernel moves to Linux 6.18.70. STAR SG350H and Skyworth
SK-D840N use the separately pinned ZX279133 kernel at 6.18.60.

The update removes local xHCI, Armada 3700 PHY, RTL9300 I²C, and JMicron AHCI
patches covered by Linux 6.18.69. It refreshes the carried execmem, Raspberry
Pi MMC and V3D, MediaTek SPI NAND, and RTL9300 I²C patches against 6.18.70.
See the [6.18.69 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.69)
and [6.18.70 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.70).

Local checks verified the kernel.org archive checksum and applied all 46
shared kernel patch stacks without fuzz or rejects. The regression suite passed
101 tests and skipped 2. Full firmware builds and hardware tests are pending.

## Linux 6.18.71, 2026-12-23

The shared kernel and device manifest use Linux 6.18.71. The updated
`SUBARCH` patch preserves the kernel's new `PYTHONDONTWRITEBYTECODE` export.
[Kernel.org checksums](https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc).

The Filogic and Airoha patch stacks applied without fuzz. Checks covered
five Filogic and 26 Airoha device trees, wireless compatibility and signed
tcboot image packaging with fixture payloads. The ZTE SK-D840N and SG350H
profiles still use the external ZX279133 kernel at 6.18.60. Both device
trees compiled with the vendor bindings.

Raspberry Pi builds remain outside this update. The `bcm27xx` GPIO alias
and BCM2835 MMC patches need changes for 6.18.71. Full firmware builds and
hardware boot remain unverified.
