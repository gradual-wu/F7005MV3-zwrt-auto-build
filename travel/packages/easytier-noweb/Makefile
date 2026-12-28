include $(TOPDIR)/rules.mk
PKG_NAME:=easytier-noweb
PKG_VERSION:=2.6.4
PKG_RELEASE:=1
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
include $(INCLUDE_DIR)/package.mk
RSTRIP:=:
define Package/$(PKG_NAME)
  SECTION:=net
  CATEGORY:=Network
  TITLE:=easytier-noweb (verified upstream aarch64 binary)
  DEPENDS:=@aarch64 +kmod-tun
endef
define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
endef
define Build/Compile
endef
define Package/$(PKG_NAME)/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) ./bin/easytier-core $(1)/usr/bin/easytier-core
	$(INSTALL_BIN) ./bin/easytier-cli $(1)/usr/bin/easytier-cli
endef
$(eval $(call BuildPackage,$(PKG_NAME)))
