## START: Set by rpmautospec
## (rpmautospec version 0.8.4)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 1;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

%ifnarch s390x
%global with_hardware 1
%global with_kmsro 1
%global with_radeonsi 1
%global with_spirv_tools 1
%global with_vmware 1
%global with_vulkan_hw 1
%if !0%{?rhel}
%global with_r300 1
%global with_r600 1
%global with_opencl 1
%global with_va 1
%endif
%if !0%{?rhel} || 0%{?rhel} >= 9
%global with_nvk %{with_vulkan_hw}
%endif
%global base_vulkan %{?with_vulkan_hw:,amd}%{!?with_vulkan_hw:%{nil}}
%endif

%ifarch aarch64 x86_64
%if !0%{?rhel}
%global with_teflon 1
%endif
%endif

%ifarch %{ix86} x86_64
%global with_crocus 1
%global with_iris   1
%global intel_platform_vulkan %{?with_vulkan_hw:,intel,intel_hasvk}%{!?with_vulkan_hw:%{nil}}
%if !0%{?rhel}
%global with_i915   1
%endif
%endif
%ifarch x86_64
%if 0%{?with_vulkan_hw}
%global with_intel_vk_rt 1
%endif
%endif

%ifarch aarch64 x86_64 %{ix86}
%if !0%{?rhel}
%global with_asahi     1
%if 0%{?fedora} >= 44
%global with_d3d12     1
%endif
%global with_etnaviv   1
%global with_lima      1
%global with_tegra     1
%global with_vc4       1
%global with_v3d       1
%endif
%global with_freedreno 1
%global with_panfrost  1
%if 0%{?with_asahi}
%global asahi_platform_vulkan %{?with_vulkan_hw:,asahi}%{!?with_vulkan_hw:%{nil}}
%endif
%global extra_platform_vulkan %{?with_vulkan_hw:,broadcom,freedreno,panfrost,imagination}%{!?with_vulkan_hw:%{nil}}
%endif

%if !0%{?rhel}
%global with_libunwind 1
%global with_lmsensors 1
%global with_virtio    1
%endif

%ifarch %{valgrind_arches}
%bcond_without valgrind
%else
%bcond_with valgrind
%endif

%global vulkan_drivers swrast%{?base_vulkan}%{?intel_platform_vulkan}%{?asahi_platform_vulkan}%{?extra_platform_vulkan}%{?with_nvk:,nouveau}%{?with_virtio:,virtio}%{?with_d3d12:,microsoft-experimental}

%if 0%{?with_nvk} && 0%{?rhel}
%global vendor_nvk_crates 1
%endif

# We've gotten a report that enabling LTO for mesa breaks some games. See
# https://bugzilla.redhat.com/show_bug.cgi?id=1862771 for details.
# Disable LTO for now
%global _lto_cflags %nil

Name:           mesa
Summary:        Mesa graphics libraries
%global commit 8d2f221fb675f26970e3b22b6d65bec5a3ef4e1d
%global shortcommit %{sub %{commit} 1 8}
%global bumpver 26
%global ver 27.0.0
Version:        %{ver}~%{bumpver}.git.%{shortcommit}
Release:        7%{?dist}
License:        MIT AND BSD-3-Clause AND SGI-B-2.0
URL:            https://mesa3d.org

Source0:        https://gitlab.freedesktop.org/mesa/mesa/-/archive/%{commit}/mesa-%{commit}.tar.gz
# src/gallium/auxiliary/postprocess/pp_mlaa* have an ... interestingly worded license.
# Source1 contains email correspondence clarifying the license terms.
# Fedora opts to ignore the optional part of clause 2 and treat that code as 2 clause BSD.
Source1:        Mesa-MLAA-License-Clarification-Email.txt
Source2:        https://gitlab.freedesktop.org/virgl/venus-protocol/-/archive/v1.1.3/venus-protocol-v1.1.3.tar.gz
# f43 ships wayland-protocols 1.49, mesa needs >= 1.50
Source3:        https://gitlab.freedesktop.org/wayland/wayland-protocols/-/releases/1.50/downloads/wayland-protocols-1.50.tar.xz

Patch0:         hk-heap-overflow.patch
Patch1:         hk-zls-load-op-none.patch
Patch2:         hk-placed-map.patch
Patch3:         hk-vs-attrib-limit.patch
Patch4:         asahi-shadow-flush-wb.patch
Patch5:         agx-query-nowait.patch

# In CentOS/RHEL, Rust crates required to build NVK are vendored.
# The minimum target versions are obtained from the .wrap files
# https://gitlab.freedesktop.org/mesa/mesa/-/tree/main/subprojects
# but we generally want the latest compatible versions
%global rust_paste_ver 1.0.15
%global rust_proc_macro2_ver 1.0.106
%global rust_quote_ver 1.0.44
%global rust_syn_ver 2.0.115
%global rust_unicode_ident_ver 1.0.23
%global rustc_hash_ver 2.1.1
%global rust_bitflags_ver 2.9.1
%global rust_xml_ver 1.2.1
Source10:       https://crates.io/api/v1/crates/paste/%{rust_paste_ver}/download#/paste-%{rust_paste_ver}.tar.gz
Source11:       https://crates.io/api/v1/crates/proc-macro2/%{rust_proc_macro2_ver}/download#/proc-macro2-%{rust_proc_macro2_ver}.tar.gz
Source12:       https://crates.io/api/v1/crates/quote/%{rust_quote_ver}/download#/quote-%{rust_quote_ver}.tar.gz
Source13:       https://crates.io/api/v1/crates/syn/%{rust_syn_ver}/download#/syn-%{rust_syn_ver}.tar.gz
Source14:       https://crates.io/api/v1/crates/unicode-ident/%{rust_unicode_ident_ver}/download#/unicode-ident-%{rust_unicode_ident_ver}.tar.gz
Source15:       https://crates.io/api/v1/crates/rustc-hash/%{rustc_hash_ver}/download#/rustc-hash-%{rustc_hash_ver}.tar.gz
Source16:       https://crates.io/api/v1/crates/bitflags/%{rust_bitflags_ver}/download#/bitflags-%{rust_bitflags_ver}.tar.gz
Source17:       https://crates.io/api/v1/crates/xml/%{rust_xml_ver}/download#/xml-%{rust_xml_ver}.tar.gz

BuildRequires:  meson >= 1.4.0
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  libstdc++-static
BuildRequires:  gettext
%if 0%{?with_hardware}
BuildRequires:  kernel-headers
BuildRequires:  systemd-devel
%endif
# We only check for the minimum version of pkgconfig(libdrm) needed so that the
# SRPMs for each arch still have the same build dependencies. See:
# https://bugzilla.redhat.com/show_bug.cgi?id=1859515
BuildRequires:  pkgconfig(libdrm) >= 2.4.133
%if 0%{?with_libunwind}
BuildRequires:  pkgconfig(libunwind)
%endif
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(zlib) >= 1.2.3
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-protocols) >= 1.41
BuildRequires:  pkgconfig(wayland-client) >= 1.11
BuildRequires:  pkgconfig(wayland-server) >= 1.11
BuildRequires:  pkgconfig(wayland-egl-backend) >= 3
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xdamage) >= 1.1
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xcb-glx) >= 1.8.1
BuildRequires:  pkgconfig(xxf86vm)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(x11-xcb)
BuildRequires:  pkgconfig(xcb-dri2) >= 1.8
BuildRequires:  pkgconfig(xcb-dri3)
BuildRequires:  pkgconfig(xcb-present)
BuildRequires:  pkgconfig(xcb-sync)
BuildRequires:  pkgconfig(xshmfence) >= 1.1
BuildRequires:  pkgconfig(dri2proto) >= 2.8
BuildRequires:  pkgconfig(glproto) >= 1.4.14
BuildRequires:  pkgconfig(xcb-xfixes)
BuildRequires:  pkgconfig(xcb-randr)
BuildRequires:  pkgconfig(xrandr) >= 1.3
BuildRequires:  bison
BuildRequires:  flex
%if 0%{?with_lmsensors}
BuildRequires:  lm_sensors-devel
%endif
%if 0%{?with_va}
BuildRequires:  pkgconfig(libva) >= 0.38.0
%endif
BuildRequires:  pkgconfig(libelf)
BuildRequires:  pkgconfig(libglvnd) >= 1.3.2
BuildRequires:  llvm-devel >= 7.0.0
%if 0%{?with_teflon}
BuildRequires:  flatbuffers-devel
BuildRequires:  flatbuffers-compiler
BuildRequires:  xtensor-devel
%endif
%if 0%{?with_opencl} || 0%{?with_nvk} || 0%{?with_asahi} || 0%{?with_panfrost}
BuildRequires:  clang-devel
BuildRequires:  pkgconfig(libclc)
BuildRequires:  pkgconfig(SPIRV-Tools)
BuildRequires:  pkgconfig(LLVMSPIRVLib)
%endif
%if 0%{?with_opencl} || 0%{?with_nvk}
BuildRequires:  bindgen
%if 0%{?rhel}
BuildRequires:  rust-toolset
%else
BuildRequires:  cargo-rpm-macros
%endif
%endif
%if 0%{?with_opencl}
BuildRequires:  libstdc++-static
%endif
%if 0%{?with_nvk}
BuildRequires:  cbindgen
%endif
%if %{with valgrind}
BuildRequires:  pkgconfig(valgrind)
%endif
BuildRequires:  python3-devel
BuildRequires:  python3-mako
BuildRequires:  python3-pycparser
BuildRequires:  python3-pyyaml
BuildRequires:  vulkan-headers
BuildRequires:  glslang
%if 0%{?with_vulkan_hw}
BuildRequires:  pkgconfig(vulkan)
%endif
%if 0%{?with_d3d12}
BuildRequires:  pkgconfig(DirectX-Headers) >= 1.619.1
%endif

%description
%{summary}.

%package filesystem
Summary:        Mesa driver filesystem
Provides:       mesa-dri-filesystem = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-omx-drivers < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-libd3d < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-libd3d-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-vdpau-drivers < %{?epoch:%{epoch}:}%{version}-%{release}

%description filesystem
%{summary}.

%package libGL
Summary:        Mesa libGL runtime libraries
Requires:       libglvnd-glx%{?_isa} >= 1:1.3.2
Requires:       %{name}-dri-drivers%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      %{name}-libOSMesa < 25.1.0~rc2-1

%description libGL
%{summary}.

%package libGL-devel
Summary:        Mesa libGL development package
Requires:       (%{name}-libGL%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release} if %{name}-libGL%{?_isa})
Requires:       libglvnd-devel%{?_isa} >= 1:1.3.2
Provides:       libGL-devel = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libGL-devel%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Recommends:     gl-manpages
Obsoletes:      %{name}-libOSMesa-devel < 25.1.0~rc2-1

%description libGL-devel
%{summary}.

%package libEGL
Summary:        Mesa libEGL runtime libraries
Requires:       libglvnd-egl%{?_isa} >= 1:1.3.2
Requires:       %{name}-libgbm%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       %{name}-dri-drivers%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description libEGL
%{summary}.

%package libEGL-devel
Summary:        Mesa libEGL development package
Requires:       (%{name}-libEGL%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release} if %{name}-libEGL%{?_isa})
Requires:       libglvnd-devel%{?_isa} >= 1:1.3.2
Requires:       %{name}-khr-devel%{?_isa}
Provides:       libEGL-devel = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libEGL-devel%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description libEGL-devel
%{summary}.

%package dri-drivers
Summary:        Mesa-based DRI drivers
Requires:       %{name}-filesystem%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       %{name}-libgbm%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      %{name}-libglapi < 25.0.0~rc2-1
Obsoletes:      %{name}-va-drivers < 26.0.0-5
Provides:       %{name}-va-drivers = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       %{name}-va-drivers%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      %{name}-vaapi-drivers < 22.2.0-5

%description dri-drivers
%{summary}.

%package libgbm
Summary:        Mesa gbm runtime library
Provides:       libgbm = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libgbm%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Recommends:     %{name}-dri-drivers%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
# If mesa-dri-drivers are installed, they must match in version. This is here to prevent using
# older mesa-dri-drivers together with a newer mesa-libgbm and its dependants.
# See https://bugzilla.redhat.com/show_bug.cgi?id=2193135 .
Requires:       (%{name}-dri-drivers%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release} if %{name}-dri-drivers%{?_isa})

%description libgbm
%{summary}.

%package libgbm-devel
Summary:        Mesa libgbm development package
Requires:       %{name}-libgbm%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libgbm-devel = %{?epoch:%{epoch}:}%{version}-%{release}
Provides:       libgbm-devel%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description libgbm-devel
%{summary}.

%if 0%{?with_opencl}
%package libOpenCL
Summary:        Mesa OpenCL runtime library
Requires:       (ocl-icd%{?_isa} or OpenCL-ICD-Loader%{?_isa})
Requires:       libclc%{?_isa}
Requires:       %{name}-libgbm%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       opencl-filesystem

%description libOpenCL
%{summary}.

%package libOpenCL-devel
Summary:        Mesa OpenCL development package
Requires:       %{name}-libOpenCL%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description libOpenCL-devel
%{summary}.
%endif

%if 0%{?with_teflon}
%package libTeflon
Summary:        Mesa TensorFlow Lite delegate

%description libTeflon
%{summary}.
%endif

%if 0%{?with_d3d12}
%package dxil-devel
Summary:        Mesa SPIR-V to DXIL binary
Requires:       %{name}-filesystem%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}

%description dxil-devel
Development tools for translating SPIR-V shader code to DXIL for Direct3D 12
%endif

%package vulkan-drivers
Summary:        Mesa Vulkan drivers
Requires:       vulkan%{_isa}
Requires:       %{name}-filesystem%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-vulkan-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      VK_hdr_layer < 1

%description vulkan-drivers
The drivers with support for the Vulkan API.

%prep
%autosetup -n mesa-%{commit} -p1
cp %{SOURCE1} docs/
mkdir subprojects/venus-protocol-1.1.3
tar -xf %{SOURCE2} -C subprojects/venus-protocol-1.1.3 --strip-components=1
%if 0%{?fedora} && 0%{?fedora} < 44
tar -xf %{SOURCE3} -C subprojects
%endif

# Extract Rust crates meson cache directory
%if 0%{?vendor_nvk_crates}
mkdir subprojects/packagecache/
tar -xvf %{SOURCE10} -C subprojects/packagecache/
tar -xvf %{SOURCE11} -C subprojects/packagecache/
tar -xvf %{SOURCE12} -C subprojects/packagecache/
tar -xvf %{SOURCE13} -C subprojects/packagecache/
tar -xvf %{SOURCE14} -C subprojects/packagecache/
tar -xvf %{SOURCE15} -C subprojects/packagecache/
tar -xvf %{SOURCE16} -C subprojects/packagecache/
tar -xvf %{SOURCE17} -C subprojects/packagecache/
for d in subprojects/packagecache/*-*; do
    echo '{"files":{}}' > $d/.cargo-checksum.json
done
%endif

%if 0%{?with_nvk}
cat > Cargo.toml <<_EOF
[package]
name = "mesa"
version = "%{ver}"
edition = "2021"

[lib]
path = "src/nouveau/nil/lib.rs"

# only direct dependencies need to be listed here
[dependencies]
paste = "$(grep ^directory subprojects/paste*.wrap | sed 's|.*-||')"
syn = { version = "$(grep ^directory subprojects/syn*.wrap | sed 's|.*-||')", features = ["clone-impls"] }
rustc-hash = "$(grep ^directory subprojects/rustc-hash*.wrap | sed 's|.*-||')"
bitflags = "$(grep ^directory subprojects/bitflags*.wrap | sed 's|.*-||')"
xml = "$(grep ^directory subprojects/xml-rs*.wrap | sed 's|.*-||')"
_EOF
%if 0%{?vendor_nvk_crates}
%cargo_prep -v subprojects/packagecache
%else
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif
%endif


%build
# ensure standard Rust compiler flags are set
export RUSTFLAGS="%build_rustflags"

%if 0%{?with_nvk}
# So... Meson can't actually find them without tweaks
%if !0%{?vendor_nvk_crates}
export MESON_PACKAGE_CACHE_DIR="%{cargo_registry}/"
%endif

# This function rewrites a mesa .wrap file:
# - Removes the lines that start with "source"
# - Replaces the "directory =" with the MESON_PACKAGE_CACHE_DIR
#
# Example: An upstream .wrap file like this (proc-macro2-1-rs.wrap):
#
# [wrap-file]
# directory = proc-macro2-1.0.86
# source_url = https://crates.io/api/v1/crates/proc-macro2/1.0.86/download
# source_filename = proc-macro2-1.0.86.tar.gz
# source_hash = 5e719e8df665df0d1c8fbfd238015744736151d4445ec0836b8e628aae103b77
# patch_directory = proc-macro2-1-rs
#
# Will be transformed to:
#
# [wrap-file]
# directory = meson-package-cache-dir
# patch_directory = proc-macro2-1-rs
rewrite_wrap_file() {
  sed -e "/source.*/d" -e "s/^directory = ${1}-.*/directory = $(basename ${MESON_PACKAGE_CACHE_DIR:-subprojects/packagecache}/${1}-*)/" -i subprojects/${1}*.wrap
}

rewrite_wrap_file proc-macro2
rewrite_wrap_file quote
rewrite_wrap_file syn
rewrite_wrap_file unicode-ident
rewrite_wrap_file paste
rewrite_wrap_file rustc-hash
rewrite_wrap_file bitflags
rewrite_wrap_file xml
%endif

%meson \
  -Dplatforms=x11,wayland \
%if 0%{?with_hardware}
  -Dgallium-drivers=llvmpipe,virgl,nouveau%{?with_r300:,r300}%{?with_crocus:,crocus}%{?with_i915:,i915}%{?with_iris:,iris}%{?with_vmware:,svga}%{?with_radeonsi:,radeonsi}%{?with_r600:,r600}%{?with_asahi:,asahi}%{?with_freedreno:,freedreno}%{?with_etnaviv:,etnaviv}%{?with_tegra:,tegra}%{?with_vc4:,vc4}%{?with_v3d:,v3d}%{?with_lima:,lima}%{?with_panfrost:,panfrost}%{?with_vulkan_hw:,zink}%{?with_d3d12:,d3d12}%{?with_teflon:,ethosu,rocket} \
%else
  -Dgallium-drivers=llvmpipe,virgl \
%endif
  -Dgallium-va=%{?with_va:enabled}%{!?with_va:disabled} \
  -Dgallium-mediafoundation=disabled \
  -Dteflon=%{?with_teflon:true}%{!?with_teflon:false} \
%if 0%{?with_opencl}
  -Dgallium-rusticl=true \
%endif
  -Dvulkan-drivers=%{?vulkan_drivers} \
  -Dvulkan-layers=device-select \
  -Dgles1=enabled \
  -Dgles2=enabled \
  -Dopengl=true \
  -Dgbm=enabled \
  -Dglx=dri \
  -Degl=enabled \
  -Dglvnd=enabled \
  -Dintel-rt=%{?with_intel_vk_rt:enabled}%{!?with_intel_vk_rt:disabled} \
  -Dmicrosoft-clc=disabled \
  -Dllvm=enabled \
  -Dshared-llvm=enabled \
  -Dvalgrind=%{?with_valgrind:enabled}%{!?with_valgrind:disabled} \
  -Dbuild-tests=false \
%if !0%{?with_libunwind}
  -Dlibunwind=disabled \
%endif
%if !0%{?with_lmsensors}
  -Dlmsensors=disabled \
%endif
  -Dandroid-libbacktrace=disabled \
%ifarch %{ix86}
  -Dglx-read-only-text=true \
%endif
  -Dspirv-tools=%{?with_spirv_tools:enabled}%{!?with_spirv_tools:disabled} \
  %{nil}
%meson_build

%if 0%{?with_nvk}
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
%if 0%{?vendor_nvk_crates}
%cargo_vendor_manifest
%endif
%endif

%install
%meson_install
# bundled wayland-protocols subproject (f43) is build-time only
rm -rf %{buildroot}%{_includedir}/wayland-protocols %{buildroot}%{_datadir}/wayland-protocols %{buildroot}%{_datadir}/pkgconfig/wayland-protocols.pc

# likewise glvnd
rm -vf %{buildroot}%{_libdir}/libGLX_mesa.so
rm -vf %{buildroot}%{_libdir}/libEGL_mesa.so
# XXX can we just not build this
rm -vf %{buildroot}%{_libdir}/libGLES*

%if ! 0%{?with_asahi}
# This symlink is unconditionally created when any kmsro driver is enabled
# We don't want this one so delete it
rm -vf %{buildroot}%{_libdir}/dri/apple_dri.so
%endif

# glvnd needs a default provider for indirect rendering where it cannot
# determine the vendor
ln -s libGLX_mesa.so.0 %{buildroot}%{_libdir}/libGLX_system.so.0

%files filesystem
%doc docs/Mesa-MLAA-License-Clarification-Email.txt
%dir %{_libdir}/dri
%dir %{_datadir}/drirc.d

%files libGL
%{_libdir}/libGLX_mesa.so.0*
%{_libdir}/libGLX_system.so.0*
%files libGL-devel
%dir %{_includedir}/GL
%dir %{_includedir}/GL/internal
%{_includedir}/GL/internal/dri_interface.h
%{_libdir}/pkgconfig/dri.pc

%files libEGL
%{_datadir}/glvnd/egl_vendor.d/50_mesa.json
%{_libdir}/libEGL_mesa.so.0*
%files libEGL-devel
%dir %{_includedir}/EGL
%{_includedir}/EGL/eglext_angle.h
%{_includedir}/EGL/eglmesaext.h

%files libgbm
%{_libdir}/libgbm.so.1
%{_libdir}/libgbm.so.1.*
%files libgbm-devel
%{_libdir}/libgbm.so
%{_includedir}/gbm.h
%{_includedir}/gbm_backend_abi.h
%{_libdir}/pkgconfig/gbm.pc

%if 0%{?with_teflon}
%files libTeflon
%{_libdir}/libteflon.so
%endif

%if 0%{?with_opencl}
%files libOpenCL
%{_libdir}/libRusticlOpenCL.so.*
%{_sysconfdir}/OpenCL/vendors/rusticl.icd

%files libOpenCL-devel
%{_libdir}/libRusticlOpenCL.so
%endif

%files dri-drivers
%{_datadir}/drirc.d/00-mesa-defaults.conf
%{_libdir}/libgallium-*.so
%{_libdir}/gbm/dri_gbm.so
%{_libdir}/dri/kms_swrast_dri.so
%{_libdir}/dri/libdril_dri.so
%{_libdir}/dri/swrast_dri.so
%{_libdir}/dri/virtio_gpu_dri.so
%{_datadir}/drirc.d/00-virtio_gpu-defaults.conf

%if 0%{?with_hardware}
%if 0%{?with_r300}
%{_libdir}/dri/r300_dri.so
%{_datadir}/drirc.d/00-r300-defaults.conf
%endif
%if 0%{?with_radeonsi}
%if 0%{?with_r600}
%{_libdir}/dri/r600_dri.so
%{_datadir}/drirc.d/00-r600-defaults.conf
%endif
%{_libdir}/dri/radeonsi_dri.so
%{_datadir}/drirc.d/00-radeonsi-defaults.conf
%endif
%ifarch %{ix86} x86_64
%{_libdir}/dri/crocus_dri.so
%{_datadir}/drirc.d/00-crocus-defaults.conf
%{_libdir}/dri/iris_dri.so
%{_datadir}/drirc.d/00-iris-defaults.conf
%if 0%{?with_i915}
%{_libdir}/dri/i915_dri.so
%endif
%endif
%ifnarch s390x
%if 0%{?with_asahi}
%{_libdir}/dri/apple_dri.so
%{_libdir}/dri/asahi_dri.so
%{_datadir}/drirc.d/00-asahi-defaults.conf
%endif
%if 0%{?with_d3d12}
%{_libdir}/dri/d3d12_dri.so
%{_datadir}/drirc.d/00-d3d12-defaults.conf
%endif
%{_libdir}/dri/ingenic-drm_dri.so
%{_libdir}/dri/imx-drm_dri.so
%{_libdir}/dri/imx-lcdif_dri.so
%{_libdir}/dri/kirin_dri.so
%{_libdir}/dri/komeda_dri.so
%{_libdir}/dri/mali-dp_dri.so
%{_libdir}/dri/mcde_dri.so
%{_libdir}/dri/mxsfb-drm_dri.so
%{_libdir}/dri/rcar-du_dri.so
%{_libdir}/dri/stm_dri.so
%endif
%if 0%{?with_vc4}
%{_libdir}/dri/vc4_dri.so
%endif
%if 0%{?with_v3d}
%{_libdir}/dri/v3d_dri.so
%{_datadir}/drirc.d/00-v3d-defaults.conf
%endif
%if 0%{?with_freedreno}
%{_libdir}/dri/kgsl_dri.so
%{_libdir}/dri/msm_dri.so
%{_datadir}/drirc.d/00-msm-defaults.conf
%endif
%if 0%{?with_etnaviv}
%{_libdir}/dri/etnaviv_dri.so
%endif
%if 0%{?with_tegra}
%{_libdir}/dri/tegra_dri.so
%endif
%if 0%{?with_lima}
%{_libdir}/dri/lima_dri.so
%endif
%if 0%{?with_panfrost}
%{_libdir}/dri/panfrost_dri.so
%{_libdir}/dri/panthor_dri.so
%{_datadir}/drirc.d/00-panfrost-defaults.conf
%endif
%{_libdir}/dri/nouveau_dri.so
%if 0%{?with_vmware}
%{_libdir}/dri/vmwgfx_dri.so
%{_datadir}/drirc.d/00-vmwgfx-defaults.conf
%endif
%endif
%if 0%{?with_kmsro}
%{_libdir}/dri/armada-drm_dri.so
%{_libdir}/dri/exynos_dri.so
%{_libdir}/dri/gm12u320_dri.so
%{_libdir}/dri/hdlcd_dri.so
%{_libdir}/dri/hx8357d_dri.so
%{_libdir}/dri/ili9163_dri.so
%{_libdir}/dri/ili9225_dri.so
%{_libdir}/dri/ili9341_dri.so
%{_libdir}/dri/ili9486_dri.so
%{_libdir}/dri/imx-dcss_dri.so
%{_libdir}/dri/mediatek_dri.so
%{_libdir}/dri/meson_dri.so
%{_libdir}/dri/mi0283qt_dri.so
%{_libdir}/dri/panel-mipi-dbi_dri.so
%{_libdir}/dri/pl111_dri.so
%{_libdir}/dri/repaper_dri.so
%{_libdir}/dri/rockchip_dri.so
%{_libdir}/dri/rzg2l-du_dri.so
%{_libdir}/dri/ssd130x_dri.so
%{_libdir}/dri/st7586_dri.so
%{_libdir}/dri/st7735r_dri.so
%{_libdir}/dri/sti_dri.so
%{_libdir}/dri/sun4i-drm_dri.so
%{_libdir}/dri/udl_dri.so
%{_libdir}/dri/verisilicon_dri.so
%{_libdir}/dri/vkms_dri.so
%{_libdir}/dri/zynqmp-dpsub_dri.so
%endif
%if 0%{?with_vulkan_hw}
%{_libdir}/dri/zink_dri.so
%{_datadir}/drirc.d/00-zink-defaults.conf
%endif
%if 0%{?with_va}
%{_libdir}/dri/nouveau_drv_video.so
%if 0%{?with_r600}
%{_libdir}/dri/r600_drv_video.so
%endif
%if 0%{?with_radeonsi}
%{_libdir}/dri/radeonsi_drv_video.so
%endif
%if 0%{?with_d3d12}
%{_libdir}/dri/d3d12_drv_video.so
%endif
%{_libdir}/dri/virtio_gpu_drv_video.so
%if 0%{?with_vulkan_hw}
%{_libdir}/dri/zink_drv_video.so
%endif
%endif

%if 0%{?with_d3d12}
%files dxil-devel
%{_bindir}/spirv2dxil
%{_libdir}/libspirv_to_dxil.a
%{_libdir}/libspirv_to_dxil.so
%endif

%files vulkan-drivers
%if 0%{?with_nvk}
%license LICENSE.dependencies
%if 0%{?vendor_nvk_crates}
%license cargo-vendor.txt
%endif
%endif
%{_libdir}/libvulkan_lvp.so
%{_datadir}/vulkan/icd.d/lvp_icd.*.json
%{_datadir}/drirc.d/00-lavapipe-defaults.conf
%{_libdir}/libVkLayer_MESA_device_select.so
%{_datadir}/vulkan/implicit_layer.d/VkLayer_MESA_device_select.json
%if 0%{?with_virtio}
%{_libdir}/libvulkan_virtio.so
%{_datadir}/vulkan/icd.d/virtio_icd.*.json
%{_datadir}/drirc.d/00-venus-defaults.conf
%endif
%if 0%{?with_vulkan_hw}
%{_libdir}/libvulkan_radeon.so
%{_datadir}/drirc.d/00-radv-defaults.conf
%{_datadir}/drirc.d/01-radv-performance.conf
%{_datadir}/vulkan/icd.d/radeon_icd.*.json
%if 0%{?with_nvk}
%{_libdir}/libvulkan_nouveau.so
%{_datadir}/vulkan/icd.d/nouveau_icd.*.json
%{_datadir}/drirc.d/00-nvk-defaults.conf
%endif
%if 0%{?with_d3d12}
%{_libdir}/libvulkan_dzn.so
%{_datadir}/vulkan/icd.d/dzn_icd.*.json
%{_datadir}/drirc.d/00-dzn-defaults.conf
%endif
%ifarch %{ix86} x86_64
%{_libdir}/libvulkan_intel.so
%{_datadir}/vulkan/icd.d/intel_icd.*.json
%{_datadir}/drirc.d/00-anv-defaults.conf
%{_libdir}/libvulkan_intel_hasvk.so
%{_datadir}/vulkan/icd.d/intel_hasvk_icd.*.json
%{_datadir}/drirc.d/00-hasvk-defaults.conf
%endif
%ifarch aarch64 x86_64 %{ix86}
%if 0%{?with_asahi}
%{_libdir}/libvulkan_asahi.so
%{_datadir}/vulkan/icd.d/asahi_icd.*.json
%{_datadir}/drirc.d/00-hk-defaults.conf
%endif
%{_libdir}/libvulkan_broadcom.so
%{_datadir}/vulkan/icd.d/broadcom_icd.*.json
%{_datadir}/drirc.d/00-v3dv-defaults.conf
%{_libdir}/libvulkan_freedreno.so
%{_datadir}/vulkan/icd.d/freedreno_icd.*.json
%{_datadir}/drirc.d/00-turnip-defaults.conf
%{_libdir}/libvulkan_panfrost.so
%{_datadir}/vulkan/icd.d/panfrost_icd.*.json
%{_datadir}/drirc.d/00-panvk-defaults.conf
%{_libdir}/libvulkan_powervr_mesa.so
%{_datadir}/vulkan/icd.d/powervr_mesa_icd.*.json
%{_datadir}/drirc.d/00-pvr-defaults.conf
%endif
%endif

%changelog
* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~26.git.8d2f221f-7
- Update to commit 8d2f221fb675f26970e3b22b6d65bec5a3ef4e1d

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~25.git.fa5a7cc1-7
- Update to commit fa5a7cc10e98af16023c67eb7ecd6a9d679682a7

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~24.git.aa47b297-7
- Update to commit aa47b297c3f204b450172e72382b2a5106a1078a

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~23.git.85ce2568-7
- Rebased hk-placed-map.patch onto mesa cabff485 (hk_image.h context moved by the new plane offset fie
- all 6 spec patches apply with --fuzz=0

* Tue Dec 01 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~23.git.85ce2568-6
- Update to commit 85ce2568c1ce8e58629696ea1e2ba9232ecbdb37

* Mon Nov 30 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~22.git.fe06c784-6
- Update to commit fe06c784531ec3c4eef39465c43953215a8bf769

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~21.git.681b4df9-6
- Update to commit 681b4df9a55dd94315f87011ea9a6ec27d3a96bb

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~20.git.4f50d60c-6
- Update to commit 4f50d60c24de7444495a909cdb8cc2da0a68d399

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~19.git.7f6d8691-6
- Update to commit 7f6d86918977233af5cdd51e77cbe263c9f37362

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~18.git.fe8e268f-6
- Update to commit fe8e268fa378c2fde8f1109e710fccda15566139

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~17.git.651a12d3-6
- Package verisilicon kmsro DRI driver

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~17.git.651a12d3-5
- Update to commit 651a12d357cefc7ee30f53f6bed0422d51202040

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~16.git.e60f97fa-5
- Update to commit e60f97fa459decad2737ec34b75f9bb9f00476d8

* Thu Nov 26 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~15.git.edce88a3-5
- Update to commit edce88a39ed49284ad18b2745eb1b592fd5d0440

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~14.git.be909f56-5
- Update to commit be909f5694db1ac2fd6dcef6bc80f5d56c9922b3

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~13.git.d31140da-5
- Update to commit d31140da86c68e665afb20119f9248beab56c65b

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~12.git.c950b8d6-5
- Update to commit c950b8d67f3d2522083ad2bd08f51feda21cf717

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~11.git.bb986060-5
- Update to commit bb986060e01093a611b962b32fcc90b8d961b706

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~10.git.ef594386-5
- Update to commit ef594386e28b9a01ab00d2190d5960d3eee8fe04

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~9.git.48776e71-5
- Update to commit 48776e71f597c299ae5bebcdd1428766b63ab7db

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~8.git.2860cb49-5
- Update to commit 2860cb498672a6cf5c36202039f9cc3eeed26849

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~7.git.7e9f4cb0-5
- Update to commit 7e9f4cb0db6fe51bd90c6ac1002f19fb15c9b5cf

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~6.git.91675a98-5
- Update to commit 91675a984a60c361cf3a7dd63811b64d04287bea

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~5.git.8ea8bde3-5
- Update to commit 8ea8bde348ef4abab8f7bcb178199738eb5c1604

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~4.git.93f80e51-5
- Update to commit 93f80e5145775753ed2589379add4eeb48b377fe

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~3.git.6c09d07c-5
- Drop bundled wayland-protocols files from buildroot

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~3.git.6c09d07c-4
- Bundle wayland-protocols 1.50 on f43

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~3.git.6c09d07c-3
- Update to commit 6c09d07c567eb8c9624b4026e49d09fd83166ae0

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~2.git.13baeb70-3
- Add xml crate for panfrost kraid

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~2.git.13baeb70-2
- Add bitflags crate for panfrost kraid
- Drop hk-shader-destroy-uaf (fixed upstream)
- Rebase hk-heap-overflow onto drirc heap size

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~2.git.13baeb70-1
- Update to commit 13baeb70c066a9f82d2bcfb29f06e4865212affa

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~1.git.335d5698-1
- Replace date snapshot with bumpver

* Tue Oct 20 2026 lacamar <lchlnm@pm.me> - 27.0.0~git20261017.335d5698-4
- hk: fix use-after-free in shader destroy

* Sun Oct 18 2026 lacamar <lchlnm@pm.me> - 27.0.0~git20261017.335d5698-3
- asahi: non-blocking query result polling

* Sat Oct 17 2026 lacamar <lchlnm@pm.me> - 27.0.0~git20261017.335d5698-2
- Disable d3d12 on f43

* Sat Oct 17 2026 lacamar <lchlnm@pm.me> - 27.0.0~git20261017.335d5698-1
- Update to 335d5698
- Rebase hk-heap-overflow patch
- Drop anti-lag layer (removed upstream)
- Package zink VA driver

* Mon Oct 12 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-7
- Drop lighter CDM barrier (mesa!44041)
- Fix GPU timeouts in Lightroom

* Mon Oct 12 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-6
- hk: lighter CDM barrier between dispatches (mesa!44041)
- ~40% less per-dispatch overhead for compute (LLM) workloads

* Sun Oct 11 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-5
- asahi: upstream writeback copy shadows
- Flush+invalidate WB source before shadow copy
- Fix OpenClonk 5 fps

* Sun Oct 11 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-4
- asahi: writeback shadows only from 64 KiB
- Fix BAR 5 fps

* Thu Oct 08 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-3
- asahi: no writeback upgrade on copy shadows
- Fix stale GPU-written buffers (Amnesia Rebirth DRS)

* Sun Oct 04 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-2
- Honeykrisp: load depth/stencil on LOAD_OP_NONE
- Fix DXVK tiler-mode black frames (Dead Space 2)
- Honeykrisp: fix placed maps of driver-mapped memory (wow64)
- Honeykrisp: fix >16 VS inputs (DXVK D3D9 FF black)

* Sat Oct 03 2026 lacamar <lchlnm@pm.me> - 26.3.0~git20261003.888a19e2-1
- mesa main snapshot
- Honeykrisp: 512 MiB geometry heap (HK_HEAP_MB)
- Honeykrisp: wrap on heap overflow, no GPU abort
