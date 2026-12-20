#!/usr/bin/env bash
set -euo pipefail
version=$(rpmspec -q --srpm --qf '%{version}' "$1")
pnpm_version=$(awk '$1=="%global" && $2=="pnpm_version" {print $3}' "$1")
ec_commit=$(awk '$1=="%global" && $2=="ec_commit" {print $3}' "$1")
src=$2
cache=${XDG_CACHE_HOME:-$HOME/.cache}/mx-rpm-tarballer/element-desktop
work=$cache/$version-$ec_commit
export pnpm_config_pm_on_fail=ignore
export npm_config_fetch_timeout=600000 npm_config_fetch_retries=5
mkdir -p "$work"; cd "$work"
rm -rf package element-web-* element-call-*
tar xzf "$src/pnpm-$pnpm_version.tgz"
tar xzf "$src/element-desktop-$version.tar.gz"
tar xzf "$src/element-call-$ec_commit.tar.gz"
sed -i "s/\"packageManager\": \"pnpm@[^\"]*\"/\"packageManager\": \"pnpm@$pnpm_version\"/" "element-call-$ec_commit/package.json"
for d in "element-web-$version" "element-call-$ec_commit"; do printf "minimumReleaseAge: 0\nfetchTimeout: 600000\nfetchRetries: 5\n" >> "$d/pnpm-workspace.yaml"; done
pnpm=(node "$work/package/bin/pnpm.mjs")
(cd "element-web-$version" && "${pnpm[@]}" install --frozen-lockfile --ignore-scripts --store-dir "$work/pnpm-store")
(cd "element-call-$ec_commit" && "${pnpm[@]}" install --frozen-lockfile --ignore-scripts --store-dir "$work/pnpm-store")
tar -C "$work" -cf - pnpm-store | zstd -T0 -10 -o "$src/element-desktop-$version-ec${ec_commit:0:8}-pnpm-store.tar.zst" -f
rm -rf "$cache"
