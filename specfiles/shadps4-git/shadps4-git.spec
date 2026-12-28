%global bumpver 24
%global _name shadps4
%global tag 0.22.0
# Upstream shadps4-emu/shadPS4 commit the aarch64 patch series is based on
%global commit cc8e0583ecf37cfe1f6c48934e055ba8bda1196c
%global shortcommit %(c=%{commit}; echo ${c:0:7})
# Prebuilt FFmpeg release matching externals/ffmpeg-core
%global ffmpeg_sha 94dde08

%global toolchain clang
%global _lto_cflags %{nil}

Name:           %{_name}-git
Epoch:          1
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        2%{?dist}
Summary:        PlayStation 4 emulator (native aarch64 port using box64 dynarec)
License:        GPL-2.0-or-later
URL:            https://github.com/shadps4-emu/shadPS4
Source0:        https://github.com/shadps4-emu/shadPS4/archive/%{commit}/shadPS4-%{commit}.tar.gz
Source1:        https://github.com/shadps4-emu/ext-ffmpeg-core/releases/download/%{ffmpeg_sha}/ffmpeg-linux-arm64.zip
# Native aarch64 support: box64 dynarec as guest CPU, bridges, JIT fault recovery,
# portable SRT walker, 16K page tracking (github.com/lacamar/shadps4 branch aarch64)
Patch0:         0001-native-aarch64-box64.patch

# Submodules (externals/), fetched as tarballs; nested ones listed after their parent.
%{lua:
local externals = {
 { name="CLI11", ref="12ba4ac4dbaa6489cb07e01be796e2bc074ef4f4", owner="shadexternals", path="CLI11" },
 { name="ImGuiFileDialog", ref="57a1c6a6d44bd99e844e3642d27851f6c065af62", owner="shadexternals", path="ImGuiFileDialog" },
 { name="ext-LibAtrac9", ref="946e05a9212976626a9f5e52f29c0a7202871f29", owner="shadps4-emu", path="LibAtrac9" },
 { name="fdk-aac", ref="ee76460efbdb147e26d804c798949c23f174460b", url="https://android.googlesource.com/platform/external/aac/+archive/ee76460efbdb147e26d804c798949c23f174460b.tar.gz", path="aacdec/fdk-aac", strip=0 },
 { name="abseil-cpp", ref="76bb24329e8bf5f39704eb10d21b9a80befa7c81", owner="abseil", path="abseil-cpp" },
 { name="box64", ref="496fb4bebf13f9172db7cd33a52e9aad3bc89874", owner="ptitSeb", path="box64" },
 { name="cpp-httplib", ref="28f8264d134a576422cd0f99f19719c2749d9e47", owner="shadexternals", path="cpp-httplib" },
 { name="ext-discord-rpc", ref="19f66e6dcabb2268965f453db9e5774ede43238f", owner="shadps4-emu", path="discord-rpc" },
 { name="rapidjson", ref="d621dc9e9c77f81e5c8a35b8dcc16dcd63351321", owner="Tencent", path="discord-rpc/thirdparty/rapidjson" },
 { name="pfr", ref="fab357997bfc2585a23eada915149f0ca2dc4f61", owner="boostorg", path="boost-pfr" },
 { name="ext-boost", ref="ca6f230e67be7cc45fc919057f07b2aee64dadc1", owner="shadps4-emu", path="ext-boost" },
 { name="ext-ffmpeg-core", ref="94dde08c8a9e4271a93a2a7e4159e9fb05d30c0a", owner="shadps4-emu", path="ffmpeg-core" },
 { name="ext-fmt", ref="ec73fb72477d80926c758894a3ab2cb3994fd051", owner="shadps4-emu", path="fmt" },
 { name="freetype", ref="b91f75bd02db43b06d634591eb286d3eb0ce3b65", owner="freetype", path="freetype" },
 { name="glslang", ref="ba1640446f3826a518721d1f083f3a8cca1120c3", owner="KhronosGroup", path="glslang" },
 { name="half", ref="1ddada225144cac0de8f6b5c0dd9acffd99a2e68", owner="ROCm", path="half" },
 { name="ext-hwinfo", ref="8660006e0ca4aae5dda7a29e585968b50b0273b7", owner="shadps4-emu", path="hwinfo" },
 { name="imgui", ref="7e1b65d26d52e9dd199d889c148c72184de647b4", owner="shadexternals", path="imgui" },
 { name="json", ref="55f93686c01528224f448c19128836e7df245f72", owner="nlohmann", path="json" },
 { name="libpng", ref="c1cc0f3f4c3d4abd11ca68c59446a29ff6f95003", owner="pnggroup", path="libpng" },
 { name="libressl", ref="b0504086dbbc186724b0cc92e6ba1832c245de0b", owner="shadexternals", path="libressl" },
 { name="libusb", ref="d087ea86539ab1f1ec42faf86e2357e2fad126a6", owner="shadexternals", path="libusb" },
 { name="magic_enum", ref="a413fcc9c46a020a746907136a384c227f3cd095", owner="Neargye", path="magic_enum" },
 { name="minimp3", ref="7b590fdcfa5a79c033e76eacc05d0c3e4c79f536", owner="lieff", path="minimp3" },
 { name="miniupnp", ref="bf4215a7574f88aa55859db9db00e3ae58cf42d6", owner="miniupnp", path="miniupnp" },
 { name="miniz", ref="174573d60290f447c13a2b1b3405de2b96e27d6c", owner="richgel999", path="miniz" },
 { name="openal-soft", ref="b41444fa145e56b644961be7c386fa96c0d74e0f", owner="shadexternals", path="openal-soft" },
 { name="protobuf", ref="5917ee224a7e47383a78acc129628511fe210dff", owner="shadexternals", path="protobuf" },
 { name="pugixml", ref="caade5a28aad86b92a4b5337a9dc70c4ba73c5eb", owner="zeux", path="pugixml" },
 { name="robin-map", ref="4ec1bf19c6a96125ea22062f38c2cf5b958e448e", owner="Tessil", path="robin-map" },
 { name="sdl3", ref="d5af35e3fbb5bb6555ed00e69740d52af2a4e877", owner="shadexternals", path="sdl3" },
 { name="sirit", ref="fc2b42d5e57ee2f638676c0c02f7fd71934b596a", owner="shadps4-emu", path="sirit" },
 { name="SPIRV-Headers", ref="2acb319af38d43be3ea76bfabf3998e5281d8d12", owner="KhronosGroup", path="sirit/externals/SPIRV-Headers" },
 { name="spdlog", ref="b8944a4bcd478ee03375c9c50dc8d6c741f43f7b", owner="gabime", path="spdlog" },
 { name="toml11", ref="a01fe3b4c14c6d7b99ee3f07c9e80058c6403097", owner="ToruNiina", path="toml11" },
 { name="tracy", ref="143a53d1985b8e52a7590a0daca30a0a7c653b42", owner="shadps4-emu", path="tracy" },
 { name="VulkanMemoryAllocator", ref="f378e7b3f18f6e2b06b957f6ba7b1c7207d2a536", owner="GPUOpen-LibrariesAndSDKs", path="vma" },
 { name="Vulkan-Headers", ref="ee3b5caaa7e372715873c7b9c390ee1c3ca5db25", owner="KhronosGroup", path="vulkan-headers" },
 { name="Vulkan-Loader", ref="466498bc64eb77955c3b782f0127520548224de0", owner="KhronosGroup", path="vulkan-loader" },
 { name="xbyak", ref="44a72f369268f7d552650891b296693e91db86bb", owner="herumi", path="xbyak" },
 { name="xxHash", ref="953a09abc39096da9e216b6eb0002c681cdc1199", owner="Cyan4973", path="xxhash" },
 { name="ZArchive", ref="965b66c8d67b6b7e30fd63b3b75aa91a99ff303b", owner="shadexternals", path="zarchive" },
 { name="ext-zlib-ng", ref="fd0d263cedab1a136f40d65199987e3eaeecfcbd", owner="shadps4-emu", path="zlib-ng" },
 { name="zstd", ref="5c7b7bad26808e6b40ac3b3d0075466e27738a9d", owner="shadexternals", path="zstd" },
 { name="zydis", ref="120e0e705f8e3b507dc49377ac2879979f0d545c", owner="zyantific", path="zydis" },
 { name="zycore-c", ref="38d4f0285e6157ee840ea82a9b90aba71c8a705d", owner="zyantific", path="zydis/dependencies/zycore" },
}
for i, s in ipairs(externals) do
  si = 100 + i
  if s.url then
    print(string.format("Source%d: %s#/%s-%s.tar.gz", si, s.url, s.name, s.ref).."\n")
  else
    print(string.format("Source%d: https://github.com/%s/%s/archive/%s/%s-%s.tar.gz", si, s.owner, s.name, s.ref, s.name, s.ref).."\n")
  end
  print(string.format("Provides: bundled(%s)", s.name).."\n")
end
function print_setup_externals()
  for i, s in ipairs(externals) do
    si = 100 + i
    local strip = s.strip or 1
    print(string.format("rm -rf externals/%s && mkdir -p externals/%s\n", s.path, s.path))
    print(string.format("tar -xzf %s --strip-components=%d -C externals/%s\n", rpm.expand("%{SOURCE"..si.."}"), strip, s.path))
  end
end
}

Conflicts:      %{_name}
Provides:       %{_name} = %{version}-%{release}
ExclusiveArch:  aarch64

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  python3
BuildRequires:  pkgconfig
BuildRequires:  desktop-file-utils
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
BuildRequires:  libusb1-devel
BuildRequires:  systemd-devel
BuildRequires:  libuuid-devel

Requires:       vulkan-loader
Recommends:     mesa-vulkan-drivers

%description
shadPS4 is an early PlayStation 4 emulator. This build adds native Linux
aarch64 support: guest x86-64 code runs through an embedded box64 dynarec
instead of requiring an x86-64 host.

%prep
%autosetup -p1 -n shadPS4-%{commit}
%{lua: print_setup_externals()}
# ffmpeg-core derives the prebuilt archive name from git; feed it offline.
sed -i '/^execute_process(/,/OUTPUT_STRIP_TRAILING_WHITESPACE)/c set(FFMPEG_GIT_SHA %{ffmpeg_sha})' \
  externals/ffmpeg-core/CMakeLists.txt
mkdir -p %{__cmake_builddir}/externals
cp %{SOURCE1} %{__cmake_builddir}/externals/ffmpeg-%{ffmpeg_sha}.zip

%build
%cmake -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DENABLE_UPDATER=OFF \
  -DENABLE_DISCORD_RPC=ON
%cmake_build

%install
install -Dpm0755 %{__cmake_builddir}/%{_name} %{buildroot}%{_bindir}/%{_name}
install -Dpm0644 src/dist/net.shadps4.shadPS4.desktop \
  %{buildroot}%{_datadir}/applications/net.shadps4.shadPS4.desktop
install -Dpm0644 src/resources/%{_name}.png \
  %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/net.shadps4.shadPS4.png
desktop-file-validate %{buildroot}%{_datadir}/applications/net.shadps4.shadPS4.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/%{_name}
%{_datadir}/applications/net.shadps4.shadPS4.desktop
%{_datadir}/icons/hicolor/512x512/apps/net.shadps4.shadPS4.png

%changelog
* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.22.0^24.git.cc8e058-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.22.0^24.git.cc8e058-1
- Update to commit cc8e0583ecf37cfe1f6c48934e055ba8bda1196c

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.22.0^23.git.e1fd963-1
- Update to commit e1fd963a7da6361ef5e4c51b20283dc28777360b

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.22.0^23.git.f48aa83-1
- Update to commit f48aa836763b72cea6f7cd86a4557204e43343ea

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.22.0^23.git.b485cad-1
- Update to 0.22.0

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^23.git.620a7e1-1
- Update to commit 620a7e1348746cca129265ced1e489e5c127bc5a

* Tue Dec 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^23.git.e2481d4-1
- Update to commit e2481d4d6d130297877919270f458fbc2b470e99

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^23.git.6e1902d-4
- Rebased 0001-native-aarch64-box64.patch onto shadPS4 6e1902d (kernel exec loader rewrite): HLE expor
- spec bumped to 6e1902d and boost-pfr bundled. Patch applies at fuzz 0, the patched tree compiles and
- no game was run

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^23.git.6e1902d-3
- Update to commit 6e1902d9fd6176739b22c131e49d5584014f6fac
- Rebase aarch64 patch onto kernel exec loader
- Bundle boost-pfr
- Match upstream guest TSC scale API

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^22.git.ee3d2d2-3
- Update to commit ee3d2d2aa078d7970f2cfae466f6a04a90771d30

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^21.git.9c7b738-3
- Update to commit 9c7b73828ba60463ed0d81ce05f04aea9b60396c

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^20.git.e771049-3
- Update to commit e771049b94e75517dbb8504ed159b0dce81f33b6

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^19.git.8317cf4-3
- Update to commit 8317cf44e0ac0a8f2bcde36f369ede568a1bc5a1

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^18.git.676ea57-3
- Fix build after pthread host context split

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^18.git.676ea57-2
- Update to commit 676ea577a6b4c783d1543991050b37ef86a75609

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^17.git.06bff4f-2
- Update to commit 06bff4f21d8894a58db7b0205a1eb8f10e95835f
- Rebase aarch64 patch onto core/memory split
- Guard x86 pause in sx_lock

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^16.git.62434bd-2
- Update to commit 62434bde858c385dcae1d00661f02395509b4039

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^15.git.e94b979-2
- Update to commit e94b9798bc52e2454aac07a99dec39fb248a52ea

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^14.git.0256d9e-2
- Update to commit 0256d9e11c97938e0c2b2ea58bc93d8c7f3fbafb

* Thu Nov 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^13.git.0579998-2
- Update to commit 0579998122d99fbd0cc0f371e096d210be3440bc

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^12.git.5c3b691-2
- Update to commit 5c3b6910b99ea4e4d019533490137fe80e400306

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^11.git.bbc020e-2
- Update to commit bbc020e5d0fcc959a4fe5bd9cdaa0205b0edf405

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^10.git.264d6b7-2
- Update to commit 264d6b71d8671a429ad2c9d1a281e18558fb9693

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^9.git.443b954-2
- Update to commit 443b954bea3e8fef664dcc96252a3390f614bf06

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^8.git.741d9b7-2
- Update to commit 741d9b75fd87104ae2f81e4443ffc5433828eebf

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^7.git.7c0b846-2
- Update to commit 7c0b846d0579c7c13b4c2d76032227b68615d068

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^6.git.143b58a-2
- Update to commit 143b58aa48bfe5ad170d45bbae14b257a240777a

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^5.git.312cfba-2
- Update to commit 312cfbae77821627aa511bdee8717e1b7c3c9a23

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^4.git.f3687cc-2
- Define guest TSC multiplier in aarch64 patch

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^4.git.f3687cc-1
- Update to commit f3687cc400d77736b2a7ef1904a1302e17f9441b

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^3.git.abe42da-1
- Update to commit abe42da9e09a86a5963f5d8699fb0d6151d3c6c2

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 1:0.21.0^2.git.b97bafa-1
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^2.git.b97bafa-1
- Update to commit b97bafa353d868fe189955491ed38776b3518ed5

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^1.git.e2991c4-1
- Update to commit e2991c4692c17fec5704f2223bb3915c09176d64

* Sat Oct 31 2026 Lachlan Marie <lchlnm@pm.me> - 0.21.0^0.git.860d73b-1
- Update to 0.21.0

* Fri Oct 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^11.git.1d8004a-1
- Update to commit 1d8004a22feb0d5cc58828bac066018e80b6d73f

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^10.git.0614ce3-1
- Update to commit 0614ce324be092791b758d79f93d9f1ca5b10a81

* Tue Oct 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^9.git.3eecea9-1
- Update to commit 3eecea94ddaca360b19f4b800523b609a8b2ffcc

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^8.git.2cdefaa-1
- Update to commit 2cdefaa1298c6e4ece6c74bd84e90f3906282d51

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^7.git.810d977-1
- Update to commit 810d9777d13d1bda9bdb3d3c6254b40930b97ab7

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^6.git.396c2a0-1
- Update to commit 396c2a09a38d22eaa02aab32c1967263dceab95f

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^5.git.0918faa-1
- Update to commit 0918faa0255e9816b795b62c9b09eaea51a1bc5e

* Wed Oct 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^4.git.c1b2655-1
- Update to commit c1b26558352b863f80142256e4df38585aa7d727

* Tue Oct 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^3.git.8d50471-1
- Update to commit 8d50471b7dc141dd700b51276b8edd1f293bce26

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^2.git.0ebea15-1
 - Update to commit 0ebea15c24253b60f514fc37a348dabc8d0bcb90

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^1.git.e6c79a5-1
 - Update to commit e6c79a5fe0ea2f3d03fcb9c5c50cf61af063f3f5

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.20.0^0.git.626f3ac-1
- Update to 0.20.0
- Rebase native-aarch64-box64 patch

* Sun Oct 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.0^2.git.443f022-1
- Update to commit 443f022450f6857256e780daa3d5a14029a748f7

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.0^1.git.06e813f-1
- Update to commit 06e813ff8c8e2a6d81b02cabfcc9543c3debf78e

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 0.19.0^0.git.0fe263a-1
- Update to 0.19.0

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^10.git.e35735c-1
- Update to commit e35735c2edfdc97c8f48f0bd10307c2818464423

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^9.git.4cbd23e-1
- Update to commit 4cbd23ef6d7990badeef5668462b00e874b9ade4

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^8.git.bcf083f-1
- Update to commit bcf083f04429a133d88c9555ee6d5c5653199732

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^7.git.e518a65-1
- Update to commit e518a65157b04d0cefec9930e31a86c5685af28e

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^6.git.282f644-1
- Update to commit 282f64454bc60faa6af633145d58bba9acc549e0

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^5.git.41c0fca-1
- Update to commit 41c0fca5e7f33a3e7f94757572da022030788ae3

* Wed Sep 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^4.git.ca89b01-1
- Update to commit ca89b01791b4cab862514bbcf86e6422070c240a

* Wed Sep 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^3.git.eeecd10-1
- Update to commit eeecd103f648572b249b422e759e76799274b34c

* Tue Sep 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^2.git.00b0aca-1
- Update to commit 00b0acaa561e1a694c1ad6f79276ac774461cb49

* Mon Sep 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.0^1.git.4621b6a-1
- Update to commit 4621b6a1f486dc1f982d525a2fcec0f68f01c30b

* Sun Sep 20 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.20.277.671.9.2357.392.9339.89.8.8^0.git.4a151b8-1
- Update to 4.2026.09.20.277.671.9.2357.392.9339.89.8.8

* Sat Sep 19 2026 lm <lchlnm@pm.me> - 1
- Skip block re-validation for immutable text segments
- Cheaper fault handling inside JIT code
- Rebase on upstream 42c555b

* Fri Sep 18 2026 Lachlan Marie <lchlnm@pm.me> - 4.2026.09.18.42.555.7.5.0678.531.7.4.505560.0.8^0.git.42c555b-1
- Update to 4.2026.09.18.42.555.7.5.0678.531.7.4.505560.0.8

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 0.18.0^1.git.ba74702-1
- Initial package
- Native aarch64 port via box64 dynarec as patch on upstream
