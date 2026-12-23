KERN_PROTECTOR_VERSION = 2.0
KERN_PROTECTOR_SITE = $(BR2_EXTERNAL_KERN_PATH)/../sources/protector
KERN_PROTECTOR_SITE_METHOD = local
KERN_PROTECTOR_LICENSE = AGPL-3.0

define KERN_PROTECTOR_BUILD_CMDS
	$(TARGET_CC) $(TARGET_CFLAGS) -O2 -fstack-protector-strong \
		$(@D)/protector_v2.c -o $(@D)/protector_v2
endef

define KERN_PROTECTOR_INSTALL_TARGET_CMDS
	mkdir -p $(TARGET_DIR)/opt/kern
	$(INSTALL) -D -m 0755 $(@D)/protector_v2 $(TARGET_DIR)/opt/kern/protector_v2
endef

$(eval $(generic-package))
