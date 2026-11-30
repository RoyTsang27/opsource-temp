# SPDX-License-Identifier: GPL-2.0-only

PYTHON3 ?= python3
OUTPUT ?= bin/targets/zte/zx279133/star_sg350h-npu-donor-initramfs.itb

.PHONY: sg350h-npu-initramfs
sg350h-npu-initramfs:
	@test -n "$(DONOR)" || { printf '%s\n' 'Set DONOR to the SG350H 1.0.0 ZIP or initramfs ITB.' >&2; exit 2; }
	$(PYTHON3) scripts/sg350h-npu-initramfs.py --donor "$(DONOR)" --output "$(OUTPUT)" $(if $(OVERLAY),--overlay "$(OVERLAY)")
