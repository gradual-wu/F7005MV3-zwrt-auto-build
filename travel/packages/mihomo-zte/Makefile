include $(TOPDIR)/rules.mk
PKG_NAME:=mihomo-zte
PKG_VERSION:=1.19.34_p5
PKG_RELEASE:=1
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
include $(INCLUDE_DIR)/package.mk
RSTRIP:=:
define Package/$(PKG_NAME)
  SECTION:=net
  CATEGORY:=Network
  TITLE:=mihomo-zte (verified upstream aarch64 binary)
  DEPENDS:=@aarch64 +kmod-tun
endef
define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef
define Build/Compile
endef
define Package/$(PKG_NAME)/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) ./bin/mihomo-zte $(1)/usr/bin/mihomo-zte
	$(INSTALL_DIR) $(1)/etc/prism/core
	$(LN) ../../../usr/bin/mihomo-zte $(1)/etc/prism/core/mihomo
endef
$(eval $(call BuildPackage,$(PKG_NAME)))
