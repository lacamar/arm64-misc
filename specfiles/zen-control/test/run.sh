#!/bin/sh
# usage: W=<patched zen-control tree> unshare -rmn sh run.sh steps.mjs
set -e
H=$(dirname "$(readlink -f "$0")")
export T=${TMPDIR:-/tmp}/zen-control-test
export XDG_RUNTIME_DIR=$T/run
ip link set lo up
rm -rf $T; mkdir -p $T/run $T/profile $T/policies $T/home $T/extension
cp -r $W/extension/. $T/extension/
sed -i 's/allSites: false/allSites: true/' $T/extension/background.js
node -e 'const f=process.argv[1],fs=require("fs");fs.writeFileSync(f,fs.readFileSync(f,"utf8").replace("    case \"ping\":","    case \"zen_tabs\": return await browser.tabs.query({});\n    case \"zen_folder\": return await browser.zenControl.folder((await resolveTab(args.tabId)).id, \"Claude\").then(() => \"ok\", (e) => String(e));\n    case \"zen_debug\": return await browser.zenControl.send((await resolveTab(args.tabId)).id, 0, args.name, args.data);\n    case \"zen_folders\": return await browser.zenControl.testFolders();\n    case \"zen_win\": return (await browser.windows.create({ url: \"about:blank\", focused: true })).id;\n    case \"zen_focused\": return (await browser.windows.getAll()).filter((w) => w.focused).map((w) => w.id).join();\n    case \"zen_exec\": return (await browser.tabs.executeScript(args.tabId, { code: args.code }))[0];\n    case \"ping\":"))' $T/extension/background.js
sed -i 's/^        async pruneFolders() {/        async testFolders() { return [...Services.wm.getEnumerator("navigator:browser")].flatMap((w) => [...w.document.querySelectorAll("zen-folder")].map((f) => f.label)); },\n&/' $T/extension/privileged/api.js
sed -i 's/{"name": "pruneFolders"/{"name": "testFolders", "type": "function", "async": true, "parameters": []}, &/' $T/extension/privileged/schema.json
cp $W/build-xpi.mjs $T/ && node $T/build-xpi.mjs >/dev/null
printf '{"policies":{"Preferences":{"extensions.experiments.enabled":{"Value":true,"Status":"default"}},"ExtensionSettings":{"zen-control@local":{"installation_mode":"normal_installed","install_url":"file://%s/zen-control.xpi"}}}}' $T > $T/policies/policies.json
mount --bind $T/policies /etc/zen/policies
[ ! -e /usr/lib/systemd/user/zen-control.service ] || mount --bind /dev/null /usr/lib/systemd/user/zen-control.service
cat > $T/profile/user.js <<'P'
user_pref("xpinstall.signatures.required", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("zen.welcome-screen.seen", true);
user_pref("browser.tabs.allow_transparent_browser", true);
P
node $H/pages.mjs > $T/pages.log 2>&1 &
PAGES=$!
env -u DBUS_SESSION_BUS_ADDRESS -u WAYLAND_DISPLAY -u DISPLAY HOME=$T/home XDG_CACHE_HOME=$T/home/.cache MOZ_HEADLESS=1 MOZ_HEADLESS_WIDTH=1280 MOZ_HEADLESS_HEIGHT=800 \
  /usr/lib64/zen/zen --profile $T/profile --no-remote about:blank > $T/zen.log 2>&1 &
ZEN=$!
node $H/client.mjs "$W" "$@" && rc=0 || rc=$?
kill $ZEN $PAGES 2>/dev/null; sleep 1
exit $rc
