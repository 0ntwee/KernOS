KERN_CORE_VERSION = 1.0
KERN_CORE_SITE = $(BR2_EXTERNAL_KERN_PATH)/../sources/kern_core
KERN_CORE_SITE_METHOD = local
KERN_CORE_LICENSE = AGPL-3.0

define KERN_CORE_INSTALL_TARGET_CMDS
	# Python-сервисы
	mkdir -p $(TARGET_DIR)/opt/kern/core
	cp $(@D)/*.py $(TARGET_DIR)/opt/kern/core/
	chmod +x $(TARGET_DIR)/opt/kern/core/*.py

	# Init-скрипты
	$(INSTALL) -D -m 0755 $(BR2_EXTERNAL_KERN_PATH)/package/kern-core/S40overlay \
		$(TARGET_DIR)/etc/init.d/S40overlay
	$(INSTALL) -D -m 0755 $(BR2_EXTERNAL_KERN_PATH)/package/kern-core/S50kern-core \
		$(TARGET_DIR)/etc/init.d/S50kern-core
	$(INSTALL) -D -m 0755 $(BR2_EXTERNAL_KERN_PATH)/package/kern-core/S99vmware \
		$(TARGET_DIR)/etc/init.d/S99vmware
endef

$(eval $(generic-package))
