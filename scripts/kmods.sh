#!/usr/bin/env bash
# Run from the workflow workspace after the firmware has been verified.
set -euo pipefail
cd zwrt
target=bin/targets/zte/zx279133
feed="kmods-$PROFILE-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
roots=(build_dir/target-*/root-zte)
[[ ${#roots[@]} == 1 ]]
root=${roots[0]}
cmp files/etc/apk/repositories.d/zwrt-kmods.list "$root/etc/apk/repositories.d/zwrt-kmods.list"
cmp public-key.pem "$root/etc/apk/keys/public-key.pem"
kernel=$(awk '$1 == "kernel" { print $3 }' "$target"/*-"$PROFILE".manifest)
[[ -n "$kernel" && -s "$target/packages/kernel-$kernel.apk" ]]
index="$PWD/$target/packages/packages.adb"
apk=(staging_dir/host/bin/apk --keys-dir "$PWD/$root/etc/apk/keys")
"${apk[@]}" verify "$index"
# Exercise the signed index with the same client and architecture as the image.
mkdir -p ../apk-check
"${apk[@]}" --arch "$(cat "$root/etc/apk/arch")" --no-cache \
  --repositories-file /dev/null -X "file://$index" fetch -o ../apk-check kmod-tun
cmp ../apk-check/kmod-tun-*.apk "$target"/packages/kmod-tun-*.apk
count=$(find "$target/packages" -name 'kmod-*.apk' -type f | wc -l)
if [[ "$ALL_KMODS" == true && "$count" -lt 200 ]]; then
  echo "::error::Expected a full module repository, found only $count kmods"
  exit 1
fi
echo "$PROFILE · kernel $kernel · $count kmods" | tee -a "$GITHUB_STEP_SUMMARY"
# Ship the original signed index with exactly the APKs it references.
(
  cd "$target"
  tar -cf - packages/packages.adb packages/*.apk
) | zstd -T0 -6 -o "../out/$feed.tar.zst"
