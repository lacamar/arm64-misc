# copr-exclude-chroots: fedora-43-aarch64 fedora-43-x86_64
Name:           mangowc
Version:        0.19.24
Release:        1%{?dist}
Summary:        Lightweight Wayland compositor without compromises
License:        GPL-3.0
URL:            https://github.com/DreamMaoMao/mangowc
Source:         %{url}/archive/%{version}.tar.gz

BuildRequires:  meson
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-server) >= 1.23.1
BuildRequires:  pkgconfig(wlroots-0.20) >= 0.20.0
BuildRequires:  pkgconfig(scenefx-0.5) >= 0.5.0
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libinput) >= 1.27.1
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(libpcre2-8)
BuildRequires:  pkgconfig(libcjson)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  systemd-rpm-macros

%description
MangoWC is a lightweight, high-performance Wayland compositor built on dwl, designed for speed, flexibility, and a modern, customizable desktop experience.

%prep
%autosetup -n mango-%{version}

%build
%meson
%meson_build

%install
%meson_install

%files
%doc README.md
%license LICENSE
%{_bindir}/mango
%{_bindir}/mmsg
%{_bindir}/mangonag
%{_sysconfdir}/mango/config.conf
%{_sysconfdir}/mango/config.toml
%{_datadir}/wayland-sessions/mango.desktop
%{_datadir}/xdg-desktop-portal/mango-portals.conf
%{_userunitdir}/mango-session.target
%{_mandir}/man1/mmsg.1.gz
%{_mandir}/man1/mangonag.1.gz

%changelog
* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 0.19.24-1
- Update to 0.19.24

* Wed Dec 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.23-1
- Update to 0.19.23

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.22-1
- Update to 0.19.22

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.21-1
- Update to 0.19.21

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.20-2
- Exclude fedora-43-x86_64 COPR chroot (no wlroots-0.20)

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.20-1
- Update to 0.19.20

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.19-1
- Update to 0.19.19

* Sat Dec 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.18-1
- Update to 0.19.18

* Thu Dec 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.17-1
- Update to 0.19.17

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.15-1
- Update to 0.19.15

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.14-1
- Update to 0.19.14

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.13-1
- Update to 0.19.13

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.12-1
- Update to 0.19.12

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.11-1
- Update to 0.19.11

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.10-1
- Update to 0.19.10

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.9-1
- Update to 0.19.9

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.7-1
- Update to 0.19.7

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.5-1
- Update to 0.19.5

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.4-1
- Update to 0.19.4

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.3-1
- Update to 0.19.3

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.2-1
- Update to 0.19.2

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.6-1
- Update to 0.18.6

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.5-2
- Exclude f43 COPR chroot (deps unavailable)

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.5-1
- Normalize spec for mx-rpm -U

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.5-1
- Update to 0.18.5

* Fri Oct 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.4-1
- Update to 0.18.4

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.3-1
- Update to 0.18.3

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.2-1
 - Update to 0.18.2

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.1-1
- Update to 0.18.1
- Package mangonag, config.toml

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.5-1
 - Update to 0.17.5

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.4-1
 - Update to 0.17.4

* Tue Sep 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.3-1
 - Update to 0.17.3

* Sun Sep 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.2-1
 - Update to 0.17.2

* Sat Sep 12 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.0-1
 - Update to 0.17.0

* Fri Sep 04 2026 Lachlan Marie <lchlnm@pm.me> - 0.16.3-1
 - Update to 0.16.3

* Thu Aug 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.16.2-1
 - Update to 0.16.2

* Fri Aug 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.16.1-1
 - Update to 0.16.1

* Mon Jul 13 2026 Lachlan Marie <lchlnm@pm.me> - 0.15.2-1
 - Update to 0.15.0

* Fri Jul 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.15.1-1
 - Update to 0.15.0

* Thu Jul 09 2026 Lachlan Marie <lchlnm@pm.me> - 0.15.0-1
 - Update to 0.15.0
 - Move to wlroots-0.20 and scenefx-0.5
 - Add missing pangocairo, libdrm, pixman-1 BuildRequires

* Wed Jun 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.14.4-1
 - Update to 0.14.4

* Mon Jun 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.14.2-1
 - Update to 0.14.2

* Wed Jun 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.14.0-1
 - Update to 0.14.0

* Mon May 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.13.1-1
 - Update to 0.13.1

* Fri May 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.13.0-1
 - Update to 0.13.0

* Sat Apr 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.9-1
 - Update to 0.12.9

* Sun Mar 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.8-1
 - Update to 0.12.8

* Mon Mar 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.7-1
 - Update to 0.12.7

* Thu Jan 08 2026 Lachlan Marie <lchlnm@pm.me>
- Added to arm64-misc COPR

* Wed Nov 12 2025 metcya <metcya@gmail.com>
- Package mangowc
