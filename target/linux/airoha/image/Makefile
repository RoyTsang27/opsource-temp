include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/image.mk

AIROHA_USB_STORAGE_PACKAGES := \
  block-mount kmod-usb-storage kmod-usb-storage-uas \
  kmod-fs-ext4 kmod-fs-vfat kmod-fs-exfat

# Optical frontends are chosen separately for each board.
AIROHA_PON_PACKAGES := kmod-airoha-pon-frontend kmod-airoha-xpon \
  airoha-ponctl airoha-pond airoha-pon-debug luci-app-pon luci-app-iptv

# Both profiles share the flash layout, DTB and sysupgrade board identity.
define AirohaNoPonDevice
  define Device/$(1)-no-pon
    SUPPORTED_DEVICES := $(subst _,$(comma),$(1))
    $$(call Device/$(1)-board)
    DEVICE_VARIANT += (without PON)
    DEVICE_PACKAGES += luci-ssl-openssl
    BOARD_NAME := $(1)
  endef
  TARGET_DEVICES += $(1)-no-pon
endef

define AirohaPonDevice
  define Device/$(1)
    $$(call Device/$(1)-board)
    DEVICE_VARIANT += (with PON)
    DEVICE_PACKAGES += luci-ssl-openssl $$(AIROHA_PON_PACKAGES) $(2)
  endef
  TARGET_DEVICES += $(1)
  $(call AirohaNoPonDevice,$(1))
endef

loadaddr-$(CONFIG_TARGET_airoha_an7581) := 0x80200000
loadaddr-$(CONFIG_TARGET_airoha_an7583) := 0x80200000
loadaddr-$(CONFIG_TARGET_airoha_en7523) := 0x80200000

# default all platform image(fit) build
define Device/Default
  PROFILES = Default $$(DEVICE_NAME)
  KERNEL_NAME := Image
  KERNEL = kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb
  KERNEL_INITRAMFS = kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb
  KERNEL_LOADADDR = $(loadaddr-y)
  FILESYSTEMS := squashfs
  DEVICE_DTS = $$(SOC)-$(lastword $(subst _, ,$(1)))
  DEVICE_DTS_DIR := ../dts
  IMAGES := sysupgrade.bin
  IMAGE/sysupgrade.bin := append-kernel | pad-to 128k | append-rootfs | \
	pad-rootfs | append-metadata
endef

include $(SUBTARGET).mk

define Image/Build
	$(call Image/Build/$(1),$(1))
endef

$(eval $(call BuildImage))
