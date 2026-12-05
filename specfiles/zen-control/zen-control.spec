%global __brp_mangle_shebangs_exclude_from ^%{_prefix}/lib/%{name}/node_modules/.*$
%global __requires_exclude_from ^%{_prefix}/lib/%{name}/node_modules/.*$
%global __provides_exclude_from ^%{_prefix}/lib/%{name}/node_modules/.*$

%global tag 0.1.2
%global bumpver 0
%global commit 4de1d80837c5cbd4ca30e6225b6b99608b969030
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           zen-control
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        27%{?dist}
Summary:        MCP bridge and WebExtension to drive the Zen browser from Claude Code

License:        LicenseRef-Not-specified
URL:            https://github.com/zjones2142/zen-control
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
Source1:        zen-control.service

Patch0:         0001-chrome-parity-tools.patch
Patch1:         0002-controlled-tab-marker.patch
Patch2:         0003-background-control.patch
Patch3:         0004-page-robustness.patch
Patch4:         0005-trusted-input.patch
Patch5:         0006-iframes-claude-folder.patch
Patch6:         0007-shadow-sessions-stale.patch
Patch7:         0008-tabs-downloads-handoff.patch
Patch8:         0009-input-bypass-no-focus-steal.patch
Patch9:         0010-release-tab.patch
Patch10:        0011-dark-canvas-capture.patch
Patch11:        0012-screenshot-annotate-fullpage.patch
Patch12:        0013-screenshot-path-wait-gone.patch
Patch13:        0014-network-bodies.patch
Patch14:        0015-background-tabs-stay-visible.patch
Patch15:        0016-daemon-bridge.patch
Patch16:        0017-origin-check.patch
Patch17:        0018-error-page-reporting.patch
Patch18:        0019-bridge-token.patch
Patch19:        0020-ctl-disconnect-relay.patch

BuildArch:      noarch

BuildRequires:  nodejs-npm
BuildRequires:  systemd-rpm-macros
Requires:       nodejs >= 18
Requires:       zen-browser

%description
Lets Claude Code drive the Zen browser (Firefox-based) through a local MCP
server and a WebExtension connected over ws://127.0.0.1:17373. The unsigned
extension is installed through an enterprise policy and needs xpinstall.signatures.required
set to false. The policy also enables extensions.experiments.enabled for
trusted input.

%prep
%autosetup -p1 -n %{name}-%{commit}

%build
export npm_config_cache=$PWD/.npm-cache
npm ci --omit=dev --ignore-scripts --no-audit --no-fund
node build-xpi.mjs

%install
install -dm0755 %{buildroot}%{_prefix}/lib/%{name}
cp -a package.json server node_modules %{buildroot}%{_prefix}/lib/%{name}/
install -Dpm0644 zen-control.xpi %{buildroot}%{_datadir}/%{name}/zen-control.xpi
# Zen is built without sideloading; this file replaces /opt/zen/distribution/policies.json
install -dm0755 %{buildroot}%{_sysconfdir}/zen/policies
cat > %{buildroot}%{_sysconfdir}/zen/policies/policies.json <<'EOS'
{
  "policies": {
    "DisableAppUpdate": true,
    "Preferences": {
      "extensions.experiments.enabled": { "Value": true, "Status": "default" }
    },
    "ExtensionSettings": {
      "zen-control@local": {
        "installation_mode": "normal_installed",
        "install_url": "file://%{_datadir}/%{name}/zen-control.xpi"
      },
      "credentialsd-helper@iinuwa.xyz": {
        "installation_mode": "normal_installed",
        "install_url": "file://%{_datadir}/credentialsd/credentialsd-firefox-helper.xpi"
      },
      "webhid@k4zoku.dev": {
        "installation_mode": "normal_installed",
        "install_url": "file://%{_datadir}/webhid/webhid.xpi"
      },
      "zen-snapchat-ua@local": {
        "installation_mode": "normal_installed",
        "install_url": "file://%{_datadir}/zen-snapchat-ua/zen-snapchat-ua.xpi"
      }
    }
  }
}
EOS
install -dm0755 %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/%{name} <<'EOS'
#!/bin/sh
exec /usr/bin/node %{_prefix}/lib/%{name}/server/index.js "$@"
EOS
chmod 0755 %{buildroot}%{_bindir}/%{name}
install -Dpm0644 %{SOURCE1} %{buildroot}%{_userunitdir}/%{name}.service

%files
%doc README.md
%{_bindir}/%{name}
%{_prefix}/lib/%{name}
%{_userunitdir}/%{name}.service
%{_datadir}/%{name}
%dir %{_sysconfdir}/zen
%dir %{_sysconfdir}/zen/policies
%config(noreplace) %{_sysconfdir}/zen/policies/policies.json

%changelog
* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-27
- Relay extension disconnect to /ctl clients

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-26
- Require runtime-dir token on /ctl and /ext

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-25
- Report browser error pages on navigate and page commands

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-24
- Reject WebSocket clients with a web Origin

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-22
- Run bridge as a systemd --user daemon; MCP sessions only proxy
- Fix re-election deadlock when a wedged owner keeps the port
- Daemon reclaims the port on restart; relay backpressure guard

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-21
- Normalize spec for mx-rpm -U

* Mon Nov 09 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-21
- Install Snapchat UA extension via policy

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-20
- Bump extension version so Zen reinstalls it

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-19
- Fix frozen tab switching from controlled background tabs
- Keep pages visible via docShellIsActive, not print-preview set

* Wed Oct 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-18
- Controlled background tabs report visible (rAF, timers, popovers run)
- Drop tab_new active and tab_select activate; only handoff shows a tab

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-17
- Install WebHID extension via policy

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-16
- Install credentialsd extension via policy

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-15
- Add network_requests bodies (fetch/XHR)
- Add network_requests failed filter

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-14
- Add screenshot path (save to file)
- Add wait_for gone

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-13
- Add screenshot annotate (labeled boxes)
- Add fullPage screenshots

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-12
- Fix washed-out screenshots on dark transparent pages

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-11
- Add Remove button to release a stopped tab

* Tue Oct 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-10
- Bypass other extensions' key/mouse handlers (Vimium C etc.)
- Stop pages raising Zen window after Claude input

* Tue Oct 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-9
- Compact, filterable tabs_list
- Add downloads tool
- Add handoff tool
- Element screenshots inside iframes

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-8
- Per-session current tab and Zen folder
- Flag stale bridge after upgrade
- Report extension version in browser_status
- Fix focus, clicks and wheel inside shadow DOM
- Resolve labels inside shadow roots

* Sat Oct 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-7
- Iframe support, incl. cross-origin
- Put new tabs in a "Claude" Zen folder
- Fix stray click after HTML5 drag
- List draggable elements
- Fix read_page element count

* Sat Oct 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-6
- Trusted input via experiment API
- Add drag, incl. HTML5 drag and drop
- Multi-click, modifiers, key sequences
- Page-world evaluate
- Replace select_option with form_input
- Region screenshots
- Redact secrets in read_page

* Sat Oct 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-5
- Drop GIF recording, shortcuts, multi-browser
- Fold upload_image into file_upload
- Auto-dismiss dialogs in controlled tabs
- Add handle_dialog
- Reload unloaded tabs on use
- Element screenshots
- Pierce shadow DOM

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-4
- Drive background tabs without activating them
- Never focus the Zen window
- Site prompts via toolbar popup and notification

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-3
- Mark controlled tabs with title prefix and glow
- Add per-tab stop button

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-2
- Add file and image upload
- Add network request log
- Add GIF recording
- Add window resize
- Add batch actions and shortcuts
- Add multi-browser selection
- Add per-site permissions

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^0.git.4de1d80-1
- Use bumpver counter so commit updates sort correctly

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^git.4de1d80-2
- Install extension via enterprise policy
- Drop system-scope sideload

* Wed Sep 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.1.2^git.4de1d80-1
- Initial package
