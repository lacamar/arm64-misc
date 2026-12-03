#!/bin/sh
set -eu
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
sed -e 's/^Version:\([ \t]*\).*/Version:\14.29.0/' -e 's/^Release:\([ \t]*\)[0-9]*/Release:\13/' "$here/ledger-live.spec" > "$work/t.spec"
out=$("$here/ledger-live.update" "$work/t.spec")
tag=${out#UPDATE tag }
[ "$out" = "UPDATE tag $tag" ]
git ls-remote --exit-code --tags https://github.com/LedgerHQ/ledger-live "refs/tags/@ledgerhq/live-desktop@$tag" >/dev/null
grep -q "^Version:[ \t]*$tag\$" "$work/t.spec"
grep -q '^Release:[ \t]*1%' "$work/t.spec"
grep -q "^- Update to $tag\$" "$work/t.spec"
[ "$("$here/ledger-live.update" "$work/t.spec")" = NOUPDATE ]
[ "$("$here/ledger-live.update" "$here/ledger-live.spec")" = NOUPDATE ]
echo ok
