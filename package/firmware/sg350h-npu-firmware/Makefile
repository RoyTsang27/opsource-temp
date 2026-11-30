# SPDX-License-Identifier: GPL-2.0-only

include $(TOPDIR)/rules.mk

PKG_NAME:=sg350h-npu-firmware
PKG_VERSION:=1.0.0
PKG_RELEASE:=1
PKG_FILE_DEPENDS:=$(CURDIR)/files/mcode_intel.bin

include $(INCLUDE_DIR)/package.mk

SG350H_NPU_FIRMWARE:=$(CURDIR)/files/mcode_intel.bin
SG350H_NPU_SHA256:=056da8ecb66d8aa13248eb974a87b81ad97d96507fc5c526edbe2b98cc992b40

define Package/sg350h-npu-firmware
  SECTION:=firmware
  CATEGORY:=Firmware
  TITLE:=STAR SG350H ZX279133 packet processor firmware
  DEPENDS:=@TARGET_zte_zx279133
  PKGARCH:=all
endef

define Package/sg350h-npu-firmware/description
  Supply the SG350H PPU image to source-built ZX279133 drivers using
  request_firmware("zte/zx279133/mcode_intel.bin", ...).
endef

define Build/Compile
endef

define Package/sg350h-npu-firmware/install
	test "$$$$($(MKHASH) sha256 "$(SG350H_NPU_FIRMWARE)")" = "$(SG350H_NPU_SHA256)"
	$(INSTALL_DIR) $(1)/lib/firmware/zte/zx279133
	$(INSTALL_DATA) $(SG350H_NPU_FIRMWARE) $(1)/lib/firmware/zte/zx279133/mcode_intel.bin
endef

$(eval $(call BuildPackage,sg350h-npu-firmware))
