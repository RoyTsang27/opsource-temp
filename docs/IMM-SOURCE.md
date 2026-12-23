# op-source: ImmortalWrt source (`imm`)

This branch is an independent root snapshot of official
[ImmortalWrt master at `6003f6b8c3278a27712f4fdaaa8d1e5faa2b1f54`](https://github.com/immortalwrt/immortalwrt/tree/6003f6b8c3278a27712f4fdaaa8d1e5faa2b1f54),
created on 2026-11-20. It retains ImmortalWrt's distribution defaults,
package sources, feeds, device definitions and license notices. Its source
history is separate from the OpenWrt-based
[`op-source` reference](https://github.com/tdsafgen1888asd/op-source/tree/main).
The branch was first published in [`RoyTsang27/op-source`](https://github.com/RoyTsang27/op-source/tree/imm).
Updates are published on the [`imm` branch of RoyTsang27/opsource-temp](https://github.com/RoyTsang27/opsource-temp/tree/imm).

## Linux 6.18.71 update, 2026-12-23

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
[Validation record](validation/imm-kernel-6.18.71.json).

## Linux 6.18.70 update, 2026-12-21

The shared kernel and device-build manifest pin Linux 6.18.70 and the
published SHA256 of `linux-6.18.70.tar.xz`. Linux 6.18.69 contains the
fixes carried by five xHCI, Armada 3700 PHY, RTL9300 I²C, and JMicron AHCI
patches, which this update removes. The update also refreshes the execmem,
Raspberry Pi MMC and V3D, MediaTek SPI NAND, and RTL9300 I²C patches.
The Rockchip power-domain patch follows the stable probe API and keeps
registered domains available when the last domain defers.
[Main kernel update](https://github.com/RoyTsang27/opsource-temp/commit/9d63d105e5e97274993dfd9b7a6d90dc7788fada).
[Linux 6.18.69 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.69).
[Linux 6.18.70 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.70).

The Skyworth SK-D840N and STAR SG350H profiles use their external vendor
Linux 6.18.60 tree. [6.18.70 validation](validation/imm-kernel-6.18.70.json).

## Linux 6.18.68 update, 2026-12-15

The shared kernel and device-build manifest pin Linux 6.18.68 and the
published SHA256 of `linux-6.18.68.tar.xz`. The update carries the
timestamp-provider locking rule into the PHY detach backport and refreshes
the ath79 IPv6 alignment, Broadcom DWC3, and MediaTek HDMI patches.
[Main kernel update](https://github.com/RoyTsang27/opsource-temp/commit/6c4b178e1161caf811e65b0a74d8f223cb6b2723).
[Linux 6.18.68 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.68).

The Skyworth SK-D840N and STAR SG350H profiles use their external vendor
Linux 6.18.60 tree. [6.18.68 validation](validation/imm-kernel-6.18.68.json).

## Main source sync, 2026-12-12

The December 12 sync incorporated
[ImmortalWrt's official source sync of 2026-12-10](https://github.com/immortalwrt/immortalwrt/commit/3fa0682adfb7909da58c5e5431b56f884b7575a0)
and the downstream changes through
[`opsource-temp/main` at `3bf102d8`](https://github.com/RoyTsang27/opsource-temp/commit/3bf102d8cbd3783435bf888217776977ade6b5b7).
That sync used Linux 6.18.67 and the ImmortalWrt feeds.

- Add 17 paired Airoha profiles with optional PON, including the Nokia MD
  tcboot layout. The MD and TF tcboot images retain their FIT prefix and
  UBI kernel/rootfs volume IDs. [Device profiles](../README.PonWrt.md).
- Add the AX3000T Ethernet and AN8855 fixes, the netifd WAN teardown fix,
  the hostapd DFS fix, and the reviewed mt76 patch stack from `main` on
  the branch's existing `0936617d` driver source.
- Port the device presets, signing checks and LLVM-BPF tooling. The
  Skyworth SK-D840N and STAR SG350H profiles use the external vendor
  Linux 6.18.60 tree required by those boards.

The [source sync validation record](validation/imm-main-sync-2026-12-12.json)
covers kernel and package patch application, device-tree compilation, PON
profile selection, and signed tcboot packaging with fixture payloads.

## Linux 6.18.67 update, 2026-12-07

The kernel selector pins Linux 6.18.67 and the published SHA256 of
`linux-6.18.67.tar.xz`. [Kernel.org checksums](https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc).

The bridge patch still permits local delivery on disabled ports. It now
passes accepted frames to the local stack and leaves queued frames for the
stable kernel’s reinjection callback. The stable release also supersedes
the carried Broadcom tg3 DMA workaround and the DRM GEM DMA backport.
Refresh the Raspberry Pi VC4 and Realtek phylink patches for the new source
context. Keep the Rockchip RK3568 PCIe PHY firmware loader and preserve the
stable kernel’s longer SRAM initialization timeout.
[Linux 6.18.67 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.67).

Local validation uses the verified 6.18.64 archive and the official
incremental patches through 6.18.67. The results include kernel patch
application, the mac80211 compiler probes and the bridge receive path.
[6.18.67 validation](validation/imm-kernel-6.18.67.json).

## Linux 6.18.66 update, 2026-11-30

Linux 6.18.66 includes fixes for MediaTek flow offload and WED ring
management, Airoha EN7581 thermal interrupt ordering, and transport header
handling after flowtable encapsulation is removed.
[Linux 6.18.66 changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.66).

- Drop the four MediaTek WED backports for ring setup, reset and cleanup,
  and the EN7581 thermal IRQ backport. The stable kernel includes those fixes.
- Refresh the MediaTek PPE patches so clearing a stale flow preserves flows
  in other slots of the same hardware hash bucket.
- Refresh the Airoha patches so the driver registers thermal zones before
  requesting the EN7581 interrupt and continues to support the second CPU sensor.
- Refresh the compiler header and GPT patches to retain the stable CFI guard
  and reject partition entries with a start sector past their end sector.

The kernel selector uses the published SHA256 of `linux-6.18.66.tar.xz`.

```text
ec20b4abccab56c0656ae93aa869d650b3436edb6a88cf557b66fb44911811a9
```

Local patch checks use the verified 6.18.64 archive plus the two official
incremental patches through 6.18.66. The validation record lists the input
checksums, patch results and scope. [6.18.66 validation](validation/imm-kernel-6.18.66.json).

## Linux 6.18.65 update, 2026-11-24

This update selected **Linux 6.18.65**. The generic kernel selector used
the official `linux-6.18.65.tar.xz` archive SHA256 from the
[kernel.org checksum list](https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc):

```text
c92606f956f09dc50b5a0e2af9e86763fce27ada1647de97f8d1ac8cfc95801d
```

The [official changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.65)
records the release on 2026-11-23. Remove 23 obsolete carried patches:
two ksmbd listener fixes, VLAN-ID masking in flowtable keys, ST1202
hardware blinking, the Armada 38x errata selection, the Rockchip PCIe
RX-termination workaround, 15 Rockchip USB/DisplayPort PHY fixes,
the Gemini TVE200 interrupt-trigger fix and the earlier module metadata
extraction workaround. The fixes and updated module metadata handling are supplied
by the stable kernel.

Rebase the retained Rockchip USB/DisplayPort PHY cleanup patches around
the stable reinitialization flag rename, USB3 port delay and USB/DP
mode handling. Preserve the downstream clock-preserving reinitialization,
orientation handling and lane-mapping helpers.

Update the BPDU-filter patch to use its own bridge enum flag at bit 25.
The stable kernel now uses bit 24 for gratuitous-neighbour forwarding;
the two controls must remain independent. Port atomic bridge flag reads
to the carried patch as well.

Refresh EcoNet, i.MX, Raspberry Pi and StarFive patch contexts. Retain the
stable kernel's clock reference cleanup, disabled display defaults,
VC4 component cleanup, bounded DMA descriptor dumps and length-minus-one
DMA burst encoding. Broadcom Ethernet coalescing defaults use the
driver's per-ring fields, preserving user-selected ethtool settings
when rings are reinitialized.

Local kernel preparation uses the verified Linux 6.18.64 archive and
kernel.org's checksum-verified
[6.18.64-to-6.18.65 incremental patch](https://cdn.kernel.org/pub/linux/kernel/v6.x/incr/patch-6.18.64-65.xz).
The complete 6.18.65 archive has not been downloaded for these local
checks. The normal build downloads it using the published archive hash
above. Detailed checks are in the
[6.18.65 validation record](validation/imm-kernel-6.18.65.json).

All 46 kernel patch stacks (generic plus the 45 targets selecting Linux
6.18) and all 324 mac80211 patches apply with zero fuzz and no rejects.
This includes the four targets without a separate platform patch directory.
Focused compiler checks cover wireless socket compatibility, forwarding
interfaces, independent bridge flags, Rockchip OTP error cleanup and
Rockchip USB/DisplayPort reset pairing and power-state failures.

## Linux 6.18.60 to 6.18.64

The initial branch selected Linux **6.18.64** and the SHA256 of
the official `linux-6.18.64.tar.xz` archive:

```text
020d45510c539972e6f14c5c71566878d3b7ef56fb082b3e09134f2ebaade562
```

The archive matches the
[kernel.org checksum list](https://cdn.kernel.org/pub/linux/kernel/v6.x/sha256sums.asc).
The release changes are in the
[official changelog](https://cdn.kernel.org/pub/linux/kernel/v6.x/ChangeLog-6.18.64).

Twelve backports are removed because their implementations are present in
the stable kernel: Airoha cpufreq error handling, BCM2712 HDMI PHY disable,
Macronix fallback flash parameters, Qualcomm SPI NAND ECC context lifetime,
ksmbd TCP keepalive, MediaTek WED reserved buffers, the HORACO SFP quirk,
xHCI root-port recovery, the MT7986 timer frequency, two Atmel QSPI
initialization prerequisites and the IPQ5018 critical clock flag.

Refresh the Raspberry Pi HID, HDMI, camera, framebuffer and DMA patches
around stable changes. Preserve the new Rockchip OTP read mutex and its
unlock path when applying the word-size backport. Preserve the MediaTek
Lynxi PCS register-read error checks when moving its get-state function.
Adapt StarFive's PMU identification patch to the stable probe lifecycle,
using managed sysfs cleanup and the existing unregister error path.

Linux 6.18.61 reverted the `sockaddr_unsized` backport present in
6.18.57 through 6.18.60. Update mac80211's compatibility guard to provide
the type again for 6.18.61 through 6.18.x and increase its package release
to 16. The backports source version and checksum remain those selected
by ImmortalWrt.

## Build

Use a supported Linux build host with a case-sensitive filesystem and
the dependencies listed in the upstream README.

```sh
git clone --branch imm --single-branch https://github.com/RoyTsang27/opsource-temp.git op-source-imm
cd op-source-imm
./scripts/feeds update -a
./scripts/feeds install -a
make menuconfig
make download -j8
make -j2 V=s
```

For an existing build directory on this branch, retain its configuration
and rebuild the kernel and wireless modules together after pulling an
update:

```sh
make defconfig
make target/linux/clean
make package/kernel/mac80211/clean
make package/kernel/mt76/clean
make target/linux/prepare -j1 V=s
make -j2 V=s
```

## Validation

See [the current validation record](validation/imm-kernel-6.18.71.json)
for the kernel-source checksums, per-platform patch results and wireless
checks. The [initial 6.18.64 record](validation/imm-kernel-6.18.64.json)
records the branch's creation. Patches are applied in build-system order
after generic and platform file overlays, using GNU patch with zero fuzz.
Validation uses native kernel contents for every file referenced by a patch.

Local checks establish patch compatibility and focused compiler behavior.
Full firmware compilation and hardware boot have not been verified on
the macOS host.
