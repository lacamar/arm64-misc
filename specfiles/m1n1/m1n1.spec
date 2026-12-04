%global debug_package %{nil}
%global buildflags RELEASE=1 LOGO=fedora

%global fatfs_commit 38b3a7950bf0e765e34286d1dfe76c519ee347e2

%global _description %{expand:
m1n1 is the bootloader developed by the Asahi Linux project to bridge the Apple
(XNU) boot ecosystem to the Linux boot ecosystem.}

%global srcversion 2.0.1

Name:           m1n1
Version:        %(echo '%{srcversion}' | tr '-' '~')
Release:        101%{?dist}
Summary:        Bootloader and experimentation playground for Apple Silicon

License:        GPL-2.0-or-later AND CC0-1.0 AND OFL-1.1-RFN AND Zlib AND (BSD-2-Clause OR GPL-2.0-or-later) AND (BSD-3-Clause OR GPL-2.0-or-later) AND MIT AND (MIT OR Apache-2.0)
URL:            https://github.com/AsahiLinux/m1n1
Source:         %{url}/archive/v%{srcversion}/%{name}-%{srcversion}.tar.gz
Source:         https://github.com/rafalh/rust-fatfs/archive/%{fatfs_commit}/rust-fatfs-%{fatfs_commit}.tar.gz
Patch:          m1n1-2.0.1-rust-deps.patch
Patch:          m1n1-dt-buffer-1m.patch

BuildRequires:  gcc
BuildRequires:  make

BuildRequires:  adobe-source-code-pro-fonts
BuildRequires:  coreutils
BuildRequires:  fontconfig
BuildRequires:  system-logos
BuildRequires:  ImageMagick >= 7

BuildRequires:  systemd-rpm-macros

BuildRequires:  cargo-rpm-macros >= 24
BuildRequires:  rust-std-static-aarch64-unknown-none-softfloat

BuildArch:      noarch
ExclusiveArch:  aarch64 noarch
Obsoletes:      %{name} < 1.5.2-3

Provides:       bundled(arm-trusted-firmware)
Provides:       bundled(dwc3)
Provides:       bundled(dlmalloc)
Provides:       bundled(PDCLib)
Provides:       bundled(libfdt)
Provides:       bundled(minilzlib)
Provides:       bundled(tinf)

%description    %_description

%package        stage1
Summary:        %{summary}
License:        GPL-2.0-or-later AND CC0-1.0 AND OFL-1.1-RFN AND Zlib AND (BSD-2-Clause OR GPL-2.0-or-later) AND BSD-3-Clause AND (BSD-3-Clause OR GPL-2.0-or-later) AND (Apache-2.0 OR MIT) AND MIT

Provides:       bundled(crate(fatfs))= 0.4.0

%description    stage1 %_description

This package contains the stage1 build of m1n1 that is used by the Asahi Linux
Installer.

%package        tools
Summary:        Developer tools for m1n1
License:        GPL-2.0-or-later
Requires:       %{name} = %{version}-%{release}
Requires:       python3
Requires:       python3dist(construct)
Requires:       python3dist(pyserial)
Requires:       systemd-udev

%description    tools %_description

This package contains various developer tools for m1n1.

%prep
%autosetup -N -n %{name}-%{srcversion}
mkdir -p rust/vendor/rust-fatfs
tar -xf %{SOURCE1} -C rust/vendor/rust-fatfs --strip-components 1
%autopatch -p1
/usr/bin/rm -f rust/Cargo.lock
sed -ie 's;\(^build/$(RUST_LIB):.*\) rust/Cargo.lock$;\1;' Makefile

pushd data
ln -s %{_datadir}/pixmaps/bootloader/bootlogo_128.png fedora_128.png
ln -s %{_datadir}/pixmaps/bootloader/bootlogo_256.png fedora_256.png
popd

font="$(fc-match "Source Code Pro:bold" 'file' | cut -d= -f2)"
if [ ! -e "$font" ]; then
    echo "Failed to find font"
    exit 1
fi

pushd font
rm SourceCodePro-Bold.ttf font.bin font_retina.bin
./makefont.sh 8 16 12 "$font" font.bin
./makefont.sh 16 32 25 "$font" font_retina.bin
popd

%cargo_prep

%generate_buildrequires
cd rust
%cargo_generate_buildrequires -f chainload

%build
%make_build %{buildflags} CHAINLOADING=1
mv build build-stage1
pushd rust
%{cargo_license_summary} -f chainload
%{cargo_license} -f chainload > ../build-stage1/LICENSE.dependencies
popd

%make_build %{buildflags}
pushd rust
%{cargo_license_summary}
%{cargo_license} > ../build/LICENSE.dependencies
popd

%install
install -Dpm0644 -t %{buildroot}%{_libdir}/%{name} \
  build/%{name}.{bin,macho} build/%{name}-asahi.bin
if [ ! -d %{buildroot}%{_exec_prefix}/lib64/%{name} ]; then
  mkdir -p %{buildroot}%{_exec_prefix}/lib64/%{name}
  ln -s %{_libdir}/%{name}/%{name}.bin \
    %{buildroot}%{_exec_prefix}/lib64/m1n1/%{name}.bin
fi
install -Dpm0644 -t %{buildroot}%{_libdir}/%{name}-stage1 \
  build-stage1/%{name}.{bin,macho} build-stage1/%{name}-asahi.bin
install -Ddpm0755 %{buildroot}%{_libexecdir}/%{name}
cp -pr proxyclient tools %{buildroot}%{_libexecdir}/%{name}/
install -Dpm0644 -t %{buildroot}%{_udevrulesdir} udev/80-m1n1.rules
install -Dpm0644 m1n1.conf.example %{buildroot}%{_sysconfdir}/m1n1.conf

%files
%license LICENSE 3rdparty_licenses/LICENSE.* build/LICENSE.dependencies
%doc README.md
%doc m1n1.conf.example
%{_libdir}/%{name}/
%{_exec_prefix}/lib64/%{name}
%config(noreplace) %{_sysconfdir}/m1n1.conf

%files stage1
%license LICENSE 3rdparty_licenses/LICENSE.* rust/vendor/rust-fatfs/LICENSE.txt build-stage1/LICENSE.dependencies
%doc README.md
%{_libdir}/%{name}-stage1/

%files tools
%{_libexecdir}/%{name}/
%{_udevrulesdir}/80-m1n1.rules

%changelog
* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 2.0.1-101
- Bump rust-fatfs to 38b3a79

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 2.0.1-100
- 1 MiB kboot DT buffer (fairydust 905+ DTBs overflow 96 KiB)
