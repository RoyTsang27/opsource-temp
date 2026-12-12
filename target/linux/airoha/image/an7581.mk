define Build/an7581-emmc-bl2-bl31-uboot
  head -c $$((0x800)) /dev/zero > $@
  cat $(STAGING_DIR_IMAGE)/an7581_$1-bl2.fip >> $@
  dd if=$(STAGING_DIR_IMAGE)/an7581_$1-bl31-u-boot.fip of=$@ bs=1 seek=$$((0x20000)) conv=notrunc
endef

define Build/an7581-preloader
  $(STAGING_DIR_HOST)/bin/fiptool create \
		--tb-fw $(STAGING_DIR_IMAGE)/an7581-bl2.bin \
		$@
endef

define Build/an7581-bl31-uboot
  $(STAGING_DIR_HOST)/bin/fiptool create \
		--soc-fw $(STAGING_DIR_IMAGE)/an7581-bl31.lzma \
		--nt-fw $(STAGING_DIR_IMAGE)/an7581_$1-u-boot.lzma \
		$@
endef

define Build/an7581-chainloader
  $(INSTALL_DIR) $(KDIR)/chainload-fit-$(notdir $@)
  @if [ -f "$(STAGING_DIR_IMAGE)/an7581_$1-u-boot.lzma" ]; then \
    KERNEL="$(STAGING_DIR_IMAGE)/an7581_$1-u-boot.lzma"; \
    COMP="lzma"; \
  else \
    KERNEL="$(STAGING_DIR_IMAGE)/an7581_$1-u-boot.bin"; \
    COMP="none"; \
  fi; \
  $(TOPDIR)/scripts/mkits.sh \
    -D $(DEVICE_NAME) \
    -o $(KDIR)/chainload-fit-$(notdir $@)/u-boot.its \
    -k $$KERNEL \
    -C $$COMP \
    -a 0x80200000 -e 0x80200000 \
    -c conf-uboot \
    -A arm64 -v u-boot \
    -d $(STAGING_DIR_IMAGE)/an7581_$1-u-boot.dtb \
    -s 0x82000000
  PATH=$(LINUX_DIR)/scripts/dtc:$(PATH) \
    $(STAGING_DIR_HOST)/bin/mkimage \
    -D "-i $(KDIR)/chainload-fit-$(notdir $@)" \
    -f $(KDIR)/chainload-fit-$(notdir $@)/u-boot.its \
    $(STAGING_DIR_IMAGE)/an7581_$1-chainload-u-boot.itb
  cat $(STAGING_DIR_IMAGE)/an7581_$1-chainload-u-boot.itb >> $@
endef

define Device/FitImageLzma
	KERNEL_SUFFIX := -uImage.itb
	KERNEL = kernel-bin | lzma | fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb
	KERNEL_NAME := Image
endef

define Device/airoha_an7581-evb-multievb
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := Airoha
  DEVICE_MODEL := AN7581 Evaluation Board (Multi-evb)
  DEVICE_PACKAGES := kmod-leds-pwm kmod-pwm-airoha kmod-input-gpio-keys-polled airoha-en7581-npu-firmware \
    kmod-mt7992-firmware airoha-en7581-mt7996-npu-firmware kmod-mt7996-firmware wpad-openssl \
    kmod-sound-soc-an7581-wm8960
  DEVICE_DTS := an7581-evb-multievb
  DEVICE_DTS_OVERLAY := an7581-evb an7581-evb-emmc-eagle an7581-evb-emmc-kite
  IMAGE/sysupgrade.bin := append-kernel | pad-to 128k | append-rootfs | pad-rootfs | append-metadata
  ARTIFACT/preloader.bin := an7581-preloader rfb
  ARTIFACT/bl31-uboot.fip := an7581-bl31-uboot rfb
  ARTIFACTS := preloader.bin bl31-uboot.fip
endef
TARGET_DEVICES += airoha_an7581-evb-multievb

define Device/gemtek_w1700k-ubi
  DEVICE_VENDOR := Gemtek
  DEVICE_MODEL := W1700K
  DEVICE_VARIANT := UBI
  DEVICE_ALT0_VENDOR := CenturyLink
  DEVICE_ALT0_MODEL := W1700K
  DEVICE_ALT0_VARIANT := UBI
  DEVICE_ALT1_VENDOR := Lumen
  DEVICE_ALT1_MODEL := W1700K
  DEVICE_ALT1_VARIANT := UBI
  DEVICE_ALT2_VENDOR := Quantum Fiber
  DEVICE_ALT2_MODEL := W1700K
  DEVICE_ALT2_VARIANT := UBI
  DEVICE_DTS := an7581-w1700k-ubi
  DEVICE_COMPAT_VERSION := 2.0
  DEVICE_COMPAT_MESSAGE := Partition table has been changed to cooperate \
       with the vendor bootloader with regard to the BMT/BBT partition at \
       the end of flash. A reinstall including corrected chainloader is needed.
  DEVICE_PACKAGES := airoha-en7581-mt7996-npu-firmware fitblk \
		    kmod-hwmon-nct7802 kmod-mt7996-firmware wpad-openssl \
		    rtl826x-firmware rtl8261c-firmware
  UBINIZE_OPTS := -E 5
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | libdeflate-gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | append-metadata
  ARTIFACTS := chainload-uboot.itb
  ARTIFACT/chainload-uboot.itb := an7581-chainloader gemtek_w1700k
  SOC := an7581
endef
TARGET_DEVICES += gemtek_w1700k-ubi

define Device/gemtek_xr1710g-ubi
  DEVICE_VENDOR := Gemtek
  DEVICE_MODEL := XR1710G
  DEVICE_VARIANT := (UBI)
  DEVICE_ALT0_VENDOR := Brightspeed
  DEVICE_ALT0_MODEL := XR1710G
  DEVICE_ALT0_VARIANT := (UBI)
  DEVICE_DTS := an7581-gemtek_xr1710g-ubi
  DEVICE_PACKAGES := airoha-en7581-mt7996-npu-firmware fitblk \
		    kmod-hwmon-nct7802 kmod-mt7996-firmware wpad-basic-mbedtls \
		    rtl826x-firmware
  UBINIZE_OPTS := -E 5
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | libdeflate-gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | append-metadata
  ARTIFACTS := chainload-uboot.itb
  ARTIFACT/chainload-uboot.itb := an7581-chainloader gemtek_xr1710g
  SOC := an7581
endef
TARGET_DEVICES += gemtek_xr1710g-ubi

define Device/nokia_valyrian
  DEVICE_VENDOR := Nokia
  DEVICE_MODEL := Valyrian
  DEVICE_DTS := an7581-nokia-valyrian
  DEVICE_PACKAGES := kmod-spi-gpio kmod-gpio-nxp-74hc164 kmod-leds-gpio \
    kmod-i2c-gpio kmod-iio-richtek-rtq6056 \
    kmod-sfp aeonsemi-as21xxx-firmware \
    kmod-mt7996-firmware airoha-en7581-mt7996-npu-firmware \
    kmod-usb3 automount
  ARTIFACT/preloader.bin := an7581-preloader nokia_valyrian
  ARTIFACT/bl31-uboot.fip := an7581-bl31-uboot nokia_valyrian
  ARTIFACTS := preloader.bin bl31-uboot.fip
endef
TARGET_DEVICES += nokia_valyrian

define Device/nokia_xg-040g-md-common
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := Nokia
  DEVICE_MODEL := XG-040G-MD
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBINIZE_OPTS := -E 5
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
	kmod-phy-airoha-en8811h kmod-regulator-userspace-consumer \
	kmod-usb-ledtrig-usbport kmod-usb3 $(AIROHA_USB_STORAGE_PACKAGES) automount
endef

define Device/nokia_xg-040g-md
  $(call Device/nokia_xg-040g-md-common)
  DEVICE_DTS := an7581-nokia_xg-040g-md
  DEVICE_DTS_CONFIG := config@1
  IMAGE_SIZE := 131968k
  KERNEL_SIZE := 8192k
  IMAGES += factory-kernel.bin factory-rootfs.bin
  IMAGE/factory-kernel.bin := append-kernel
  IMAGE/factory-rootfs.bin := append-ubi | check-size
  IMAGE/sysupgrade.bin := sysupgrade-tar | append-metadata
endef
TARGET_DEVICES += nokia_xg-040g-md

define Build/nokia-tcboot-check-factory
	$(STAGING_DIR_HOST)/bin/python3 $(TOPDIR)/scripts/check-tcboot-image.py $@
endef

define Device/nokia_xg-040g-md-tcboot-board
  $(call Device/nokia_xg-040g-md-common)
  DEVICE_VARIANT := (tcboot)
  DEVICE_DTS := an7581-nokia_xg-040g-md-tcboot
  KERNEL_LOADADDR := 0x80088000
  KERNEL_SIZE := 8192k
  IMAGE_SIZE := 261120k
  KERNEL_IN_UBI := 1
  # U-Boot can relocate the volume table past an EOF marker during attach.
  # Linux would stop scanning at that marker and miss the live table.
  UBINIZE_OPTS := -s 2048
  SUPPORTED_DEVICES := nokia,xg-040g-md-tcboot nokia,xg-140g-tf-tcboot
  IMAGES := factory.bin sysupgrade.bin
  # tcboot Web recovery expects an 8 MiB FIT area before the UBI image.
  IMAGE/factory.bin := append-kernel | pad-to $$$$(KERNEL_SIZE) | append-ubi | check-size | nokia-tcboot-check-factory
  IMAGE/sysupgrade.bin := sysupgrade-tar | append-metadata | check-size
  DEVICE_PACKAGES += ubi-utils
endef

define Device/nokia_xg-040g-md-tcboot
  $(call Device/nokia_xg-040g-md-tcboot-board)
  DEVICE_VARIANT += (with PON)
  DEVICE_PACKAGES += luci-ssl-openssl $(AIROHA_PON_PACKAGES) kmod-airoha-en7572
endef
TARGET_DEVICES += nokia_xg-040g-md-tcboot
$(eval $(call AirohaNoPonDevice,nokia_xg-040g-md-tcboot))

define Device/nokia_xg-140g-tf-tcboot
  $(call Device/nokia_xg-040g-md-tcboot-board)
  DEVICE_MODEL := XG-140G-TF
  DEVICE_DTS := an7581-nokia_xg-140g-tf-tcboot
  DEVICE_PACKAGES := $$(filter-out kmod-regulator-userspace-consumer kmod-usb-ledtrig-usbport kmod-usb3 $(AIROHA_USB_STORAGE_PACKAGES) automount,$$(DEVICE_PACKAGES))
endef
TARGET_DEVICES += nokia_xg-140g-tf-tcboot

define Device/nokia_xg-040g-md-ubi-board
  $(call Device/nokia_xg-040g-md-common)
  DEVICE_VARIANT := (UBI)
  SUPPORTED_DEVICES += nokia,xg-040g-md-ubi-usb-sfp
  DEVICE_DTS := an7581-nokia_xg-040g-md-ubi
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | libdeflate-gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES += fitblk
  ARTIFACT/bl31-uboot.fip := an7581-bl31-uboot nokia_xg-040g-md
  ARTIFACT/preloader.bin := an7581-preloader nokia_xg-040g-md
  ARTIFACTS := bl31-uboot.fip preloader.bin
endef
$(eval $(call AirohaPonDevice,nokia_xg-040g-md-ubi,kmod-airoha-en7572))

define Device/quantum_q1000k-ubi
  DEVICE_VENDOR := Quantum Fiber
  DEVICE_MODEL := Q1000K
  DEVICE_VARIANT := UBI
  DEVICE_ALT0_VENDOR := CenturyLink
  DEVICE_ALT0_MODEL := Q1000K
  DEVICE_ALT0_VARIANT := UBI
  DEVICE_ALT1_VENDOR := Lumen
  DEVICE_ALT1_MODEL := Q1000K
  DEVICE_ALT1_VARIANT := UBI
  DEVICE_DTS := an7581-q1000k
  DEVICE_PACKAGES := fitblk nand-utils rtl826x-firmware
  UBINIZE_OPTS := -E 5
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | libdeflate-gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  # Match the Q1000K HTTP recovery upload buffer (256 MiB).
  IMAGE_SIZE := 262144k
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | \
	append-metadata | check-size
  SOC := an7581
endef
TARGET_DEVICES += quantum_q1000k-ubi

define Device/gemtek_xg2010g-board
  DEVICE_VENDOR := Gemtek
  DEVICE_MODEL := XG2010G
  DEVICE_DTS := an7581-gemtek-xg2010g
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  UBINIZE_OPTS := -E 5
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
	kmod-phy-airoha-en8811h kmod-phy-realtek rtl826x-firmware \
	fitblk nand-utils ubi-utils
endef
$(eval $(call AirohaPonDevice,gemtek_xg2010g,kmod-airoha-en7572))

define Device/fiberhome_an4475-g2-board
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := FiberHome
  DEVICE_MODEL := AN4475-G2
  DEVICE_DTS := an7581-fiberhome-an4475-g2
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
  # MT7990AN uses the mt7990 firmware set (WA/DSP are empty for 7993/799b).
  # Both 2.5G PHY drivers are kept until the combo port copper PHY ID is
  # confirmed on hardware; the DTS currently describes 001c.c849.
  # The board LED expander is a PCA9555 on a bit-banged I2C bus
  # (GPIO28/GPIO29, see the i2c-gpio node in the DTS); without these three
  # modules the bus is described but never registered and the expander
  # LEDs stay dark.
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
	kmod-i2c-gpio kmod-i2c-algo-bit kmod-gpio-pca953x \
	kmod-phy-realtek kmod-phy-motorcomm kmod-usb3 \
	kmod-mt7990-firmware wpad-openssl \
	fitblk nand-utils ubi-utils
endef
$(eval $(call AirohaPonDevice,fiberhome_an4475-g2,kmod-airoha-paged-bosa))

define Device/fiberhome_hg5382a-board
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := FiberHome
  DEVICE_MODEL := HG5382A
  DEVICE_DTS := an7581-fiberhome-hg5382a
  DEVICE_DTS_CONFIG := config@1
  KERNEL_LOADADDR := 0x8c000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
  # The external 2.5G copper port uses MaxLinear GPY211.
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio kmod-phy-maxlinear \
    fitblk nand-utils ubi-utils
endef
$(eval $(call AirohaPonDevice,fiberhome_hg5382a,kmod-airoha-paged-bosa))

define Device/fiberhome_hg5585f-ct-board
  $(call Device/fiberhome_hg5585f-common)
  DEVICE_MODEL := HG5585F
  DEVICE_VARIANT := CT
  DEVICE_DTS := an7581-fiberhome-hg5585f-ct
  DEVICE_PACKAGES += kmod-phy-maxlinear
  SUPPORTED_DEVICES += fiberhome,hg5585f-ct-usb-sfp
  $(call Device/fiberhome_hg5585f-images)
endef
$(eval $(call AirohaPonDevice,fiberhome_hg5585f-ct,kmod-airoha-paged-bosa))

define Device/fiberhome_hg5585f-cu-board
  $(call Device/fiberhome_hg5585f-common)
  DEVICE_MODEL := HG5585F
  DEVICE_VARIANT := CU
  DEVICE_DTS := an7581-fiberhome-hg5585f-cu
  SUPPORTED_DEVICES += fiberhome,hg5585f-cu-usb-sfp
  $(call Device/fiberhome_hg5585f-images)
endef
$(eval $(call AirohaPonDevice,fiberhome_hg5585f-cu,kmod-airoha-paged-bosa))

define Device/fiberhome_hg5585f-ct-usb-sfp-board
  $(call Device/fiberhome_hg5585f-common)
  DEVICE_MODEL := HG5585F
  DEVICE_VARIANT := CT-USB-SFP
  DEVICE_DTS := an7581-fiberhome-hg5585f-ct-usb-sfp
  DEVICE_PACKAGES += kmod-phy-maxlinear
  SUPPORTED_DEVICES += fiberhome,hg5585f-ct
  $(call Device/fiberhome_hg5585f-images)
endef
$(eval $(call AirohaPonDevice,fiberhome_hg5585f-ct-usb-sfp,kmod-airoha-paged-bosa))

define Device/fiberhome_hg5585f-cu-usb-sfp-board
  $(call Device/fiberhome_hg5585f-common)
  DEVICE_MODEL := HG5585F
  DEVICE_VARIANT := CU-USB-SFP
  DEVICE_DTS := an7581-fiberhome-hg5585f-cu-usb-sfp
  SUPPORTED_DEVICES += fiberhome,hg5585f-cu
  $(call Device/fiberhome_hg5585f-images)
endef
$(eval $(call AirohaPonDevice,fiberhome_hg5585f-cu-usb-sfp,kmod-airoha-paged-bosa))

define Device/znxt_zn515xg-d-board
  $(call Device/znxt_zn50xg-d-common)
  DEVICE_MODEL := ZN515XG-D
  DEVICE_DTS := an7581-znxt-zn515xg-d
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
    kmod-usb3 kmod-usb-ledtrig-usbport kmod-phy-airoha-en8811h \
    kmod-mt7915e kmod-mt7916-firmware znxt-zn515-mt7916-eeprom \
    wpad-openssl \
    nand-utils ubi-utils $(AIROHA_USB_STORAGE_PACKAGES)
  DEVICE_PACKAGES += fitblk
endef
$(eval $(call AirohaPonDevice,znxt_zn515xg-d,kmod-airoha-en7572))

define Device/znxt_zn504xg-d-board
  $(call Device/znxt_zn50xg-d-common)
  DEVICE_MODEL := ZN504XG-D
  DEVICE_DTS := an7581-znxt-zn504xg-d
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
    kmod-phy-airoha-en8811h nand-utils ubi-utils
  DEVICE_PACKAGES += fitblk
endef
$(eval $(call AirohaPonDevice,znxt_zn504xg-d,kmod-airoha-en7572))

define Device/unionman_ung00a-board
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := Unionman
  DEVICE_MODEL := UNG00A
  DEVICE_DTS := an7581-unionman-ung00a
  DEVICE_DTS_CONFIG := config@1
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS = kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb = append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
	 kmod-phy-airoha-en8811h fitblk nand-utils ubi-utils
endef
$(eval $(call AirohaPonDevice,unionman_ung00a,kmod-airoha-en7572))

define Device/h3c_hm2004-du-board
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := H3C
  DEVICE_MODEL := HM2004-DU
  DEVICE_DTS := an7581-h3c-hm2004-du
  DEVICE_DTS_CONFIG := config@1
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS = kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb = append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio \
	 kmod-usb3 kmod-usb-ledtrig-usbport \
	 kmod-phy-airoha-en8811h \
	 kmod-mt7915e kmod-mt7916-firmware wpad-openssl \
	 fitblk nand-utils ubi-utils $(AIROHA_USB_STORAGE_PACKAGES)
endef
$(eval $(call AirohaPonDevice,h3c_hm2004-du,kmod-airoha-en7572))

define Device/nokia_xg-040g-md-ubi-usb-sfp-board
  $(call Device/nokia_xg-040g-md-common)
  DEVICE_VARIANT := (UBI-USB-SFP)
  DEVICE_DTS := an7581-nokia_xg-040g-md-ubi-usb-sfp
  SUPPORTED_DEVICES += nokia,xg-040g-md-ubi
  $(call Device/nokia_xg-040g-md-ubi-images)
endef
$(eval $(call AirohaPonDevice,nokia_xg-040g-md-ubi-usb-sfp,kmod-airoha-en7572))

define Device/nokia_xg-040g-tf-ubi-board
  $(call Device/nokia_xg-040g-tf-common)
  DEVICE_VARIANT := (UBI)
  DEVICE_DTS := an7581-nokia_xg-040g-tf-ubi
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(firstword $$(DEVICE_DTS)).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES += fitblk
endef
$(eval $(call AirohaPonDevice,nokia_xg-040g-tf-ubi,kmod-airoha-en7572))

define Device/fiberhome_hg5585f-common
  $(call Device/FitImageLzma)
  DEVICE_VENDOR := FiberHome
  DEVICE_DTS_CONFIG := config@1
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  # PON and MT7916D read per-device calibration from factory UBI NVMEM cells.
  DEVICE_PACKAGES := kmod-gpio-button-hotplug kmod-leds-gpio kmod-usb3 \
	 kmod-mt7915e kmod-mt7916-firmware wpad-openssl \
	 fitblk nand-utils ubi-utils $(AIROHA_USB_STORAGE_PACKAGES)
endef

define Device/fiberhome_hg5585f-images
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
endef

define Device/znxt_zn50xg-d-common
  DEVICE_VENDOR := ZNXT
  DEVICE_VARIANT := (UBI)
  DEVICE_DTS_CONFIG := config-1
  # 0x8a000000 follows NPU/QDMA reserved memory and holds recovery decompression.
  KERNEL_LOADADDR := 0x8a000000
  BLOCKSIZE := 128k
  PAGESIZE := 2048
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS = kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb = append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
endef

define Device/nokia_xg-040g-tf-common
  $(call Device/nokia_xg-040g-md-common)
  DEVICE_MODEL := XG-040G-TF
  DEVICE_PACKAGES += -kmod-regulator-userspace-consumer \
    -kmod-usb-ledtrig-usbport -kmod-usb3 \
    $(addprefix -,$(AIROHA_USB_STORAGE_PACKAGES))
endef

define Device/nokia_xg-040g-md-ubi-images
  UBOOTENV_IN_UBI := 1
  KERNEL_IN_UBI := 1
  KERNEL := kernel-bin | gzip
  KERNEL_INITRAMFS := kernel-bin | lzma | \
	fit lzma $$(KDIR)/image-$$(DEVICE_DTS).dtb with-initrd | pad-to 128k
  KERNEL_INITRAMFS_SUFFIX := -recovery.itb
  IMAGES := sysupgrade.itb
  IMAGE/sysupgrade.itb := append-kernel | \
	fit gzip $$(KDIR)/image-$$(DEVICE_DTS).dtb external-static-with-rootfs | \
	append-metadata
  DEVICE_PACKAGES += fitblk
endef
