#!/bin/bash
# Inspect the target root from the completed travel build before uploading either image.
set -euo pipefail
cd "$1"
roots=(build_dir/target-aarch64*/root-zte)
test "${#roots[@]}" -eq 1
root=${roots[0]}
for tool in travel-wifi travel-proxy travel-home travel-status; do
    test -x "$root/usr/sbin/$tool"
    cmp "files/usr/sbin/$tool" "$root/usr/sbin/$tool"
done
# EasyTier 2.6.4 sets its init script mode on first boot via uci-defaults.
test -s "$root/etc/init.d/easytier"
if [[ ! -x "$root/etc/init.d/easytier" ]]; then
    grep -Fxq 'chmod +x /etc/init.d/easytier' "$root/etc/uci-defaults/luci-easytier"
fi
for app in openclash prism travelmate; do
    test -x "$root/etc/init.d/$app"
done
for bin in mihomo mihomo-zte; do
    test -x "$root/usr/bin/$bin"
    cmp "package/travel/$bin/bin/$bin" "$root/usr/bin/$bin"
done
for tool in easytier-core easytier-cli; do
    cmp "package/travel/easytier-noweb/bin/$tool" "$root/usr/bin/$tool"
done
test "$root/etc/prism/core/mihomo" -ef "$root/usr/bin/mihomo-zte"
test "$root/etc/openclash/core/clash_meta" -ef "$root/usr/bin/mihomo"
cmp files/etc/uci-defaults/zz-g7615-travel "$root/etc/uci-defaults/zz-g7615-travel"
cmp files/lib/wifi/mac80211.uc "$root/lib/wifi/mac80211.uc"
grep -Fxq 'CONFIG_CRYPTO_DEV_ZX279133_IPSEC=y' build_dir/target-aarch64*/linux-*/linux-[0-9]*/.config
echo "Travel services, both independent cores, defaults and SEC driver verified."
