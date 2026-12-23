# Linux 7.3 router defaults

Reviewed for the six MediaTek Device Build profiles and the AN7581, AN7583
and EN7523 Airoha targets. The goal is a general-purpose router with bounded
memory and image size. These are source defaults; throughput and latency still need measurement on the devices.

## Scope and inventory

The review covers the 6.19, 7.0, 7.1, 7.2 and 7.3 release feature groups and
compares the actual upstream Linux 6.18.63 and 7.3.4 Kconfig declarations.
[kernel-7.3-new-options.csv](kernel-7.3-new-options.csv) lists **all 849 added
symbols**, their source paths, types and prompts. The comparison excludes
`scripts/` and `tools/` test fixtures, deduplicates symbol names across
architectures, and includes architecture-specific drivers and kernel samples.
An empty prompt denotes an internal symbol or an unprompted default.

This is a configuration inventory, not a claim that every kernel change has a
switch. Fixes and implementation improvements arrive with the pinned kernel;
many new interfaces require applications to use them. Existing symbols can
also acquire new implementations, such as NTFS, without appearing in this list.

The input archive SHA-256 values are:

| Archive | SHA-256 |
| --- | --- |
| linux-6.18.63.tar.xz | `81764a545072d160748beff4d9de2e7d95aa9f16e8261110288f067a2cc61d71` |
| linux-7.3.4.tar.xz (feature inventory) | `b11b6df8295e8e991ff040b71aaa4994a8b55caa23b6b092907f195b5840fd1f` |
| linux-7.3.5.tar.xz | `8f293f83d54f0b7b9be56863ebc5e4ea79d73e530b4ae55c572be97ef39f0990` |
| linux-7.3.6.tar.xz | `8183d475a76a0faffa92d6cd500af421f589dfd0300a0f1060bb875e11d45723` |
| linux-7.3.7.tar.xz | `c4cbb90c12f90d59e49320b9ab0b5e7b7de0c15dd56ede5bc0c81ba16b30e59d` |
| linux-7.3.9.tar.xz | `0b4e36affa68dcfe85fee4575e1760060fbf5d47b1794d63f9509c1a5dcc34ae` |
| linux-7.3.10.tar.xz | `42d0e97a7573f377b98f372b69a71c4e7551c9694937917134f076d4961030a1` |
| linux-7.3.11.tar.xz (current kernel) | `8113b22d40f3b971283e134e5c666b3ad7f3874d9c1e9bbc0356ca3ff6cfc65e` |

Linux 7.3.11 retains these configuration choices. Airoha ARM64 selects the OpenWrt
`MTD_OWRT_VIRT_CONCAT` driver for its existing `mtd-concat` device trees,
while the separate native `MTD_VIRT_CONCAT` driver stays disabled.

Sources are the [official release archives](https://www.kernel.org/pub/linux/kernel/),
the upstream Kconfig files linked below, and kernel documentation. Release
indexes were used to locate the upstream changes; the pinned source determines
the actual configuration and runtime defaults.

## Selected defaults

| Area | Filogic / AX3000T / TR3000 | MT76x8 / TR1200 | Reason |
| --- | --- | --- | --- |
| Preemption | **Lazy**, explicitly selected | **Voluntary**, explicitly selected | Match the choices supported by Linux 7.3 on each architecture. |
| Cache-aware scheduling | **Enabled** | Unavailable without SMP | Follow the upstream SMP default; no scheduler daemon required. |
| Multi-generation LRU | Retain enabled | Retain enabled | Keep the memory-reclaim improvements supplied by the newer kernel. |
| Default queue discipline | Retain FQ-CoDel | Retain FQ-CoDel | General default without inventing WAN bandwidth or shaping parameters. |
| TCP congestion control | Retain CUBIC | Retain CUBIC | Applies to router TCP sockets; changing this does not change clients' forwarded TCP congestion control. |
| MediaTek Wi-Fi acceleration | Retain mt76; WED is opt-in on AX3000T and enabled by default on the other listed Filogic devices | Retain device-specific mt76 drivers | AX3000T bypasses the suspect WED transmit path during AP startup; profiles select their applicable driver and firmware. |
| Partitioned kmalloc caches | Explicitly disabled | Explicitly disabled | Avoid the additional cache copies and memory overhead in the default router image. |
| New MT7628 DSA driver | Disabled | Explicitly disabled | The TR1200 device tree and network setup still use the existing swconfig driver. A DSA conversion requires a separate board migration. |

Linux 7.3 limits `PREEMPT_NONE` to `ARCH_NO_PREEMPT`, and voluntary preemption
to architectures without lazy preemption. ARM64 selects
`ARCH_HAS_PREEMPT_LAZY`; MIPS does not select either of those architecture
flags. The previous build menu requested `PREEMPT_NONE` for both, so it could
disagree with the resolved kernel. The menu now selects lazy on ARM64 and
voluntary on MIPS, and migrates an old preset when `make defconfig` runs.
Explicit full-preemption selections remain possible.

Airoha AN7581 and AN7583 use the same ARM64 lazy-preemption and cache-aware
scheduler defaults. ARM32 EN7523 uses voluntary preemption. The integrated
PON drivers and device-specific hardware selections are retained; the Airoha
port is described in [the compatibility report](KERNEL-7.3-PACKAGES.md#airoha-linux-73-port).
Linux 6.18 targets keep their previous choices. See the upstream
[preemption definitions](https://github.com/torvalds/linux/blob/v7.3/kernel/Kconfig.preempt)
and [architecture definitions](https://github.com/torvalds/linux/tree/v7.3/arch).

`SCHED_CACHE` follows Linux's default on SMP systems. It tries to keep tasks
sharing a process within one last-level-cache domain. The MT7981 cores already
share a cache domain, so this selection does not imply a measured speedup on
these boards. See [the scheduler option](https://github.com/torvalds/linux/blob/v7.3/init/Kconfig).
MGLRU remains enabled as recommended by its
[upstream configuration instructions](https://docs.kernel.org/admin-guide/mm/multigen_lru.html).

The old, removed `RANDOM_KMALLOC_CACHES` entry is replaced with an explicit
`KMALLOC_PARTITION_CACHES=n`. Existing slab freelist hardening, randomization,
separate user-controlled buckets, fortified copies and hardened usercopy stay
enabled. The newer partitioning can create 16 cache copies, and its typed mode
requires Clang allocation tokens. See [the allocator choices](https://github.com/torvalds/linux/blob/v7.3/mm/Kconfig).

## Explicit 7.3.4 hardware choices

The source now supplies explicit answers for 36 additional kernel options
that otherwise appeared during configuration. The applicable Cortex-A53
errata workarounds remain enabled. The SI L1 CMO workaround
`ARM64_ERRATUM_4311569` retains the upstream enabled default; HiSilicon,
NVIDIA Olympus and Renesas-specific workarounds are disabled for this target.
Linux applies applicable CPU workarounds through runtime detection, as
described in the [ARM64 errata documentation](https://docs.kernel.org/arch/arm64/silicon-errata.html).

| Setting group | Default | Reason |
| --- | --- | --- |
| ARM64 MPAM, ARMv9.6 LSUI, cache maintenance for memory hotplug | Disabled | These are not required by the supported Cortex-A53 router profiles. |
| MT6858, MT6878 and MT6893 pin controllers | Disabled | These are smartphone SoCs. Keep the MT7981/MT7986/MT7987/MT7988 controllers and remove the unused Paris controller selection. |
| MediaTek GPU power domains and GPUEB mailbox | Disabled | The router profiles do not use the MT8196/MT6991 GPU subsystem. |
| ADSP, CMDQ, VCP and other new mailbox drivers | Disabled | No supported router device tree requires these drivers. |
| Watchdog dump governor | Disabled | Preserve the existing panic pretimeout governor and recovery policy. |
| `SWIOTLB_DEFAULT_SIZE_MB` | 64 | Preserve the kernel default. A smaller pool needs device-specific DMA testing; this option alone does not prove how much memory a board allocates. |
| New AMD sensor, DAPU/retimer PHY, QEMU reset, M.2/WCN sequencing, battery/PMIC/regulator and LED-controller drivers | Disabled | The supported boards do not require this hardware. |

The SWIOTLB setting is the default bounce-buffer pool size, not a throughput
tuning knob. DMA bounce buffering depends on the device's addressing and
mapping constraints; see the [SWIOTLB documentation](https://docs.kernel.org/core-api/swiotlb.html).
The new option declarations were resolved with Linux 7.3.4's native Kconfig
tool and explicit parent capabilities. No unanswered options remained in
those reviewed declarations; that focused check is not a complete firmware
build.

The Linux-hosted configuration check also identified the new Black Sesame
and Microchip architecture menus and the MediaTek Fast Ethernet PHY driver.
The unrelated architecture menus are explicitly disabled. MT76x8 retains its
existing `rt5350-eth`/`rt3050-esw` device-tree and swconfig path, with the new
PHY driver disabled as before. Stack-frame warnings continue to use the
normal `KERNEL_FRAME_WARN` build-menu setting (2048 bytes for ARM64 and 1024
bytes for this MIPS target).

## Other feature decisions

| New or substantially extended feature family | Default decision |
| --- | --- |
| Accurate ECN | Keep the reviewed 7.3 setting `tcp_ecn=2` and its fallback. Its local TCP code supports AccECN, but requesting it globally is a separate network policy. The exact source still initializes mode 2, irrespective of earlier release summaries. |
| BIG TCP for UDP tunnels, GRO/GSO improvements, network queue leasing | Inherit networking code improvements; keep normal MTU and queue sizes. No tunnel, oversized aggregation or leased queue is created by default. |
| Netfilter flowtables and MediaTek offload | Retain the existing firewall package and device policy. Kernel flowtable availability and firewall rule selection are separate settings. |
| BPF scheduler and cgroup sub-schedulers | Keep `SCHED_CLASS_EXT` unselected. These require an actual BPF scheduler and additional configuration; no such service is supplied by these profiles. |
| BPF-backed binfmt handlers, io_uring BPF, tracing and new BPF helpers | Do not add interpreters, BPF programs, profiling or BTF packages. Internal dependency symbols may still be selected by Kconfig. Existing applications can opt into the applicable interfaces. |
| io_uring filters, FUSE buffer pools and zero-copy | Keep the existing io_uring build policy. Do not install a FUSE server or filesystem module solely for these additions. |
| Swap-table and memory-reclaim improvements | Inherit the implementation where swap/reclaim is built. Preserve the small-flash target's swap policy; do not create swap on router flash. |
| userfaultfd working-set tracking, KSM, DAMON, huge pages and NUMA | Keep workload-specific parent features unselected. These profiles have no VM memory manager or tiered-memory service. Internal architecture capability symbols remain kernel-managed. |
| rseq slice extension | Leave its parent `RSEQ` unselected; enabling an application interface without a consumer provides no default routing benefit. |
| failfs, fchroot, nullfs, namespace/pidfd/openat extensions | Inherit available core APIs. Keep the existing application sandbox policy; do not change service filesystem roots automatically. |
| NTFS replacement, Btrfs/Ext4/XFS changes, new filesystem error reporting | Preserve SquashFS/overlay and device-specific writable flash support. Optional disk filesystems remain package choices. |
| SMB Time Machine, replay and encryption extensions | No SMB server is installed by these changes. Enable only with a configured storage/server use case. |
| Live Update Orchestrator, kexec handover and virtual-machine changes | Keep optional parent subsystems unselected; router sysupgrade remains the update mechanism. |
| LSM audit/logging changes, new crypto libraries and ML-DSA | Retain existing security and crypto package selections. Internal crypto dependencies resolve normally; no new LSM policy or certificate infrastructure is provisioned. |
| New Ethernet, PHY, DSA, Wi-Fi and other peripheral drivers | Select through the existing board and package definitions. Leave unrelated hardware opt-in; new upstream in-kernel mt76 drivers do not replace the separately pinned mt76 package. |
| GPU/VRAM, display, audio, x86 FRED, server accelerators, USB4 and other SoCs | No additional packages or drivers selected for these routers. |
| New KUnit, fault-injection, coverage, tracing and sample options | Keep production defaults and opt-in diagnostics. No test workload or sample driver is added to firmware. |

The [IP sysctl documentation](https://docs.kernel.org/networking/ip-sysctl.html)
describes ECN negotiation and fallback. The authoritative mode for this build
is `net/ipv4/tcp_ipv4.c` in the pinned archive. The
[flowtable documentation](https://docs.kernel.org/networking/nf_flowtable.html)
explains the firewall fast path; the
[sched_ext documentation](https://docs.kernel.org/7.3/scheduler/sched-ext.html)
explains the scheduler's userspace requirements. New filesystem sandbox
interfaces are described in the [failfs documentation](https://docs.kernel.org/filesystems/failfs.html).

## Validation and limits

The regression tests resolve the actual build-menu Kconfig using its native
`conf` program. They cover both architectures, old-preset migration, explicit
user overrides, and unchanged Linux 6.18 defaults. A separate local check used
Linux 7.3.4's own `conf` and actual preemption/scheduler Kconfig definitions,
with the merged generic/target settings and exported build-menu values. It
resolved lazy preemption plus `SCHED_CACHE=y` for Filogic and voluntary
preemption for MT76x8.

The local Python 3.12 suite completed with 109 passing tests and 15 skipped
platform/tool-dependent tests. Device Build source checks passed for all six
profiles.

The manual **Linux 7.3 compile checks** workflow applies the same overlays and
ordered patch stacks for Filogic, MT76x8 and the three Airoha subtargets, resolves
each target fragment with a Linux-hosted cross compiler, and builds the kernel,
in-tree modules, pinned mt76/mac80211 stack and the optional modules described
in [the compatibility report](KERNEL-7.3-PACKAGES.md). ARM64 Airoha also builds
the PON frontend and XPON modules. Artifacts include the resolved kernel
configuration, newly discovered options and build logs. The **Device Build**
workflow builds complete MediaTek firmware. **Compile Airoha kernels** builds
the OpenWrt cross toolchains, kernel and PON packages for AN7581 and AN7583,
plus the AN7581 tcboot images.

These checks validate configuration selection. They are not a full firmware
compile or a hardware latency/throughput benchmark. After updating an existing
build tree, run `make defconfig` before rebuilding so the build-menu choice is
updated as well as the target kernel fragment.
