#!/bin/sh
set -eu
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed -e 's/^%global ec_commit .*/%global ec_commit 6dad3a43e5a56225c64c945f1d3bdf6229f82e25/' "$here/element-desktop.spec" > "$work/t.spec"
"$here/element-desktop.update" "$work/t.spec" | grep -q '^UPDATE '
version=$(sed -n 's/^Version:[ \t]*//p' "$work/t.spec")
ec=$(awk '$1=="%global" && $2=="ec_commit" {print $3}' "$work/t.spec")
component=$(curl -fsSL "https://raw.githubusercontent.com/element-hq/element-web/v$version/apps/web/package.json" | node -e 'process.stdout.write(JSON.parse(require("fs").readFileSync(0))["dependencies"]["@element-hq/element-call-component"])')
expected=$(curl -fsSL "https://registry.npmjs.org/@element-hq/element-call-component/$component" | node -e 'process.stdout.write(JSON.parse(require("fs").readFileSync(0)).gitHead)')
[ "$ec" = "$expected" ]
grep -q "^- Pin ec to element-call-component $component\$" "$work/t.spec"
[ "$("$here/element-desktop.update" "$work/t.spec")" = NOUPDATE ]
echo ok
