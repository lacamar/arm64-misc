Summary:        Port of Facebook's LLaMA model in C/C++
Name:           llama-cpp

# Licensecheck reports
#
# *No copyright* The Unlicense
# ----------------------------
# common/base64.hpp
# common/stb_image.h
# These are public domain
#
# MIT License
# -----------
# LICENSE
# ...
# This is the main license

License:        MIT AND Apache-2.0 AND LicenseRef-Fedora-Public-Domain
Version:        b13886
Release:        1%{?dist}

URL:            https://github.com/ggerganov/llama.cpp
Source0:        %{url}/archive/%{version}.tar.gz#/llama.cpp-%{version}.tar.gz

ExclusiveArch:  aarch64

BuildRequires:  cmake
BuildRequires:  curl
BuildRequires:  git
BuildRequires:  wget
BuildRequires:  xxd
BuildRequires:  langpacks-en
# above are packages in .github/workflows/server.yml
BuildRequires:  libcurl-devel
BuildRequires:  gcc-c++
BuildRequires:  openmpi
BuildRequires:  pthreadpool-devel
BuildRequires:  vulkan-tools
BuildRequires:  glslc
BuildRequires:  openblas-devel

BuildRequires: vulkan-headers
BuildRequires: vulkan-loader-devel
BuildRequires: spirv-headers-devel

Requires:       curl
Recommends:     numactl

%description
The main goal of llama.cpp is to run the LLaMA model using 4-bit
integer quantization on a MacBook

* Plain C/C++ implementation without dependencies
* Apple silicon first-class citizen - optimized via ARM NEON, Accelerate
  and Metal frameworks
* AVX, AVX2 and AVX512 support for x86 architectures
* Mixed F16 / F32 precision
* 2-bit, 3-bit, 4-bit, 5-bit, 6-bit and 8-bit integer quantization support
* CUDA, Metal and OpenCL GPU backend support

The original implementation of llama.cpp was hacked in an evening.
Since then, the project has improved significantly thanks to many
contributions. This project is mainly for educational purposes and
serves as the main playground for developing new features for the
ggml library.

%package devel
Summary:        Port of Facebook's LLaMA model in C/C++
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
%{summary}.

%prep
%autosetup -p1 -n llama.cpp-%{version}

# gcc 15 include cstdint
sed -i '/#include <vector.*/a#include <cstdint>' src/llama-mmap.h

# git cruft
find . -name '.gitignore' -exec rm -rf {} \;

%build
%cmake \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DCMAKE_SKIP_RPATH=ON \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_BUILD_TESTS=OFF \
    -DCMAKE_BUILD_TYPE=Release \
    -DGGML_VULKAN=ON \
    -DGGML_LTO=ON \
    -DGGML_NATIVE=OFF \
    -DGGML_RPC=ON \
    -DGGML_BLAS=ON \
    -DGGML_BLAS_VENDOR=OpenBLAS \
    -DLLAMA_BUILD_COMMON=ON \
    -DLLAMA_BUILD_TOOLS=ON \
    -DLLAMA_BUILD_SERVER=ON \
    -DLLAMA_SERVER_SSL=ON

%cmake_build

%install
%cmake_install

rm -rf %{buildroot}%{_libdir}/libggml_shared.*
rm -f %{buildroot}/usr/lib/debug/usr/lib64/libggml-vulkan.so*
rm -f %{buildroot}/usr/lib/debug/usr/lib64/libllama-common.so*
rm -f %{buildroot}/usr/lib/debug/usr/bin/llama-*
rm -f %{buildroot}/usr/lib64/libllama-*-impl.so-*.debug

%files
%license LICENSE
%{_libdir}/libllama.so.*
%{_libdir}/libllama-common.so
%{_libdir}/libllama-common.so.*
%{_libdir}/libmtmd.so.*
%{_libdir}/libggml.so.*
%{_libdir}/libggml-base.so.*
%{_libdir}/libggml-cpu.so.*
%{_libdir}/libggml-vulkan.so.*
%{_libdir}/libggml-blas.so.*
%{_libdir}/libggml-rpc.so.*
%{_libdir}/libllama-batched-bench-impl.so
%{_libdir}/libllama-bench-impl.so
%{_libdir}/libllama-cli-impl.so
%{_libdir}/libllama-completion-impl.so
%{_libdir}/libllama-fit-params-impl.so
%{_libdir}/libllama-perplexity-impl.so
%{_libdir}/libllama-quantize-impl.so
%{_libdir}/libllama-server-impl.so
%{_bindir}/llama
%{_bindir}/llama-batched-bench
%{_bindir}/llama-bench
%{_bindir}/llama-cli
%{_bindir}/llama-completion
%{_bindir}/llama-cvector-generator
%{_bindir}/llama-export-lora
%{_bindir}/llama-fit-params
%{_bindir}/llama-gguf-split
%{_bindir}/llama-imatrix
%{_bindir}/llama-mtmd-cli
%{_bindir}/llama-perplexity
%{_bindir}/llama-quantize
%{_bindir}/llama-results
%{_bindir}/llama-server
%{_bindir}/llama-tokenize
%{_bindir}/llama-tts
%{_bindir}/ggml-rpc-server

%files devel
%dir %{_libdir}/cmake/llama
%dir %{_libdir}/cmake/ggml
%doc README.md
%{_includedir}/gguf.h
%{_includedir}/ggml*.h
%{_includedir}/llama*.h
%{_includedir}/mtmd*.h
%{_libdir}/libllama.so
%{_libdir}/libmtmd.so
%{_libdir}/libggml.so
%{_libdir}/libggml-base.so
%{_libdir}/libggml-cpu.so
%{_libdir}/libggml-vulkan.so
%{_libdir}/libggml-blas.so
%{_libdir}/libggml-rpc.so
%{_libdir}/cmake/llama/*.cmake
%{_libdir}/cmake/ggml/*.cmake
%{_libdir}/pkgconfig/llama.pc

%changelog
* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - b13886-1
- Update to b13886

* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - b13879-1
- Update to b13879

* Thu Dec 31 2026 Lachlan Marie <lchlnm@pm.me> - b13844-1
- Update to b13844

* Wed Dec 30 2026 Lachlan Marie <lchlnm@pm.me> - b13810-1
- Update to b13810

* Tue Dec 29 2026 Lachlan Marie <lchlnm@pm.me> - b13792-1
- Update to b13792

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - b13758-1
- Update to b13758

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - b13742-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - b13742-1
- Update to b13742

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - b13735-1
- Update to b13735

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - b13731-1
- Update to b13731

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - b13726-1
- Update to b13726

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - b13721-1
- Update to b13721

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - b13711-1
- Update to b13711

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - b13708-1
- Update to b13708

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - b13705-1
- Update to b13705

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - b13656-1
- Update to b13656

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - b13639-1
- Update to b13639

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - b13586-1
- Update to b13586

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - b13560-1
- Update to b13560

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - b13559-1
- Update to b13559

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - b13550-1
- Update to b13550

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - b13548-1
- Update to b13548

* Sat Dec 19 2026 Lachlan Marie <lchlnm@pm.me> - b13501-1
- Update to b13501

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - b13487-1
- Update to b13487

* Tue Dec 15 2026 Lachlan Marie <lchlnm@pm.me> - b13302-1
- Update to b13302

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - b13253-1
- Update to b13253

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - b13190-1
- Update to b13190

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - b13156-1
- Update to b13156

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - b13133-1
- Update to b13133

* Wed Dec 09 2026 Lachlan Marie <lchlnm@pm.me> - b13057-2
- Use numeric Release

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - b13057-1
- Update to b13057

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - b13040-1
- Update to b13040

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - b13039-1
- Update to b13039

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - b13035-1
- Update to b13035

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - b13002-1
- Update to b13002

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - b13000-1
- Update to b13000

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - b12973-1
- Update to b12973

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - b12949-1
- Update to b12949

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - b12932-1
- Update to b12932

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - b12880-1
- Update to b12880

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - b12852-1
- Update to b12852

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - b12845-1
- Update to b12845

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - b12843-1
- Update to b12843

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - b12839-1
- Update to b12839

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - b12823-1
- Update to b12823

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - b12819-1
- Update to b12819

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - b12809-1
- Update to b12809

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - b12801-1
- Update to b12801

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - b12690-1
- Update to b12690

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - b12679-1
- Update to b12679

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - b12657-1
- Update to b12657

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - b12635-1
- Update to b12635

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - b12620-1
- Update to b12620

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - b12599-1
- Update to b12599

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - b12557-1
- Update to b12557

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - b12528-1
- Update to b12528

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - b12512-1
- Update to b12512

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - b12491-1
- Update to b12491

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - b12452-1
- Update to b12452

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - b12431-1
- Update to b12431

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - b12426-1
- Update to b12426

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - b12381-1
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - b12381-1
- Update to b12381

* Fri Nov 13 2026 Lachlan Marie <lchlnm@pm.me> - b12352-1
- Update to b12352

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - b12119-1
- Update to b12119

* Sat Oct 31 2026 Lachlan Marie <lchlnm@pm.me> - b12019-1
- Update to b12019

* Fri Oct 30 2026 Lachlan Marie <lchlnm@pm.me> - b12000-1
- Update to b12000

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - b11979-1
- Update to b11979

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - b11946-1
- Update to b11946

* Tue Oct 27 2026 Lachlan Marie <lchlnm@pm.me> - b11913-1
- Update to b11913

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - b11903-1
- Update to b11903

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - b11889-1
- Update to b11889

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - b11857-1
- Update to b11857

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - b11850-1
- Update to b11850

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - b11804-1
- Update to b11804

* Wed Oct 21 2026 Lachlan Marie <lchlnm@pm.me> - b11773-1
- Update to b11773

* Tue Oct 20 2026 Lachlan Marie <lchlnm@pm.me> - b11757-1
- Update to b11757

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - b11723-1
 - Update to b11723

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - b11715-1
 - Update to b11715

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - b11712-1
 - Update to b11712

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - b11709-1
 - Update to b11709

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - b11700-1
 - Update to b11700

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - b11696-1
 - Update to b11696

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - b11681-1
 - Update to b11681

* Sun Oct 11 2026 Lachlan Marie <lchlnm@pm.me> - b11552-1
 - Update to b11552

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - b11541-1
 - Update to b11541

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - b11514-1
 - Update to b11514

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - b11222-1
 - Update to b11222

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - b11221-1
 - Update to b11221

* Sun Sep 27 2026 Lachlan Marie <lchlnm@pm.me> - b11205-1
 - Update to b11205

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - b11201-1
 - Update to b11201

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - b11200-1
 - Update to b11200
