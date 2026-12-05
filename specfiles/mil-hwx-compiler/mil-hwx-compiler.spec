%global objc_commit d0b8a0401d030a23e1ca1218290b83b9ba892ed6
%global make_commit f5ca397bd33dad080391dc93609b03a76544b1a2
%global base_commit cc09f3f1857373e7b76256ed29ee6ee41d9f76f0
%global toolchain clang
%global privlib %{_libdir}/%{name}
%global __provides_exclude_from ^%{privlib}/.*$
%global __requires_exclude ^lib(objc|gnustep-base)\\.so.*$

Name:           mil-hwx-compiler
Version:        0.3.5
Release:        1%{?dist}
Summary:        Core ML MIL to Apple Neural Engine program compiler
License:        MIT AND LGPL-2.1-or-later
URL:            https://github.com/joshuaswarren/mil-hwx-compiler
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        https://github.com/gnustep/libobjc2/archive/%{objc_commit}/libobjc2-%{objc_commit}.tar.gz
Source2:        https://github.com/gnustep/tools-make/archive/%{make_commit}/tools-make-%{make_commit}.tar.gz
Source3:        https://github.com/gnustep/libs-base/archive/%{base_commit}/libs-base-%{base_commit}.tar.gz
ExclusiveArch:  aarch64

BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  make
BuildRequires:  patchelf
BuildRequires:  python3
BuildRequires:  robin-map-devel
BuildRequires:  pkgconfig(libffi)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(zlib)

Suggests:       omarchy-ane

%description
mil-hwxc compiles textual Core ML MIL into ANEC packages for the H13 (M1)
and H14 (M2) Neural Engine, runnable with omarchy-ane-run.

%prep
%autosetup -n %{name}-%{version}
tar xf %{SOURCE1}
tar xf %{SOURCE2}
tar xf %{SOURCE3}
sed -i 's/BLOCK_SCOPE GSScheduledBlock _block;/GSScheduledBlock _block;/' libs-base-%{base_commit}/Headers/Foundation/NSBackgroundActivityScheduler.h

%build
gs=$PWD/gs
export CC=clang CXX=clang++ OBJC=clang OBJCXX=clang++
export CFLAGS="-O2 -g" CXXFLAGS="-O2 -g" OBJCFLAGS="-O2 -g"
export LDFLAGS="-fuse-ld=lld"
cmake -S libobjc2-%{objc_commit} -B objc-build -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=$gs \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DTESTS=OFF
cmake --build objc-build %{?_smp_mflags}
cmake --install objc-build
export PATH=$gs/bin:$PATH
export LD_LIBRARY_PATH=$gs/lib
export PKG_CONFIG_PATH=$gs/lib/pkgconfig
export CPPFLAGS="-I$gs/include"
export LDFLAGS="-L$gs/lib -fuse-ld=lld"
(cd tools-make-%{make_commit} && ./configure --prefix=$gs --with-layout=fhs \
    --with-library-combo=ng-gnu-gnu --with-runtime-abi=gnustep-2.0 \
    --enable-objc-arc --enable-native-objc-exceptions && make %{?_smp_mflags} && make install)
export GNUSTEP_CONFIG_FILE=$gs/etc/GNUstep/GNUstep.conf
. $gs/share/GNUstep/Makefiles/GNUstep.sh
(cd libs-base-%{base_commit} && ./configure --prefix=$gs --disable-tls --disable-xslt \
    --disable-zeroconf --disable-libdispatch --disable-nsurlsession && make %{?_smp_mflags} && make install)
make build/mil-hwxc CXX=clang++ GNUSTEP_PREFIX=$gs GNUSTEP_CONFIG=$gs/bin/gnustep-config \
    FRAMEWORKS="$($gs/bin/gnustep-config --base-libs) -fuse-ld=lld -Wl,-rpath,%{privlib}"

%install
install -Dm755 build/mil-hwxc %{buildroot}%{_bindir}/mil-hwxc
install -d %{buildroot}%{privlib}
cp -P gs/lib/libobjc.so* gs/lib/libgnustep-base.so* %{buildroot}%{privlib}/
for f in %{buildroot}%{privlib}/*.so*; do
    [ -L "$f" ] && continue
    patchelf --set-rpath %{privlib} "$f"
    s=$(patchelf --print-soname "$f")
    [ -e %{buildroot}%{privlib}/$s ] || ln -s "$(basename "$f")" %{buildroot}%{privlib}/$s
done
patchelf --set-rpath %{privlib} %{buildroot}%{_bindir}/mil-hwxc

%check
export LD_LIBRARY_PATH=%{buildroot}%{privlib}
python3 tests/test_h14_parity.py build/mil-hwxc
python3 tests/test_h14_fixture_programs.py build/mil-hwxc

%files
%license LICENSE
%doc README.md
%{_bindir}/mil-hwxc
%{privlib}/

%changelog
* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.5-1
- Update to 0.3.5
- Update objc to d0b8a0401d030a23e1ca1218290b83b9ba892ed6
- Update make to f5ca397bd33dad080391dc93609b03a76544b1a2
- Update base to cc09f3f1857373e7b76256ed29ee6ee41d9f76f0

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.4-4
- Update objc to 762f9d7ed2a518cbd8ab13c3ace3176de2db08f0

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.4-3
- Install unversioned libobjc with soname link

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.4-2
- Backport gnustep-base 4a61eee44f (clang 23 __block ivar)

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.4-1
- Initial package
