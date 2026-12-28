#!/bin/bash
# Run on a fresh, pinned ZWRT checkout, before feeds install.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
src=$(realpath "$1")
test -f "$src/include/package.mk"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
download() {
    curl --proto '=https' --proto-redir '=https' --fail --location --silent --show-error \
        --retry 3 --retry-all-errors --connect-timeout 15 --max-time 240 "$1" -o "$2"
}
download https://github.com/EasyTier/EasyTier/releases/download/v2.6.4/easytier-linux-aarch64-v2.6.4.zip easytier-linux-aarch64-v2.6.4.zip
download https://codeload.github.com/EasyTier/luci-app-easytier/tar.gz/refs/tags/v2.6.4 luci.tar.gz
download https://github.com/MetaCubeX/mihomo/releases/download/v1.19.36/mihomo-linux-arm64-v1.19.36.gz mihomo-linux-arm64-v1.19.36.gz
download https://github.com/v62p7w24s9-pixel/mihomo-zte/releases/download/v1.19.34-zxsec.5/mihomo-linux-arm64-v1.19.34-zxsec.5.gz mihomo-linux-arm64-v1.19.34-zxsec.5.gz
sha256sum -c "$here/sources.sha256"
pkg="$src/package/travel"
mkdir -p "$pkg"
tar xzf luci.tar.gz luci-app-easytier-2.6.4/luci-app-easytier
cp -a luci-app-easytier-2.6.4/luci-app-easytier "$pkg/"
cp -r "$here/packages/." "$pkg/"
mkdir -p "$pkg"/{easytier-noweb,mihomo,mihomo-zte}/bin
unzip -jo easytier-linux-aarch64-v2.6.4.zip '*easytier-core' '*easytier-cli' -d "$pkg/easytier-noweb/bin/"
gzip -dc mihomo-linux-arm64-v1.19.36.gz >"$pkg/mihomo/bin/mihomo"
gzip -dc mihomo-linux-arm64-v1.19.34-zxsec.5.gz >"$pkg/mihomo-zte/bin/mihomo-zte"
chmod 755 "$pkg"/{easytier-noweb,mihomo,mihomo-zte}/bin/*
mkdir -p "$src/files/lib/wifi"
cp -r "$here/overlay/." "$src/files/"
chmod 755 "$src"/files/usr/sbin/travel-* "$src/files/etc/uci-defaults/zz-g7615-travel"
# Preserve the pinned upstream implementation and change only default AP state.
wifi="$src/package/network/config/wifi-scripts/files/lib/wifi/mac80211.uc"
test "$(grep -Fc "set \${si}.disabled='0'" "$wifi")" = 1
sed "s/^set [$]{si}\.disabled='0'$/set \${si}.disabled='1'/" "$wifi" >"$src/files/lib/wifi/mac80211.uc"
grep -Fxq "set \${si}.disabled='1'" "$src/files/lib/wifi/mac80211.uc"
