Name:           libsignal-jni
Epoch:          1
Version:        0.108.8
Release:        1%{?dist}
Summary:        libsignal JNI native library for signal-cli

License:        AGPL-3.0-only
URL:            https://github.com/signalapp/libsignal
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz#/libsignal-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.zst

ExclusiveArch:  aarch64
BuildRequires:  rust-packaging
BuildRequires:  cmake
BuildRequires:  clang
BuildRequires:  gcc-c++
BuildRequires:  perl
BuildRequires:  git-core
BuildRequires:  golang
BuildRequires:  protobuf-compiler
BuildRequires:  protobuf-devel
Supplements:    signal-cli

%description
Native JNI bridge of libsignal, version-locked to the libsignal-client jar bundled with signal-cli.

%prep
%autosetup -n libsignal-%{version} -p1 -a1
mv %{name}-%{version}-vendor/vendor vendor
mkdir -p .cargo
sed "s#^directory = .*#directory = \"vendor\"#" %{name}-%{version}-vendor/vendor-config.toml > .cargo/config.toml

%build
export RUSTFLAGS="--cfg aes_armv8 --cfg tokio_unstable ${RUSTFLAGS:-}"
cargo build --release --offline --locked -p libsignal-jni

%install
install -Dm755 target/release/libsignal_jni.so %{buildroot}%{_libdir}/libsignal_jni.so

%files
%license LICENSE
%{_libdir}/libsignal_jni.so
%define debug_package %{nil}

%changelog
* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.108.8-1
- Pin libsignal-jni to 0.108.8 (Epoch 1) to match the libsignal-client jar in signal-cli 0.14.11
- add tools/test-libsignal-jni-lock

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 1:0.108.8-1
- Pin to libsignal-client 0.108.8 of signal-cli 0.14.11
- Add Epoch for downgrade
- Add tools/test-libsignal-jni-lock

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.109.1-2
- Shared cargo-vendor-tarballer.sh gains curl --retry 5, /usr/bin/cargo and a saved vendor-config.toml
- libsignal-jni vendor-tarballer.sh is now a shim
- tools/test-cargo-vendor-tarballer covers all three behaviours

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.109.1-1
- Update to 0.109.1

* Wed Nov 25 2026 lacamar <lchlnm@pm.me> - 0.106.1-1
- Initial package
