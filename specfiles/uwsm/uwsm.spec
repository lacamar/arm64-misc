Name:           uwsm
Version:        0.28.0
Release:        3%{?dist}
Summary:        Universal Wayland Session Manager

License:        MIT
URL:            https://github.com/Vladimir-csp/uwsm
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  desktop-file-utils
BuildRequires:  meson
BuildRequires:  python-rpm-macros
BuildRequires:  python3
BuildRequires:  python3-dbus
BuildRequires:  python3-pyxdg
BuildRequires:  scdoc
BuildRequires:  systemd-rpm-macros

Requires:       python3
Requires:       python3-dbus
Requires:       python3-pyxdg
Requires:       util-linux

Recommends:     /usr/bin/notify-send
Recommends:     /usr/bin/whiptail
Recommends:     wofi

%description
Wraps standalone Wayland compositors into a set of Systemd units on the fly.
This provides robust session management including environment, XDG autostart
support, bi-directional binding with login session, and clean shutdown.
For compositors this is an opportunity to offload Systemd integration and
session/XDG autostart management in Systemd-managed environments.

%prep
%autosetup -p1

%build
%meson -Duuctl=enabled -Dfumon=enabled -Duwsm-app=enabled
%meson_build

%install
%meson_install
%py_byte_compile %{python3} %{buildroot}%{_datadir}/%{name}/modules

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop

%post
%systemd_user_post fumon.service

%preun
%systemd_user_preun fumon.service

%postun
%systemd_user_postun fumon.service

%files
%doc %{_docdir}/%{name}/
%license LICENSE
%{_bindir}/%{name}
%{_bindir}/%{name}-app
%{_bindir}/%{name}-terminal
%{_bindir}/%{name}-terminal-scope
%{_bindir}/%{name}-terminal-service
%{_bindir}/fumon
%{_bindir}/uuctl
%{_datadir}/%{name}/
%{_datadir}/applications/uuctl.desktop
%{_mandir}/man1/%{name}.1.*
%{_mandir}/man1/fumon.1.*
%{_mandir}/man1/uuctl.1.*
%{_mandir}/man1/uwsm-app.1.*
%{_mandir}/man3/%{name}-plugins.3.*
%{_userunitdir}/fumon.service
%{_userunitdir}/*-graphical.slice
%{_userunitdir}/app-.scope.d/
%{_userunitdir}/app-.service.d/
%{_userunitdir}/wayland-*.service
%{_userunitdir}/wayland-*.target
%{_userpresetdir}/80-fumon.preset
%{_libexecdir}/uwsm/prepare-env.sh
%{_libexecdir}/uwsm/signal-handler.sh

%changelog
* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.28.0-3
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.28.0-2
- Package systemd app drop-ins

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.28.0-1
- Update to 0.28.0

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.3-4
- Use numeric Release

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.3-3
- Update to 0.27.3

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.2-3
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.2-3
- Update to 0.27.2

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.1-3
 - Update to 0.27.1

* Tue Sep 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.27.0-3
 - Update to 0.27.0

* Tue Aug 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.26.7-3
 - Update to 0.26.7

* Mon Jun 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.26.6-3
 - Update to 0.26.6

* Sun Jun 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.26.5-3
 - Update to 0.26.5

* Mon Mar 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.26.4-3
 - Update to 0.26.4
