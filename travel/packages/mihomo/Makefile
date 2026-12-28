include $(TOPDIR)/rules.mk
PKG_NAME:=mihomo
PKG_VERSION:=1.19.36
PKG_RELEASE:=1
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
include $(INCLUDE_DIR)/package.mk
RSTRIP:=:
define Package/$(PKG_NAME)
  SECTION:=net
  CATEGORY:=Network
  TITLE:=mihomo (verified upstream aarch64 binary)
  DEPENDS:=@aarch64 +kmod-tun
endef
define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef
define Build/Compile
endef
define Package/$(PKG_NAME)/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) ./bin/mihomo $(1)/usr/bin/mihomo
	$(INSTALL_DIR) $(1)/etc/openclash/core
	$(LN) ../../../usr/bin/mihomo $(1)/etc/openclash/core/clash_meta
endef
$(eval $(call BuildPackage,$(PKG_NAME)))
