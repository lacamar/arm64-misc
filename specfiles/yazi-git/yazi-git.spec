%undefine __brp_mangle_shebangs

%global bumpver 22
%global _name yazi
%global tag 26.9.1
%global commit 7bce957fa27c35bee3f83fc94e920beeb9849e5b
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name: %{_name}-git
Version: %{tag}^%{bumpver}.git.%{shortcommit}
Release: 2%{?dist}
Conflicts: %{_name}
Provides: %{_name} = %{version}-%{release}

Summary: Blazing fast terminal file manager written in Rust, based on async I/O
URL: https://yazi-rs.github.io/
Source0: https://github.com/sxyazi/%{_name}/archive/%{commit}/%{_name}-%{commit}.tar.gz

License: MIT AND (MIT OR Apache-2.0) AND NCSA AND Unicode-3.0 AND (0BSD OR MIT OR Apache-2.0) AND Apache-2.0 AND ISC AND (Apache-2.0 OR BSL-1.0) AND (Apache-2.0 OR MIT) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND BSD-2-Clause AND BSD-3-Clause AND (BSD-2-Clause OR Apache-2.0 OR MIT) AND (BSD-3-Clause OR Apache-2.0) AND BSL-1.0 AND CC0-1.0 AND (CC0-1.0 OR Apache-2.0) AND ISC AND (MIT OR Apache-2.0 OR BSD-1-Clause) AND (MIT OR Apache-2.0 OR CC0-1.0) AND (MIT OR Apache-2.0 OR LGPL-2.1-or-later) AND (MIT OR Apache-2.0 OR Zlib) AND (MIT OR Zlib OR Apache-2.0) AND MPL-2.0 AND (Unlicense OR MIT) AND Zlib AND (Zlib OR Apache-2.0 OR MIT)

BuildRequires: cargo
BuildRequires: cargo-rpm-macros
BuildRequires: mold

%description
Yazi (means "duck") is a terminal file manager written in Rust, based on non-blocking async I/O.

%prep
%autosetup -n %{_name}-%{commit}
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml
sed -i '1i #![feature(slice_split_once)]' yazi-{fs,runner,shared,vfs}/src/lib.rs
sed -i '1i #![feature(vec_try_remove)]' yazi-core/src/lib.rs
sed -i 's/let mut stack = Vec::with_capacity(self.ops.len());/let mut stack: Vec<bool> = Vec::with_capacity(self.ops.len());/' yazi-shared/src/condition.rs

%build
%global build_rustflags %{build_rustflags} -Clink-arg=-fuse-ld=mold
export VERGEN_GIT_SHA=%{shortcommit}
export CARGO_PROFILE_RPM_LTO=thin CARGO_PROFILE_RPM_CODEGEN_UNITS=16
%cargo_build -- --ignore-rust-version

%install
install -Dm755 target/rpm/ya %{buildroot}%{_bindir}/ya
install -Dm755 target/rpm/yazi %{buildroot}%{_bindir}/yazi

install -Dm644 assets/logo.png \
  %{buildroot}%{_datadir}/icons/hicolor/1024x1024/apps/yazi.png

install -Dm644 assets/yazi.desktop \
  %{buildroot}%{_datadir}/applications/yazi.desktop

%files
%license LICENSE LICENSE-ICONS
%doc README.md CODE_OF_CONDUCT.md CONTRIBUTING.md

%{_bindir}/ya
%{_bindir}/yazi

%{_datadir}/icons/hicolor/1024x1024/apps/yazi.png
%{_datadir}/applications/yazi.desktop


%changelog
* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 26.9.1^22.git.7bce957-2
- Update to commit 7bce957fa27c35bee3f83fc94e920beeb9849e5b

* Thu Dec 31 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^21.git.adeca34-2
- Update to commit adeca345947c414e9d33940e742d43725bf05071

* Wed Dec 30 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^20.git.c462688-2
- Update to commit c462688f114c12177d4f6e91896001e4b635d87c

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^19.git.e6de697-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^19.git.e6de697-1
- Update to commit e6de69750c878d626c079f191f30904db95efff2
- Fix build with Rust 1.100

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.1c46bfb-1
- Update to commit 1c46bfbb6a39db1364c96661c47e79a1b739abf0

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.cc02615-3
- Drop anda-srpm-macros build dependency

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.cc02615-2
- Build with --ignore-rust-version

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.cc02615-1
- Update to commit cc02615c7cfba9371273e16b911bfa0776f55a16

* Sat Dec 12 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.9d3e1b4-1
- Update to commit 9d3e1b480ed8e6ddc82a5f500df0d5a9c940dff6

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^18.git.6851a82-3
- Update to commit 6851a829d1ee5278e00fd70c82d9de0b1d9897c0

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^17.git.d827362-3
- Update to commit d827362816782cba518c6bba9a8c7bec95b8a982

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^16.git.7edd4cc-3
- Update to commit 7edd4cc24198dca17c6aae3562c106909e32943a

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^15.git.e234588-3
- Update to commit e234588a57304c956864200ac0d306e1f247c748

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^14.git.59fb321-3
- Update to commit 59fb32105725453098c544cc27eda3fd4db8dd20

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^13.git.a7293f9-3
- Update to commit a7293f97cf75afaff198bce716b75807f57e3389

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^12.git.af68506-3
- Update to commit af6850648e34bb9276d08965e1886fe8497c0734

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^11.git.d5e4beb-3
- Use thin LTO to fit COPR timeout

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^11.git.d5e4beb-2
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^11.git.d5e4beb-2
- Update to commit d5e4beb6b5212c28d1026d8e7d4ae985dcf174cb

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^10.git.b4f0d12-2
- Update to commit b4f0d123952e52c4dafe874178de2b34c82f1ab2

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^9.git.ec4ce8f-2
- Update to commit ec4ce8f27d7a34045791606ebe83b0795defe4b6

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^8.git.40a9142-2
- Update to commit 40a91421893bfd1ae02ef7a55afd41f886558d8c

* Tue Oct 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^7.git.7c45837-2
- Update to commit 7c45837d553b6cb8032bd7fec2106fdb628e4017

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^6.git.9561890-2
 - Update to commit 9561890a4fff608a2c435f7ea001af79a32b0ad3

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^5.git.d6632d0-2
 - Update to commit d6632d05c77683110256cd72f50d2fa2c7621f36

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^4.git.22897a6-2
 - Update to commit 22897a64e23530ce7d3bee6c2ad3f356cf8e68e9

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^3.git.fde2234-2
 - Update to commit fde22349ed90608083798294e2129e44c6b9222a

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^2.git.5d90049-2
 - Update to commit 5d9004952a92f020d361c217ecdcf7adb75476ed

* Tue Sep 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^1.git.0ea4c5d-2
 - Update to commit 0ea4c5d9ef75d7165c2e3b4eb8d713fc11f26c96

* Mon Sep 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.9.1^0.git.112aece-2
 - Update to 26.9.1

* Sun Sep 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^71.git.112aece-2
 - Update to commit 112aeceac8e70c73d7a752976d9af7fc83f148bd

* Sat Sep 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^70.git.014426f-2
 - Update to commit 014426fd8535b8b99e0be7edd3dc7c05e21d1a44

* Fri Sep 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^69.git.9203fd2-2
 - Update to commit 9203fd2604f867ab5ec18f24203b918975c4c00a

* Thu Aug 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^68.git.faa20df-2
 - Update to commit faa20dfb9bebe02dc38549ac7b95d5e480db3581

* Tue Aug 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^67.git.aa22227-2
 - Update to commit aa22227b5dd8e146c2af658460c09b5e516765f9

* Tue Aug 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^66.git.9129ffd-2
 - Update to commit 9129ffde6bd72524300031e63dd2349a96c935b0

* Sun Aug 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^65.git.fef23f3-2
 - Update to commit fef23f38f7c0e53a9afab485a6f63ca6cf37fc38

* Fri Aug 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^64.git.e33cee2-2
 - Update to commit e33cee2098dc42beaaad1e52f4a2b44e36ff5746

* Fri Aug 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^63.git.25d6bd1-2
 - Update to commit 25d6bd19a9b30acbef84c03110e30a0a631c0737

* Mon Aug 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^62.git.6be3742-2
 - Update to commit 6be37429801e86b06ceaee0e3fb5a28ba9ecb4a6

* Sun Aug 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^61.git.94abcfa-2
 - Update to commit 94abcfa92f4ad3f0a1aef6c1ea083cfb8aa6c8c2

* Fri Aug 14 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^60.git.caa7797-2
 - Update to commit caa7797eb9e344a478b3a9f8772e0202328aeb0f

* Fri Aug 14 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^59.git.fca0427-2
 - Update to commit fca0427bd00d98d3e6b7e0092ee443f8668b5c7c

* Thu Aug 13 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^58.git.f585b9b-2
 - Update to commit f585b9b94c8c85a6e795a94fe22e6b907093efa3

* Wed Aug 12 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^57.git.fe95035-2
 - Update to commit fe95035cf319a8378618ac23cd4260918c96219a

* Wed Aug 12 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^56.git.3a1f1ab-2
 - Update to commit 3a1f1ab74fc76d815298416b43c145a637fd7d06

* Wed Aug 12 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^55.git.5ab58e3-2
 - Update to commit 5ab58e3029c023ca1ae4bd788716b3da927fb525

* Tue Aug 11 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^54.git.7595a1c-2
 - Update to commit 7595a1c573b30006ec56a030077daeb95de99146

* Mon Aug 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^53.git.da27504-2
 - Update to commit da275048513f3d5b91c9bf797ca82581bf8d50fd

* Sat Aug 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^52.git.9d5541d-2
 - Update to commit 9d5541d627bc65bbabae6f8b354db6af84b534f0

* Fri Aug 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^51.git.f42a0df-2
 - Update to commit f42a0df4df829b3c774e8f6dd03e10353269a23b

* Wed Aug 05 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^50.git.689e0e3-2
 - Update to commit 689e0e3319aa1ce3fd73d29e2e96cc538488392c

* Wed Aug 05 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^49.git.9110342-2
 - Update to commit 9110342eab28e445313b565156c6fda1a5cc98a0

* Mon Aug 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^48.git.bfa01e5-2
 - Update to commit bfa01e56da0b7ab63161bd9605cb77000e864603

* Sun Aug 02 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^47.git.434c4de-2
 - Update to commit 434c4defb99d5a94db0f828ee9e3ffd3156a9be2

* Sat Aug 01 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^46.git.c10aaa8-2
 - Update to commit c10aaa8299cb8ca31428d8eb74e66eee06eca09c

* Sat Aug 01 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^45.git.e4061f3-2
 - Update to commit e4061f38d095c4aacfd5017881183846b6c62da8

* Fri Jul 31 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^44.git.88f7b7c-2
 - Update to commit 88f7b7cfb48b0e9295e82241b51c994d65edb047

* Thu Jul 30 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^43.git.99db84e-2
 - Update to commit 99db84e3e255dae7acd51a5765f5f23de2341fe1

* Wed Jul 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^42.git.319f90e-2
 - Update to commit 319f90e0eab185a231eef5562215ba322e320286

* Tue Jul 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^41.git.e58022b-2
 - Update to commit e58022b9aafc8dabf586e2cc29b79a230071716f

* Tue Jul 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^40.git.1d73a20-2
 - Update to commit 1d73a2098e502a541421cba5b881027e9a4cbcd0

* Mon Jul 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^39.git.cd6e616-2
 - Update to commit cd6e61666d14d49b12a112d78f1b6b260c29d73a

* Sun Jul 26 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^38.git.e7fa4d2-2
 - Update to commit e7fa4d215ae0773e6a60b04ea7aa7aae0d6beaf7

* Sun Jul 26 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^37.git.d30866d-2
 - Update to commit d30866dbb22e9ee50226bb65c6cec72dbce5ad98

* Fri Jul 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^36.git.58f1013-2
 - Update to commit 58f1013348c969538352e3105f58e8d8e870a092

* Wed Jul 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^35.git.9accf92-2
 - Update to commit 9accf929f47e11dc4b0a7b574308b945301165ca

* Tue Jul 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^34.git.6aa7559-2
 - Update to commit 6aa75594dbea287001c823853235e6a4f9d45997

* Sun Jul 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^33.git.60d9460-2
 - Update to commit 60d94608cb050f68c5ce85b7e236f0e5b121538d

* Thu Jul 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^32.git.52640fc-2
 - Update to commit 52640fcecea337d2a17307201f71fd4a7c7a61b0

* Mon Jul 13 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^31.git.b25ae9f-2
 - Update to commit b25ae9f82d415da7fbd4d4e4b09397a194540a09

* Mon Jul 13 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^30.git.ddc6632-2
 - Update to commit ddc6632505064ab8b393e247a19b62a4668ed9eb

* Mon Jul 13 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^29.git.6d84921-2
 - Update to commit 6d84921e7004eb8d49ba13a4acc97c6cfeb094b4

* Thu Jul 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^28.git.dbb0cc0-2
 - Update to commit dbb0cc0d556d73935ebdc1e3d61a2a8aa27059d2

* Tue Jul 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^27.git.aa850f9-2
 - Update to commit aa850f9a3bece5fa353b45adea9eee59fc7e6996

* Mon Jul 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^26.git.c92c4ab-2
 - Update to commit c92c4aba884c16d318a92f6bc0517ee0d2bcc414

* Thu Jul 02 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^25.git.b8ceaea-2
 - Update to commit b8ceaea9407b96a05eafbb752a877290ad50317b

* Sun Jun 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^24.git.21550a7-2
 - Update to commit 21550a7eb5086ba34f8eabf8aaab85f601d34a74

* Sun Jun 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^23.git.b23ad81-2
 - Update to commit b23ad8114d9a4f08f247832fad59a03316278241

* Sat Jun 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^22.git.39527f4-2
 - Update to commit 39527f488f6514a13d0edd88a94147931ddcbb2a

* Fri Jun 26 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^21.git.bf12743-2
 - Update to commit bf1274315dbcef858b46a55f212cfa34b916c3d3

* Thu Jun 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^20.git.ef654f4-2
 - Update to commit ef654f442060c3a4feae6d89f8b9ddf300d54ecc

* Tue Jun 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^19.git.581886a-2
 - Update to commit 581886a3552e9e9ea0b3f7bc173f7127ecfd6a22

* Sun Jun 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^18.git.4f45ddb-2
 - Update to commit 4f45ddb514c3db558da0c5fffabaaa44f18cc18e

* Sat Jun 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^17.git.0ba1811-2
 - Update to commit 0ba1811af39e26fa3a8b78059a1e9bf053d0eb30

* Sat Jun 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^16.git.ef5db6e-2
 - Update to commit ef5db6e257134963a52ca2e43a5b3ada4caaf7fe

* Sat Jun 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^15.git.84a5be0-2
 - Update to commit 84a5be0b6a05464b2601f6194c74c0ea8160e6a9

* Fri Jun 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^14.git.ab8d634-2
 - Update to commit ab8d634f8e8a1f1d45d91f19942efb41bb93ab2e

* Fri Jun 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^13.git.85132ff-2
 - Update to commit 85132ff343327c8873117e5e3588857e3e22b66d

* Thu Jun 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^12.git.446a572-2
 - Update to commit 446a5721bf5c607e67e92e44b461f7fd4c62f488

* Wed Jun 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^11.git.f1e93d7-2
 - Update to commit f1e93d7f528b22fdeaf66b198c73e32a7040a90c

* Thu Jun 11 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^10.git.9b920ed-1
 - Update to commit 9b920ed2e3ebc126cf8ba3e51acfc5be8b8cbf56

* Wed Jun 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^9.git.07a5deb-1
 - Update to commit 07a5deb1095321917e172770fc1630a57dedce52

* Wed Jun 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^8.git.9cfeb67-1
 - Update to commit 9cfeb67db70241992bad181c3969dbae5f5fd019

* Sun Jun 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^7.git.f6113d3-1
 - Update to commit f6113d386539a07d4ae23d24595e603bc0be0343

* Sat Jun 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^6.git.ea7fa21-1
 - Update to commit ea7fa2127cc032b669a4825157ace244f06cf31c

* Wed Jun 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^5.git.8e80798-1
 - Update to commit 8e80798984864799cd72b3625b21edc33b1ba1e5

* Sun May 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^4.git.247f925-1
 - Update to commit 247f925e532236aa4e0dc6ac1a3e0a0263083ce6

* Sat May 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^3.git.92b9ea3-1
 - Update to commit 92b9ea37945ed128a79ea96d58e182d9d09b7fd1

* Fri May 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^2.git.3968c47-1
 - Update to commit 3968c4799cde1d97af3ad512acc33ea891298da5

* Wed May 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.1.22^1.git.aa52643-1
 - Update to commit aa526434f00bb44e2e902d9a4ac5f810da1018b9

* Sat Dec 27 2025 Owen Zimmerman <owen@fyralabs.com>
- Initial commit
