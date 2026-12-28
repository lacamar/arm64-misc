%global tag 0.4.3
%global bumpver 1
%global commit b41d85cdb1f0446dbb552daaf0a65af0ead3e920
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global toolchain clang
%global debug_package %{nil}
%undefine _auto_set_build_flags

Name:           opengoal
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        2%{?dist}
Summary:        Native PC port of the Jak and Daxter trilogy (GOAL compiler, runtime, decompiler)
License:        ISC
URL:            https://github.com/open-goal/jak-project
Source0:        %{url}/archive/%{commit}/jak-project-%{commit}.tar.gz
# Linux aarch64 build fixes on top of the upstream arm64 backend
Patch0:         0001-native-linux-aarch64.patch

ExclusiveArch:  aarch64

BuildRequires:  clang
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  openssl-devel
BuildRequires:  mesa-libGL-devel
BuildRequires:  mesa-libEGL-devel
BuildRequires:  wayland-devel
BuildRequires:  wayland-protocols-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  libdecor-devel
BuildRequires:  libX11-devel
BuildRequires:  libXext-devel
BuildRequires:  libXrandr-devel
BuildRequires:  libXcursor-devel
BuildRequires:  libXi-devel
BuildRequires:  libXfixes-devel
BuildRequires:  libusb1-devel
BuildRequires:  systemd-devel
BuildRequires:  dbus-devel
BuildRequires:  ibus-devel
BuildRequires:  pulseaudio-libs-devel
BuildRequires:  alsa-lib-devel

Recommends:     opengoal-launcher

%description
OpenGOAL: a native port of Jak and Daxter, Jak II and Jak 3. Contains the
GOAL compiler (goalc), the game runtime (gk) and the extractor, laid out as a
launcher tooling version in %{_libdir}/%{name}. Requires your own game discs.

%prep
%autosetup -n jak-project-%{commit} -p1
# Fedora ships no static OpenSSL
sed -i '/set(OPENSSL_USE_STATIC_LIBS TRUE)/d' CMakeLists.txt

%build
cmake -B build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DSTATICALLY_LINK=ON
cmake --build build --target gk goalc extractor

%install
.github/scripts/releases/extract_build_unix.sh %{buildroot}%{_libdir}/%{name} build .
echo v%{tag} > %{buildroot}%{_libdir}/%{name}/VERSION

%files
%license LICENSE
%doc README.md
%{_libdir}/%{name}

%changelog
* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.3^1.git.b41d85c-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.3^1.git.b41d85c-1
- Update to commit b41d85cdb1f0446dbb552daaf0a65af0ead3e920

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.3^0.git.6e5d189-1
- Update to 0.4.3

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^8.git.042158f-1
- Update to commit 042158f89b86d971186c1dce94d6b03ef32ee180

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^8.git.ac7b560-1
- Update to commit ac7b56001e98143a2b5256e58a0000e0902de43d

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^8.git.8ce37da-1
- Update to commit 8ce37da9d54ee49f24008d59b0204785281c17d5

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^7.git.a3a0167-1
- Update to commit a3a0167149ed0b48945cda9fb169e970c46b4e9b
- Rebase native-linux-aarch64 patch

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^6.git.878a5ac-1
- Update to commit 878a5ac557e7ab1f3f33dd7e89d6e414594fb034

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^6.git.868208f-1
- Update to commit 868208f481f2bba9040b3e760f48e49e5ee764af

* Sat Dec 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^6.git.016be5a-1
- Update to commit 016be5a8a5478efface8dbba6456de5c6276aca3

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^5.git.54b848a-1
- Update to commit 54b848a2eb1165c4553c818c5204e4c97fb05d5c

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^5.git.126b326-2
- Rebased opengoal 0001-native-linux-aarch64.patch game/CMakeLists.txt hunk to upstream reformat
- spec updated to 126b326 (bumpver 5)

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^5.git.126b326-1
- Update to commit 126b32618d96ac7b7afec5cbf92bc1321d7746d4
- Rebase native-linux-aarch64 patch

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^4.git.acf0c39-1
- Update to commit acf0c39262c03b9df5f4e2b7ff377c593cd2ae88

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^3.git.4172dfe-1
- Update to commit 4172dfe7ab66cefb22218cc0da92b23c0342fa98

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^2.git.4cd2a71-1
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^2.git.4cd2a71-1
- Update to commit 4cd2a71fa15ae214a03925beafa59c7228ec81d3

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^1.git.f1b3de9-1
- Update to commit f1b3de907ceec6f79a81ceaf349633b3466039f6

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.9^0.git.32c3cf7-1
- Update to 0.3.9

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.8^3.git.efb21c3-1
- Initial package
- Native Linux aarch64 build
