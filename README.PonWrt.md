# PonWrt

This OpenWrt branch ports the Airoha AN7581 and AN7583 device support from [PonWrt](https://github.com/pbs05/ponwrt).

## ⚠️ Disclaimer

PonWrt is an open-source firmware project intended for research and development.

Flashing firmware or modifying PON-related settings involves risks and may result in boot failure, loss of configuration or device-specific data, or failure to register with the PON network. Please back up the original firmware and device data before making any changes.

Users are responsible for ensuring that their use complies with applicable laws, regulations, and network operator requirements. Do not use this project for unauthorized network access, impersonating or cloning another device's identity, or interfering with operator networks.

The authors and contributors are not responsible for device damage, network service disruption, or other consequences resulting from flashing, configuring, or using this project.

## Supported devices

| SoC | Device | Profile | Stock calibration / identity data |
| --- | --- | --- | --- |
| AN7581 | FiberHome AN4475-G2 | `fiberhome_an4475-g2` | `factory` (2 MiB AN4-2MiB layout) |
| AN7581 | FiberHome HG5382A | `fiberhome_hg5382a` | `factory` |
| AN7581 | FiberHome HG5585F CT | `fiberhome_hg5585f-ct` | `factory` |
| AN7581 | FiberHome HG5585F CU | `fiberhome_hg5585f-cu` | `factory` |
| AN7581 | Gemtek XG2010G | `gemtek_xg2010g` | `dsd` |
| AN7581 | Nokia XG-040G-MD tcboot | `nokia_xg-040g-md-tcboot` | `bosa`, `ri` (UBI volumes) |
| AN7581 | Nokia XG-040G-MD UBI | `nokia_xg-040g-md-ubi` | `bosa`, `ri` |
| AN7581 | Nokia XG-040G-TF UBI | `nokia_xg-040g-tf-ubi` | `bosa`, `ri` |
| AN7581 | UnionMan UNG00A | `unionman_ung00a` | `reservearea` |
| AN7581 | ZNXT ZN504XG-D | `znxt_zn504xg-d` | `reservearea` |
| AN7581 | ZNXT ZN515XG-D | `znxt_zn515xg-d` | `reservearea` |
| AN7581 | H3C HM2004-DU | `h3c_hm2004-du` | `factory` |
| AN7583 | Nokia XG-040G-MF | `nokia_xg-040g-mf`, `nokia_xg-040g-mf-ubi` | `bosa`, `ri` |

## Select a profile in menuconfig

Install the feeds, then run `make menuconfig`. Under **Target System**, select
**Airoha ARM** and the board's AN7581 or AN7583 subtarget. Under **Target
Profile**, select the installed flash layout and one of the two PON choices.

- **With PON** uses the original profile name and includes the board's optical
  frontend, the xPON driver, PON utilities and daemon, and the LuCI PON and IPTV
  apps.
- **Without PON** uses the same profile name with a `-no-pon` suffix. Its fresh
  network configuration brings up the Ethernet LAN ports without an optical WAN.

Both choices include LuCI HTTPS and the same board-specific Ethernet, Wi-Fi,
and storage defaults. The FiberHome HG5585F CT/CU and Nokia XG-040G-MD USB-SFP
layouts also have both choices. Use a fresh configuration when switching
choices so saved package selections cannot carry over.
For a build with multiple PON choices, enable
`CONFIG_TARGET_PER_DEVICE_ROOTFS=y` in the initial `.config` before running
`make defconfig`, and leave device-specific packages at their defaults.

The AN4475-G2 board definition comes from [PonWrt's AN4475-G2
profile](https://github.com/pbs05/ponwrt/blob/f6977f2947eb355b106470354feae3d14868fbdd/target/linux/airoha/image/an7581.mk#L444-L483).
Both choices use the 2 MiB factory volume for board data, including Wi-Fi
calibration.

## Build

Use a Linux host with the OpenWrt build prerequisites installed.

```sh
cp feeds.conf.release feeds.conf
./scripts/feeds update -a
./scripts/feeds install -a
make menuconfig
make defconfig
make -j"$(nproc)"
```

Images are written to `bin/targets/airoha/an7581/` or
`bin/targets/airoha/an7583/`.

## Install

Use [AN758x-Stock2UBI](https://github.com/pbs05/an758x-stock2ubi) to back up the stock flash and install the UBI layout. Boot images and Web recovery are provided by [AN758x U-Boot](https://github.com/pbs05/uboot-an758x).

After installing PonWrt, restore the stock calibration and identity data through U-Boot Web or **Network → PON → Configuration → PON board data** in LuCI. Convert FiberHome `factory` backups with [FiberHome Factory](https://github.com/pbs05/fiberhome-factory) first. Restore converted FiberHome data, `reservearea`, or `dsd` backups to the PonWrt `factory` volume. Nokia `bosa` and `ri` backups use volumes with the same names.

The PON driver and userspace repositories are maintained as in-tree packages
and are installed by default in PON-enabled profiles. See [PON integration](package/pon/README.md) for provenance and fixes.

The Nokia MD tcboot profile retains the existing kernel and rootfs UBI
volume IDs. Restore the board’s `bosa` and `ri` data before starting PON.
See the [tcboot build guide](docs/TCBOOT-REMAKE.md).
