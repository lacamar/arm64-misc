%global bumpver 1
%global _name shadps4-qtlauncher
%global tag 2026.12.26
%global commit 806b4d039d1064fbcf7960451b4058f11b0dd550
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global _lto_cflags %{nil}

Name:           %{_name}-git
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        1%{?dist}
Summary:        Qt launcher and game library front-end for shadPS4
License:        GPL-2.0-or-later
URL:            https://github.com/shadps4-emu/shadps4-qtlauncher
Source0:        https://github.com/shadps4-emu/%{_name}/archive/%{commit}/%{_name}-%{shortcommit}.tar.gz
# Seed the version manager with the distro emulator binary
Patch0:         0001-seed-system-emulator-version.patch

%{lua:
local externals = {
 { name="ext-fmt", ref="64db979", owner="shadps4-emu", path="fmt", version="12.0.0", license="MIT" },
 { name="json", ref="54be9b0", owner="nlohmann", path="json", version="3.12", license="MIT" },
 { name="openal-soft", ref="b41444f", owner="shadexternals", path="openal-soft", version="1.24.3", license="LGPL-2.0-or-later" },
 { name="sdl3", ref="d5af35e3fbb5bb6555ed00e69740d52af2a4e877", owner="shadexternals", path="sdl3", version="3.4", license="Zlib" },
 { name="spdlog", ref="b8944a4", owner="gabime", path="spdlog", version="1.15", license="MIT" },
 { name="toml11", ref="a01fe3b", owner="ToruNiina", path="toml11", version="4.4", license="MIT" },
 { name="volk", ref="e51c647", owner="zeux", path="volk", version="1.4", license="MIT" },
 { name="Vulkan-Headers", ref="33d7f51", owner="KhronosGroup", path="vulkan-headers", version="1.4", license="Apache-2.0" },
 { name="ZArchive", ref="965b66c", owner="shadexternals", path="zarchive", version="0.1.2", license="MIT" },
 { name="zstd", ref="5c7b7ba", owner="shadexternals", path="zstd", version="1.5.7", license="BSD-3-Clause" },
}
for i, s in ipairs(externals) do
  si = 100 + i
  print(string.format("Source%d: https://github.com/%s/%s/archive/%s/%s-%s.tar.gz", si, s.owner, s.name, s.ref, s.name, s.ref).."\n")
  print(string.format("Provides: bundled(%s) = %s", s.path, s.version).."\n")
end
function print_setup_externals()
  for i, s in ipairs(externals) do
    si = 100 + i
    print(string.format("rmdir externals/%s || true\n", s.path))
    print(string.format("mkdir -p externals/%s\n", s.path))
    print(string.format("tar -xzf %s --strip-components=1 -C externals/%s\n", rpm.expand("%{SOURCE"..si.."}"), s.path))
  end
end
}

Conflicts:      %{_name}
Provides:       %{_name} = %{version}-%{release}
ExclusiveArch:  aarch64

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  pkgconfig
BuildRequires:  desktop-file-utils
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qttools-devel
BuildRequires:  qt6-qtmultimedia-devel
BuildRequires:  openssl-devel
BuildRequires:  libX11-devel
BuildRequires:  libXext-devel
BuildRequires:  libXcursor-devel
BuildRequires:  libXi-devel
BuildRequires:  libXfixes-devel
BuildRequires:  libXrandr-devel
BuildRequires:  libXScrnSaver-devel
BuildRequires:  libXtst-devel
BuildRequires:  libXinerama-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel
BuildRequires:  libdecor-devel
BuildRequires:  libdrm-devel
BuildRequires:  mesa-libEGL-devel
BuildRequires:  mesa-libGL-devel
BuildRequires:  mesa-libgbm-devel
BuildRequires:  alsa-lib-devel
BuildRequires:  pulseaudio-libs-devel
BuildRequires:  pipewire-devel
BuildRequires:  dbus-devel
BuildRequires:  systemd-devel

Requires:       shadps4
Requires:       hicolor-icon-theme
Recommends:     qt6-qtwayland
Recommends:     qt6-qtsvg

%description
Game library, settings and version manager front-end for the shadPS4
PlayStation 4 emulator.

%prep
%autosetup -p1 -n %{_name}-%{commit}
%{lua: print_setup_externals()}

%build
%cmake -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DENABLE_UPDATER=OFF
%cmake_build

%install
%cmake_install
# Icon is shipped by the emulator package
rm -f %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/net.shadps4.shadPS4.png
desktop-file-validate %{buildroot}%{_datadir}/applications/net.shadps4.shadps4-qtlauncher.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/shadPS4QtLauncher
%{_datadir}/applications/net.shadps4.shadps4-qtlauncher.desktop
%{_metainfodir}/net.shadps4.shadps4-qtlauncher.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/net.shadps4.shadPS4.svg

%changelog
* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 2026.12.26^1.git.806b4d0-1
- Update to commit 806b4d039d1064fbcf7960451b4058f11b0dd550

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - 2026.12.26^0.git.3bf20a1-1
- Update to 2026.12.26

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 2026.12.12^0.git.77f474e-1
- Update to 2026.12.12

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 2026.12.09^0.git.75461db-1
- Update to 2026.12.09

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 2026.12.07^0.git.cd9bd51-1
- Update to 2026.12.07

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.19^4.git.2582f8a-1
- Update to commit 2582f8a019e0adb529f39e5eebae6dc4189aea76

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.19^3.git.002a99b-1
- Update to commit 002a99bac1cdd86d5e4eae20f9dec2e211ead236

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.19^2.git.100ec89-1
- Update to commit 100ec8911e522b1336537752e8bede86779bb657

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.19^1.git.1f90300-1
- Update to commit 1f9030088d4e69f9c47cea22e0c1433368d238ac

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.19^0.git.1c35b9b-1
- Update to 2026.11.19

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.06^0.git.ecc8507-1
- Normalize spec for mx-rpm -U

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 2026.11.06^0.git.ecc8507-1
- Fix version mangled from tag commit hash

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.11.06.85072.45.05628934.6.3.036.9.1.4^0.git.ecc8507-1
- Update to 4.2026.11.06.85072.45.05628934.6.3.036.9.1.4

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.11.03.6.24.393.4.9488.46.98.2.1.5.5197.969^0.git.6d24d39-1
- Update to 4.2026.11.03.6.24.393.4.9488.46.98.2.1.5.5197.969

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.26.811.0319.2.76.1.8.89.22.67.45761^0.git.811fb03-1
- Update to 4.2026.10.26.811.0319.2.76.1.8.89.22.67.45761

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.18.6.6.911.4865.1.8.2425071.8.39.46.9.9^0.git.6f6b911-1
 - Update to 4.2026.10.18.6.6.911.4865.1.8.2425071.8.39.46.9.9

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.17.9.3.9.3.12.538.38365930.31.37586^0.git.afec9cb-1
 - Update to 4.2026.10.17.9.3.9.3.12.538.38365930.31.37586

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.14.585.56.7.376.8526.52616398.6.91^0.git.d585d56-1
 - Update to 4.2026.10.14.585.56.7.376.8526.52616398.6.91

* Sun Oct 11 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.10.4.6.4829.3.765.44.5.814970.8^0.git.df4b6eb-1
 - Update to 4.2026.10.10.4.6.4829.3.765.44.5.814970.8

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.10.07.4.32.32660.853.9088.92673340.7.37.1021^0.git.4e32b32-1
 - Update to 4.2026.10.07.4.32.32660.853.9088.92673340.7.37.1021

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.29.976.6822.9.0659913.1.141.65.477.40^0.git.a976c68-1
 - Update to 4.2026.09.29.976.6822.9.0659913.1.141.65.477.40

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.28.8490126.7.3069.921135.53.5.9.3.9533.7^0.git.8490126-1
 - Update to 4.2026.09.28.8490126.7.3069.921135.53.5.9.3.9533.7

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.23.9.828331067.3865.355.08859.324.4^1.git.a2ffd0f-1
 - Update to commit a2ffd0f38603457d294912a61939e453fbd42de9

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.23.9.828331067.3865.355.08859.324.4^0.git.ded9bb8-1
 - Update to 4.2026.09.23.9.828331067.3865.355.08859.324.4

* Fri Sep 18 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.12.864.30.5372.7.95.609188942.77.6.4^0.git.4ce2f02-1
 - Update to 4.2026.09.12.864.30.5372.7.95.609188942.77.6.4

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 2026.09.12^1.git.4ce2f02-1
- Initial package
- Seed system emulator into version manager
