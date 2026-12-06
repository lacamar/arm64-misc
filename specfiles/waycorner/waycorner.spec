Name:           waycorner
Version:        0.2.3
Release:        5%{?dist}
Summary:        Hot corners for Wayland. Create anchors in the corners of your monitors and execute a command of your choice.

License:        MIT
URL:            https://github.com/AndreasBackx/waycorner
Source0:        https://github.com/AndreasBackx/waycorner/archive/refs/tags/%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.zst

BuildRequires:  wayland-devel
BuildRequires:  rust-packaging

%description
Hot corners for Wayland. Create anchors in the corners of your monitors and execute a command of your choice.

%prep
%autosetup -n %{name}-%{version} -p1 -a1
mv %{name}-%{version}-vendor/vendor vendor
%cargo_prep -v vendor
sed -i '/use_feature_or_nothing("rustc_attrs")/d' vendor/rustix/build.rs
sed -i 's/"build.rs":"[0-9a-f]*",//' vendor/rustix/.cargo-checksum.json

%build
%cargo_vendor_manifest
%cargo_build

%install
%cargo_install


%files
%license LICENSE* cargo-vendor.txt
%doc README* CHANGELOG.md
%{_bindir}/waycorner
%define debug_package %{nil}

%changelog
* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.2.3-5
- Fix rustix build with rustc 1.100

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 0.2.3-4
- Three vendor-tarballer.sh copies are now 2-line wrappers that exec the shared tools/cargo-vendor-tar

* Mon Mar 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.2.3-2
 - Update to 0.2.3

* Sun Jul 06 2025 Lachlan Marie <lchlnm@pm.me> - 0.2.3-2
- Vendored rust cargo to allow offline building.

* Sat May 10 2025 Lachlan Marie <lchlnm@pm.me> - 0.2.3-1
- Initial RPM packaging of waycorner
