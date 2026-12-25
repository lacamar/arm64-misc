# copr-exclude-chroots: fedora-43-aarch64
%global lwa_version 0.11.0
%global portalconfdir %{_sysconfdir}/xdg/xdg-desktop-portal

Name:           credentialsd
Version:        0.4.0
Release:        15%{?dist}
Summary:        xdg-desktop-portal backend for WebAuthn credentials

License:        LGPL-3.0-only
URL:            https://github.com/linux-credentials/credentialsd
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        https://static.crates.io/crates/libwebauthn/libwebauthn-%{lwa_version}.crate
Source2:        credentialsd.portal
Source3:        portals.conf
Source4:        bind-portal.conf
Patch0:         credentialsd-supersede-stale-request.patch
Patch1:         libwebauthn-hybrid-maxmsgsize.patch
Patch2:         credentialsd-webext-all-frames.patch
Patch3:         credentialsd-cancel-on-ui-close.patch
Patch4:         credentialsd-portal-cancel.patch
Patch5:         credentialsd-ui-exit-on-stuck-gui.patch
Patch6:         credentialsd-usb-reject-backoff.patch

%if 0%{?fedora} == 43
ExcludeArch:    %{x86_64}
%endif

BuildRequires:  blueprint-compiler >= 0.20.4
BuildRequires:  cargo
BuildRequires:  clang-devel
BuildRequires:  desktop-file-utils
BuildRequires:  gettext
BuildRequires:  gobject-introspection
BuildRequires:  libnfc-devel
BuildRequires:  meson
BuildRequires:  pcsc-lite-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  zip
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(udev)

Requires:       xdg-desktop-portal
Requires:       (publicsuffix-list-dafsa or publicsuffix-list)

%description
xdg-desktop-portal backend for WebAuthn: security keys over USB/NFC and
phone passkeys over hybrid (QR code).

%package ui
Summary:        GUI for credentialsd
Requires:       %{name} = %{version}-%{release}

%description ui
GTK prompt for credentialsd requests.

%package webextension
Summary:        Firefox web extension and native helper for credentialsd
BuildArch:      noarch
Requires:       %{name} = %{version}-%{release}
Requires:       python3-dbus-next

%description webextension
Routes WebAuthn calls from Firefox-based browsers to credentialsd.

%prep
%autosetup -N
%autopatch -p1 -M 0
%autopatch -p1 -m 2
tar -xf %{SOURCE1}
%patch -P 1 -p2 -d libwebauthn-%{lwa_version}
cat >> Cargo.toml <<EOF

[patch.crates-io]
libwebauthn = { path = "libwebauthn-%{lwa_version}" }
EOF

%build
%meson -Dfeature_demo_client=disabled
%meson_build
if grep -F '[[patch.unused]]' Cargo.lock; then exit 1; fi

%install
%meson_install
%find_lang %{name}-ui
install -Dpm0644 %{SOURCE2} %{buildroot}%{_datadir}/xdg-desktop-portal/portals/credentialsd.portal
install -Dpm0644 %{SOURCE3} %{buildroot}%{portalconfdir}/portals.conf
for u in Credentials UiControl; do
  install -Dpm0644 %{SOURCE4} %{buildroot}%{_userunitdir}/xyz.iinuwa.credentialsd.$u.service.d/bind-portal.conf
done

%post
%systemd_user_post xyz.iinuwa.credentialsd.Credentials.service

%preun
%systemd_user_preun xyz.iinuwa.credentialsd.Credentials.service

%postun
%systemd_user_postun_with_restart xyz.iinuwa.credentialsd.Credentials.service

%post ui
%systemd_user_post xyz.iinuwa.credentialsd.UiControl.service

%preun ui
%systemd_user_preun xyz.iinuwa.credentialsd.UiControl.service

%postun ui
%systemd_user_postun_with_restart xyz.iinuwa.credentialsd.UiControl.service

%files
%license LICENSE.md
%{_bindir}/credentialsd
%{_datadir}/dbus-1/services/xyz.iinuwa.credentialsd.Credentials.service
%dir %{_datadir}/xdg-desktop-portal
%dir %{_datadir}/xdg-desktop-portal/portals
%{_datadir}/xdg-desktop-portal/portals/credentialsd.portal
%dir %{portalconfdir}
%config(noreplace) %{portalconfdir}/portals.conf
%{_userunitdir}/xyz.iinuwa.credentialsd.Credentials.service
%{_userunitdir}/xyz.iinuwa.credentialsd.Credentials.service.d/

%files ui -f %{name}-ui.lang
%license LICENSE.md
%{_bindir}/credentialsd-ui
%{_datadir}/glib-2.0/schemas/xyz.iinuwa.credentialsd.CredentialsUi.gschema.xml
%{_datadir}/metainfo/xyz.iinuwa.credentialsd.CredentialsUi.metainfo.xml
%{_datadir}/credentialsd-ui/
%{_datadir}/icons/hicolor/scalable/apps/xyz.iinuwa.credentialsd.CredentialsUi.svg
%{_datadir}/icons/hicolor/symbolic/apps/xyz.iinuwa.credentialsd.CredentialsUi-symbolic.svg
%{_datadir}/dbus-1/services/xyz.iinuwa.credentialsd.UiControl.service
%{_userunitdir}/xyz.iinuwa.credentialsd.UiControl.service
%{_userunitdir}/xyz.iinuwa.credentialsd.UiControl.service.d/

%files webextension
%{_bindir}/credentialsd-firefox-helper
%dir %{_prefix}/lib64/mozilla
%dir %{_prefix}/lib64/mozilla/native-messaging-hosts
%{_prefix}/lib64/mozilla/native-messaging-hosts/xyz.iinuwa.credentialsd_helper.json
%{_datadir}/credentialsd/

%changelog
* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-15
- Build in libwebauthn maxMsgSize patch
- Fail build on unused cargo patch

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-14
- Throttle polling of rejecting USB keys

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-13
- Exit UI helper when GUI thread hangs

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-12
- Skip fedora-43 on x86_64 (blueprint-compiler too old)

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-10
- Update lwa to 9ce86238e19a07e96f43457872bce76836f046ef

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-9
- Fix helper ignoring request timeout

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-8
- Cancel on page abort or portal Request.Close
- Close UI on cancel
- Fix UI deadlock on Session.Close

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-7
- Restart with xdg-desktop-portal

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-6
- Update lwa to 9d7d92f7263fe9c3fbbe7c751c83a03538297130

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-5
- Disable demo client (needs libadwaita)

* Fri Nov 13 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-4
- Update to 0.4.0
- Update lwa to e5f01db3445a8854479786aae66b94844974020d

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.1-4
- Skip fedora-43 COPR chroot

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.1-3
- Cancel request when UI closes
- Handle requests concurrently so stale ones cannot block

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.1-2
- Inject web extension into iframes
- Require blueprint-compiler >= 0.20.4

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.1-1
- Initial package
- Allow hybrid authenticators without maxMsgSize
- Supersede stale requests
- Fix helper crash on getClientCapabilities
