%global bumpver 0
%global _name box64
%global tag 0.4.6

%global commit 585183f5d39a8d19a62ca65f8f7ac8d5acda6703
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           %{_name}-git
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        1%{?dist}
Conflicts:      %{_name}
Provides:       %{_name} = %{version}-%{release}
Summary:        Linux userspace x86_64 emulator with a twist, targeted at ARM64

%global common_description %{expand:
Box64 lets you run x86_64 Linux programs (such as games) on non-x86_64 Linux
systems, like ARM (host system needs to be 64-bit little-endian).}

License:        MIT
URL:            https://box86.org
Source0:        https://github.com/ptitSeb/%{_name}/archive/%{commit}/%{_name}-%{shortcommit}.tar.gz

BuildRequires:  cmake
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl-podlators
BuildRequires:  systemd-rpm-macros
BuildRequires:  alternatives
BuildRequires:  desktop-file-utils

ExclusiveArch:  aarch64
%global __requires_exclude_from ^%{_bindir}/box64-bash$
%global __provides_exclude_from ^%{_bindir}/box64-bash$

Requires:       alternatives
Requires:       %{_name}-data = %{version}-%{release}
Recommends:     %{name}-binfmts = %{version}-%{release}
Requires(post): %{_sbindir}/update-alternatives
Requires(postun): %{_sbindir}/update-alternatives

%description    %{common_description}

%package        data
Provides:       box64-data = %{version}-%{release}
Summary:        Common files for %{_name}
BuildArch:      noarch
%description    data %{common_description}

This package provides common data files for box64.

%package        binfmts
Conflicts:      box64-binfmts
Provides:       box64-binfmts = %{version}-%{release}
Summary:        binfmt_misc handler configurations for box64

%description    binfmts %{common_description}

This package provides binfmt_misc handler configurations to use box64 to
execute x86_64 binaries.

%package        asahi
Conflicts:      box64-asahi
Provides:       box64-asahi = %{version}-%{release}
Summary:        Apple Silicon version of box64

Requires:       %{_name}-data = %{version}-%{release}
Requires(post): %{_sbindir}/update-alternatives
Requires(postun): %{_sbindir}/update-alternatives

%description    asahi %{common_description}

This package contains a version of box64 targeting Apple Silicon systems using
a 16k page size.

%prep
%autosetup -p1 -n %{_name}-%{commit}

# Remove prebuilt libraries
rm -r x64lib

# Fix encoding
sed -i 's/\r$//' docs/*.md

# Fix install paths
sed -i 's:/etc/binfmt.d:%{_binfmtdir}:g' CMakeLists.txt

%build
%global common_flags -DARM_DYNAREC=ON -DNOGIT=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo -DBOX32=ON -DBOX32_BINFMT=ON -DBOX32_FMT=ON

# Apple Silicon
%cmake %{common_flags} -DM1=ON
%cmake_build
cp -p %{__cmake_builddir}/%{_name} %{_name}.asahi
rm -r %{__cmake_builddir}

%cmake %{common_flags} -DNO_LIB_INSTALL=ON -DARM64=ON
%cmake_build

# Build manpage
pod2man --stderr docs/%{_name}.pod > docs/%{_name}.1

%install
%cmake_install

# Install manpage
install -Dpm0644 -t %{buildroot}%{_mandir}/man1 docs/%{_name}.1

desktop-file-validate %{buildroot}%{_datadir}/applications/box64-configurator.desktop

mv %{buildroot}%{_bindir}/%{_name} %{buildroot}%{_bindir}/%{_name}.aarch64
touch %{buildroot}%{_bindir}/%{_name}
chmod +x %{buildroot}%{_bindir}/%{_name}
install -Dpm0755 -t %{buildroot}%{_bindir} \
  %{_name}.asahi tests/box64-bash

%post
%{_sbindir}/update-alternatives --install %{_bindir}/%{_name} \
  %{_name} %{_bindir}/%{_name}.aarch64 10

%postun
if [ $1 -eq 0 ] ; then
  %{_sbindir}/update-alternatives --remove %{_name} %{_bindir}/%{_name}.aarch64
fi

%post asahi
%{_sbindir}/update-alternatives --install %{_bindir}/%{_name} \
  %{_name} %{_bindir}/%{_name}.asahi 200

%postun asahi
if [ $1 -eq 0 ] ; then
  %{_sbindir}/update-alternatives --remove %{_name} %{_bindir}/%{_name}.asahi
fi

%files
%ghost %{_bindir}/%{_name}
%{_bindir}/%{_name}.aarch64
%{_bindir}/box64-configurator
%{_bindir}/box64-bash

%files asahi
%ghost %{_bindir}/%{_name}
%{_bindir}/%{_name}.asahi
%{_bindir}/box64-bash

%files data
%license LICENSE
%doc README.md
%doc %lang(cn) README_CN.md
%doc %lang(uk) README_UK.md
%doc docs/*.md docs/img
%{_mandir}/man1/box64.1*
%config(noreplace) %{_sysconfdir}/box64.box64rc
%{_datadir}/applications/box64-configurator.desktop

%files binfmts
%{_binfmtdir}/box32.conf
%{_binfmtdir}/box64.conf

%changelog
* Thu Dec 31 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.6^0.git.585183f-1
- Update to 0.4.6

* Wed Dec 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^74.git.da7b268-2
- Update to commit da7b2685679f678a01fe9bdcf5e8159e97ac8b3c

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^73.git.e273803-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^73.git.e273803-1
- Update to commit e2738036495d00516e805ff6430075d83ec78b87

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^72.git.f6182e5-1
- Update to commit f6182e5aafc5ebb8e29d0e52f437e1a62e095b3f

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.1ae1ea7-1
- Update to commit 1ae1ea7e1b17f6a82cfafd98f76ec03537239476

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.37a6acf-1
- Update to commit 37a6acf7ad84c411861ce776d7dd145f2c53784d

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.526c317-2
- Restored the idescriptor 0.6.2-6 fix (no anda-srpm-macros)
- COPR 11574459 passed all 8 chroots. Reran the rpcs3-git smoke test: the installed-version check stil
- the -2 binary runs with unpacked Qt 6.12 libraries. Owner must remove those packages and upgrade
- Rebased 0001-native-linux-aarch64.patch onto a3a0167 and set bumpver to 7 so the new version sorts n

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.526c317-1
- Update to commit 526c317621afb3b3eecda2cf57cef76706a341c7

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.9093835-1
- Update to commit 909383569757d3fcac67df4b38ee9888f08ef5bf

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.b954f7d-1
- Update to commit b954f7d9fb1667329198e9b2f34c37b4df55cc0a

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.12e64ac-2
- Update element-desktop to 1.12.38
- make the pnpm store download resumable, stop the pnpm self-download, and remove the matrix-js-sdk sy
- sort the python-findmy changelog so just test passes
- Rebased 0003-render-color-managed-gpu-hdr.patch onto swayimg ea7f7053 (avif/jxl/png/webp first-frame
- Updated niri-git to 042784b7 and regenerated 7 patches (session-management, wp-protocols, pr4118, pr
- Update xdg-desktop-portal to 1.22.2-1. Rebased the rejected hunks in pr-1938.patch (dex_init after e
- Limit cass to aarch64 with ExclusiveArch and bump to 0.12.0-2. Build 11561073 failed only in the x86
- all 4 aarch64 chroots passed. No new COPR build was run
- Skip fedora-43-x86_64 for credentialsd with a conditional ExcludeArch (f43 has blueprint-compiler 0.
- the fedora-43-aarch64 directive is kept
- release 0.4.0-11
- not rebuilt in COPR
- Fixed the x86_64 COPR failure of foot: in foot-tabs.patch, set_hover() could read row before sidebar
- scenefx: exclude x86_64 on Fedora 43, which has wlroots 0.19.3 while scenefx 0.5 needs >= 0.20
- release 0.5-4
- Update foot to 1.29.0 and rebase the five downstream patches affected by the new term_init arguments
- strip --tab from the argv that spawn-terminal reuses, with a test
- niri-git updated to d9656a7b and smithay ac5991ed
- pr4118 and color-management patches regenerated
- pr4001 dropped because upstream implements pointer warp (upstream rejects warps while the pointer is
- bumpver 39 for upgrade ordering. No full RPM or COPR build was run
- Rebased patch 0003 onto swayimg 646c233 (lazy buffer allocation), bumped the spec to 5.7^3.git.646c2

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.12e64ac-1
- Update to commit 12e64ac95ea6559fe17704301b20c9a7032398f7

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.9154ede-1
- Update to commit 9154ede07f25e62a19e04fdacd7442b70b365925

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.14bc474-1
- Update to commit 14bc4749249148a1c83de22016838ef5b3bb5da9

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.860de4a-1
- Update to commit 860de4ad24be101b1870a272bca6b0bb662d15bb

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.4a7c358-1
- Update to commit 4a7c358a76b7cd5996f7d3597dc1b7f48ad38ec7

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.b1a1667-1
- Update to commit b1a16674c2717e300e09dc3f96ae12d2f954ea54

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.f79fa61-1
- Update to commit f79fa61cee715740eaf016782765dd0ed6a947e3

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.f95d1e6-1
- Update to commit f95d1e60230879be8e02d018d09b8f169208ff2e

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.3c3aa71-1
- Update to commit 3c3aa710ae1513dfb5fe51ab00b572cf26c10834

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.0df733f-1
- Update to commit 0df733f7490ced7ddbf7639df9ebbd1ac6f0bf6f

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^71.git.2efc5e2-2
- Update to commit 2efc5e2daf62a74f8c26eaefc46fc03f4e65b5d9

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^70.git.76a690c-2
- Update to commit 76a690cf67ccdfd45900751873d972954001b12c

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^69.git.d4bb630-2
- Update to commit d4bb630a71000b904cea9a03d9e0643cb7535be5

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^68.git.f2de2e0-2
- Update to commit f2de2e0892b34506972b56f93008ec8b9e3cb4ea

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^67.git.4587782-2
- Update to commit 4587782c2d2bddf66346842243ce6c161a7f30eb

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^66.git.b0a203e-2
- Update to commit b0a203ef941a3bc201968494a70aab4d5446def6

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^65.git.ca9c41c-2
- Update to commit ca9c41cdd875c245808226af45367e8f59d3fc77

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^64.git.21cf1b4-2
- Update to commit 21cf1b4f98c5f0975b191bb2dea8e0961db2d46f

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^63.git.97ec724-2
- Update to commit 97ec7246add57bc21cb0636a4b80f3f3599119cd

* Thu Nov 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^62.git.c284358-2
- Update to commit c2843581ea6ea0e448cc792196c669216cf4db53

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^61.git.9d0e5b1-2
- Update to commit 9d0e5b1c0a3a8def60e63bdbda37ac9617d17bcb

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^60.git.5e5eb2a-2
- Update to commit 5e5eb2adbddb7841d37a612aafd85ac9e3220cd8

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^59.git.1d75642-2
- Update to commit 1d7564266933aa2b297a8e64bf7a656a819531cf

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^58.git.3de7e2a-2
- Update to commit 3de7e2a68038b52c331b2fa5ee817f8b7fe6fcc4

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^57.git.3e5a0b5-2
- Update to commit 3e5a0b5988435843a9a28534c08e97a2d34ed698

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^56.git.6f0df3e-2
- Update to commit 6f0df3efe29aedae73e516277ce9cb2378779960

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^55.git.27c8275-2
- Update to commit 27c8275d8295f521bb40faf920788ac5116dbfb0

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^54.git.83e26cf-2
- Update to commit 83e26cfb8e045b63fa0fce45dd6309e6111c1c8f

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^53.git.35c0983-2
- Update to commit 35c098362930aeff9f374a15505517df19ebdba4

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^52.git.7174c12-2
- Normalize spec for mx-rpm -U

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^52.git.7174c12-2
- Drop Epoch

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^52.git.7174c12-1
- Update to commit 7174c12d2b5f136fa52dfc323169d506a1687300

* Fri Nov 13 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^51.git.6441fcf-1
- Update to commit 6441fcfaeb69487039b0fd8cfb948c9e3f18c3d6

* Fri Nov 13 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^50.git.43c0465-1
- Update to commit 43c0465059171536225399df6fee40f0dbc259bb

* Fri Nov 13 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^49.git.52db1d0-1
- Update to commit 52db1d07ac8f198fd0bbef7e28f677116a688f3f

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^48.git.27a2d1f-1
- Update to commit 27a2d1f81df2c0166162cc859eafb61a178aa440

* Sat Oct 31 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^47.git.6dfbebd-1
- Update to commit 6dfbebd2d485efe1510db02a45ac0235c1f75ddc

* Fri Oct 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^46.git.07e9e5c-1
- Update to commit 07e9e5c34420b3116913b44e3f38a5c8f6f4e546

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^45.git.30d5c77-1
- Update to commit 30d5c77188fa9cf8bea7064d93ced554c3a34cde

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^44.git.11a20e3-1
- Update to commit 11a20e37c8f5996dfcd3b1f247a9b273e56ad189

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^43.git.74ee428-1
- Update to commit 74ee4280dbd3ea311808d7204e29ae5a6ff85517

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^42.git.a46ad9d-1
- Update to commit a46ad9dfe9db4c5c70c86ac9b4e9b5b737049cc9

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^41.git.420eda6-1
- Update to commit 420eda69ff51ab5d5a7cbc3dee2e70433be3411d

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^40.git.d96343f-1
- Update to commit d96343fbb1777458e4bc3adcd5a4b93c113fd245

* Tue Oct 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^39.git.ae3412c-1
- Update to commit ae3412c1bf9179b341996e18b656f11fd145f01e

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^38.git.66dafa5-1
 - Update to commit 66dafa53302efc771352a6f7b4ca74869dc8c276

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^37.git.27860e6-1
 - Update to commit 27860e6aee72dd33c2588d081652d6e9becc1089

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^36.git.b99d443-1
 - Update to commit b99d44309e3c0102bfff40d1d680b915f565eb1f

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^35.git.e296745-1
 - Update to commit e296745e8252520ad17708ccb13a6b6a42182719

* Sun Oct 11 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^34.git.c6a8c44-1
 - Update to commit c6a8c4472f74f9ad204d35195f084b5f996b12e3

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^33.git.a489cfe-1
 - Update to commit a489cfe7d03f6d57aa38580c157711fbfc69ed7a

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^32.git.6ece2e8-1
 - Update to commit 6ece2e87f2c4ef9bf2f759e255d36cf4730a06e3

* Tue Oct 06 2026 Lachlan Marie <lchlnm@pm.me> - 1:0.4.5.1^31.git.bc41dac-1
 - Update to commit bc41dacc8cd45353a5918e741170a9256afb4675
 - Add Epoch to fix version ordering
 - Ship box64-bash

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^30.git.50069bc-4
 - Update to commit 50069bcf69f62a780074cf8458c5339f00579a5a

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^29.git.e1eee08-4
 - Update to commit e1eee0855a8670a19dda3a586a8098231b2502bd

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^28.git.c61543e-4
 - Update to commit c61543e47b8a9d1720742186bfea205ad8a7ed35

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^27.git.ac9b13a-4
 - Update to commit ac9b13a54f59ddfa94a93d595720d0e9dc9a9b75

* Wed Sep 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.5.1^26.git.729c25d-4
 - Update to commit 729c25da67f520bf2a5957d66f5015e34391b86b
