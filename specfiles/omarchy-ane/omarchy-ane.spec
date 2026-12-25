%global commit 4c9dc54a9b51d05a983058024c523c158bc37c2e
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global tag 0.5.15
%global bumpver 2
%global debug_package %{nil}

Name:           omarchy-ane
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        1%{?dist}
Summary:        Apple Neural Engine userspace: libane, runner, smoke test, firmware fetch
License:        MIT
URL:            https://github.com/joshuaswarren/omarchy-ane
Source0:        %{url}/archive/%{commit}/%{name}-%{shortcommit}.tar.gz
ExclusiveArch:  aarch64

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  libdrm-devel

Requires:       python3

%description
Userspace for the ane_t6021 DRM accel driver (M2 family): libane, ane-run,
smoke test with fixtures, and the pinned macOS 13.5 ANE firmware fetcher.

%package devel
Summary:        Static libane and headers

%description devel
Static libane and headers for /dev/accel ANE clients.

%prep
%autosetup -n %{name}-%{commit}
find . -type f -perm -u+x -name 'test_*' ! -name '*.*' -delete

%build
%make_build -C libane libane
%make_build -C tools ane-run ane-session ane-selfcheck

%install
make -C tools install-smoke DESTDIR=%{buildroot}
install -m755 tools/ane-session %{buildroot}%{_bindir}/ane-session
install -m755 tools/ane-selfcheck %{buildroot}%{_bindir}/ane-selfcheck
install -m755 packaging/omarchy-ane-check %{buildroot}%{_bindir}/omarchy-ane-check
install -m755 packaging/omarchy-ane-firmware-fetch %{buildroot}%{_bindir}/omarchy-ane-firmware-fetch
install -m755 tools/omarchy-ane-probe %{buildroot}%{_bindir}/omarchy-ane-probe
mkdir -p %{buildroot}%{_datadir}/omarchy-ane/fixtures
cp -r fixtures/h14-anec %{buildroot}%{_datadir}/omarchy-ane/fixtures/
install -Dm644 libane/libane.a %{buildroot}%{_libdir}/libane.a
install -Dm644 -t %{buildroot}%{_includedir}/libane libane/ane.h libane/ane_h15.h libane/ane_h18_resident.h libane/ane_h18res.h libane/ane_f16.h ane/src/uapi/drm/ane_accel.h

%check
tools/ane-selfcheck fixtures/h14-anec

%files
%license LICENSE
%doc README.md
%{_bindir}/omarchy-ane-*
%{_bindir}/ane-session
%{_bindir}/ane-selfcheck
%{_datadir}/omarchy-ane/

%files devel
%{_libdir}/libane.a
%{_includedir}/libane/

%changelog
* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.15^2.git.4c9dc54-1
- Update to commit 4c9dc54a9b51d05a983058024c523c158bc37c2e

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.15^1.git.64057a4-2
- omarchy-ane updated to 64057a4 (0.5.15)
- ane_h18res.h added to the -devel headers
- local rpmbuild, just lint and just test pass

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.15^1.git.64057a4-1
- Update to commit 64057a4ab26d051dd271d275b10aae57d4dc215d
- Install ane_h18res.h

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^4.git.5f4cb2d-1
- Update to commit 5f4cb2d4defcc3a34302fe8e9ce444bd1a0bab0a

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^4.git.d97c1c4-1
- Update to commit d97c1c4bf90cc4eac7e52691231145e287b5d8f8

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^3.git.303fb43-1
- Update to commit 303fb43a9fc63963c13834503cbce4fdf86831cf

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^2.git.c597738-1
- Update to c597738
- Install ane_h18_resident.h

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^1.git.b351ae2-2
- No debuginfo package

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.14^1.git.b351ae2-1
- Initial package
