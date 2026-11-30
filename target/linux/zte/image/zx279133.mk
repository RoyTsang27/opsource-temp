# SPDX-License-Identifier: GPL-2.0-only

define Device/skyworth_sk-d840n
  DEVICE_VENDOR := Skyworth
  DEVICE_MODEL := SK-D840N
  DEVICE_DTS := zx279133-sk-d840n
  DEVICE_DTS_DIR := $(DTS_DIR)/zte
  DEVICE_PACKAGES := sk-layout-check
  SUPPORTED_DEVICES := skyworth,sk-d840n
  KERNEL_NAME := Image
  KERNEL_SUFFIX := .uImage
  KERNEL_SIZE := 8192k
  KERNEL_DEPENDS := $$(KDIR)/image-zx279133-sk-d840n.dtb
  KERNEL := kernel-bin | skd840n-gzip | uImage gzip
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  IMAGE_SIZE := 246784k
  FILESYSTEMS := jffs2-128k
  IMAGES := rootfs.jffs2 sysupgrade.bin
  IMAGE/rootfs.jffs2 := append-rootfs | check-size
  IMAGE/sysupgrade.bin := sysupgrade-tar dtb=$$(KDIR)/image-zx279133-sk-d840n.dtb | append-metadata
endef
TARGET_DEVICES += skyworth_sk-d840n

# The donor FIT contains a gzip CPIO ramdisk supplied separately by OpenWrt.
define Build/sg350h-initramfs-check
	test "$(CONFIG_TARGET_ROOTFS_INITRAMFS_SEPARATE):$(CONFIG_TARGET_INITRAMFS_COMPRESSION_GZIP):$(CONFIG_TARGET_ROOTFS_TARGZ)" = "y:y:" || { \
		echo "STAR SG350H requires a separate gzip initramfs with the rootfs tarball disabled" >&2; \
		exit 1; \
	}
endef

define Device/star_sg350h
  DEVICE_VENDOR := STAR
  DEVICE_MODEL := SG350H
  DEVICE_DESCRIPTION := RAM boot image for serial bring-up. Select the single-device profile.
  DEFAULT := n
  DEVICE_DTS := zx279133-star-sg350h
  DEVICE_DTS_DIR := $(TOPDIR)/target/linux/zte/dts
  DEVICE_DTS_CONFIG := conf@00080002
  SUPPORTED_DEVICES := star,sg350h
  DEVICE_PACKAGES := sg350h-npu-firmware kmod-gpio-button-hotplug \
    kmod-phy-maxlinear kmod-usb-storage kmod-usb-storage-uas \
    block-mount kmod-loop kmod-fs-ext4 kmod-fs-vfat
  KERNEL_NAME := Image
  KERNEL_LOADADDR := 0x80200000
  KERNEL_ENTRY := 0x80200000
  KERNEL_DEPENDS := $$(KDIR)/image-zx279133-star-sg350h.dtb
  KERNEL_INITRAMFS = $$(if $$(CONFIG_ZTE_SG350H_INITRAMFS),sg350h-initramfs-check | kernel-bin | gzip | \
    fit gzip $$(KDIR)/image-zx279133-star-sg350h.dtb with-initrd)
  KERNEL_INITRAMFS_SUFFIX := .itb
endef
TARGET_DEVICES += star_sg350h
