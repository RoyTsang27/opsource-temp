# Integrated PON packages

These are maintained copies of the two pbs05 PON repositories, at the commits
recorded in `upstream.json`, with the PonWrt integration fixes. Original licenses, source
headers, firmware, documentation and Cargo lockfiles are retained.

The package sources live here, rather than in external feeds. Feed updates
cannot replace the audited copies. The AN7581 and AN7583 **with PON** profiles
select the frontend core, xPON driver, board-specific optical frontend, control
utility, protocol daemon, diagnostic tools and both LuCI apps by default. The
**without PON** choices omit that stack.
Packet capture and IPTV configuration remain disabled until the administrator
enables them. EN7523 does not support these drivers.

When updating, compare both upstream trees against `upstream.json`, preserve
local security changes, update the recorded commits and package releases, and
validate both AN7581 and AN7583 builds. Never add
these repositories back as feeds alongside these built-in packages.

The build uses `feeds.conf.default` unless a local `feeds.conf` is present.
If an existing checkout used external PON feeds, remove those entries from
the local file and run `./scripts/feeds uninstall -a` before updating and
installing the feeds again.
