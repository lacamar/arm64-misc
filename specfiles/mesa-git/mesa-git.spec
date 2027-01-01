## START: Set by rpmautospec
## (rpmautospec version 0.8.4)
## RPMAUTOSPEC: autorelease, autochangelog
%define autorelease(e:s:pb:n) %{?-p:0.}%{lua:
    release_number = 1;
    base_release_number = tonumber(rpm.expand("%{?-b*}%{!?-b:1}"));
    print(release_number + base_release_number - 1);
}%{?-e:.%{-e*}}%{?-s:.%{-s*}}%{!?-n:%{?dist}}
## END: Set by rpmautospec

%global with_hardware 1
%global with_kmsro 1
%global with_radeonsi 1
%global with_spirv_tools 1
%global with_vmware 1
%global with_vulkan_hw 1
%global with_r300 1
%global with_r600 1
%global with_opencl 1
%global with_va 1
%global with_nvk 1
%global with_teflon 1
%global with_asahi 1
%global with_etnaviv 1
%global with_lima 1
%global with_tegra 1
%global with_vc4 1
%global with_v3d 1
%global with_freedreno 1
%global with_panfrost 1
%global with_libunwind 1
%global with_lmsensors 1
%global with_virtio 1

%bcond_without valgrind

%global vulkan_drivers swrast,amd,asahi,broadcom,freedreno,panfrost,imagination,nouveau,virtio

# We've gotten a report that enabling LTO for mesa breaks some games. See
# https://bugzilla.redhat.com/show_bug.cgi?id=1862771 for details.
# Disable LTO for now
%global _lto_cflags %nil

Name:           mesa
Summary:        Mesa graphics libraries
%global commit d30241669c54e56c78c8981bd147c438da8938f0
%global shortcommit %{sub %{commit} 1 8}
%global bumpver 42
%global ver 27.0.0
Version:        %{ver}~%{bumpver}.git.%{shortcommit}
Release:        4%{?dist}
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
BuildRequires:  cargo-rpm-macros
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

%description
%{summary}.

%package filesystem
Summary:        Mesa driver filesystem
Provides:       mesa-dri-filesystem = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-omx-drivers < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-libd3d < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-libd3d-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-vdpau-drivers < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-dxil-devel < %{?epoch:%{epoch}:}%{version}-%{release}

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

%package vulkan-drivers
Summary:        Mesa Vulkan drivers
Requires:       vulkan%{_isa}
Requires:       %{name}-filesystem%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      mesa-vulkan-devel < %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes:      VK_hdr_layer < 1

%description vulkan-drivers
The drivers with support for the Vulkan API.

%prep
%autosetup -C -n mesa-%{commit} -p1
cp %{SOURCE1} docs/
mkdir subprojects/venus-protocol-1.1.3
tar -xf %{SOURCE2} -C subprojects/venus-protocol-1.1.3 --strip-components=1
%if 0%{?fedora} && 0%{?fedora} < 44
tar -xf %{SOURCE3} -C subprojects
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
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires
%endif


%build
# ensure standard Rust compiler flags are set
export RUSTFLAGS="%build_rustflags"

%if 0%{?with_nvk}
# So... Meson can't actually find them without tweaks
export MESON_PACKAGE_CACHE_DIR="%{cargo_registry}/"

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
  -Dgallium-drivers=llvmpipe,virgl,nouveau%{?with_r300:,r300}%{?with_vmware:,svga}%{?with_radeonsi:,radeonsi}%{?with_r600:,r600}%{?with_asahi:,asahi}%{?with_freedreno:,freedreno}%{?with_etnaviv:,etnaviv}%{?with_tegra:,tegra}%{?with_vc4:,vc4}%{?with_v3d:,v3d}%{?with_lima:,lima}%{?with_panfrost:,panfrost}%{?with_vulkan_hw:,zink}%{?with_teflon:,ethosu,rocket} \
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
  -Dintel-rt=disabled \
  -Dmicrosoft-clc=disabled \
  -Dllvm=enabled \
  -Dshared-llvm=enabled \
  -Dvalgrind=%{?with_valgrind:enabled}%{!?with_valgrind:disabled} \
  -Dbuild-tests=false \
  -Dandroid-libbacktrace=disabled \
  -Dspirv-tools=%{?with_spirv_tools:enabled}%{!?with_spirv_tools:disabled} \
  %{nil}
%meson_build

%if 0%{?with_nvk}
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies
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
%if 0%{?with_asahi}
%{_libdir}/dri/apple_dri.so
%{_libdir}/dri/asahi_dri.so
%{_datadir}/drirc.d/00-asahi-defaults.conf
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
%{_libdir}/dri/virtio_gpu_drv_video.so
%if 0%{?with_vulkan_hw}
%{_libdir}/dri/zink_drv_video.so
%endif
%endif

%files vulkan-drivers
%if 0%{?with_nvk}
%license LICENSE.dependencies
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

%changelog
* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 27.0.0~42.git.d3024166-4
- Update to commit d30241669c54e56c78c8981bd147c438da8938f0

* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 27.0.0~41.git.c6a080dd-4
- mesa-git updated to c6a080dd
- download failure was transient, no spec fix needed

* Fri Jan 01 2027 Lachlan Marie <lchlnm@pm.me> - 27.0.0~41.git.c6a080dd-3
- Update to commit c6a080ddd9ec2ab096cc7ead97fe4dca7eb892e6

* Thu Dec 31 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~40.git.58359c28-3
- Update to commit 58359c2840f33668cfa6b007a87f7e31a9552930

* Tue Dec 29 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~39.git.44a9ebbe-3
- Update to commit 44a9ebbe9aaeace0453740a28a2db275d8d0604d

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~38.git.7a4b009b-3
- Update to commit 7a4b009ba4ec0c57f04bd394ccc35195bf210782

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~37.git.dd5574cd-3
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~37.git.dd5574cd-2
- Update to commit dd5574cdd7788214e386b100aff669afe0bd6594

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~36.git.6bdce2d3-2
- Update to commit 6bdce2d3e53f35b3bed209688bffe83c0757b272

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~35.git.34e5db89-2
- Update to commit 34e5db8952f1ab54c9559cb9c8580ab6acd25218

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~34.git.c2d46a57-2
- Accept any GitLab archive format and prefix

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~34.git.c2d46a57-1
- Update to commit c2d46a57663d350251897cd992104dee64c81ff7

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~33.git.14add24d-1
- Update to commit 14add24d6bee5c73feec77925fec4059091baf05

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~33.git.e99b71e8-1
- Update to commit e99b71e85bcc7d11cc5c3241160febd35662f983

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~33.git.bd5b39be-1
- Update to commit bd5b39bee6a1b95ea93b472db203a04928d9e6e6

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~32.git.0db4b3b3-1
- Update to commit 0db4b3b3d66574bfe6e977f440b9d7c4c84e541e

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~32.git.8b053136-1
- Update to commit 8b05313634e050d34029349d9ca14b6e844db47f

* Mon Dec 21 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~32.git.a9441627-1
- Update to commit a9441627c9a2e98470315328e392680e56043a9a

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~31.git.116fd763-1
- Update to commit 116fd763a9c37eb13ad8988f5b90e6fd9a0f28bf

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~31.git.3330365c-1
- Update to commit 3330365c239819d7be054920f5d0485bed909b89

* Sat Dec 19 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~31.git.46414519-1
- Update to commit 46414519dbffc0965b143e50c6221fb4020b38a4

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.7ca2d98f-1
- Update to commit 7ca2d98f95fdc68c67a5c70204a0192a8f8da3cd

* Thu Dec 17 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.180d2242-1
- Update to commit 180d2242afc84aaab636410cc65cf5cb5f9a048b

* Tue Dec 15 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.ece7d612-1
- Update to commit ece7d612c4ba40dd8069b79757e9768c97280180

* Mon Dec 14 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.dbfb907d-1
- Update to commit dbfb907dbf0dcc32f49434c7d4d1ba81876ad280

* Sat Dec 12 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.83befa83-1
- Update to commit 83befa83fda161160332e4ecfd94a19d93f17784

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.807e901f-1
- Update to commit 807e901f790f1b81a90080dba65d4378b882fe33

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.d8664fbd-1
- Update to commit d8664fbd94458b26dd899dd8b81504c25a1da31b

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.972981f9-1
- Update to commit 972981f9e36132dc5ef1160fa2367b0b991db0b8

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.1b3cfd40-1
- Update to commit 1b3cfd4035298bb141d8d14e4e45f34d1afb2ebd

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~30.git.6442e344-8
- Update to commit 6442e3441eddc7c0d5c56701ade538121ed67e7d

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~29.git.5c23a0ad-8
- Update to commit 5c23a0adeddf2638eb8359271d6d881b8f695659

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~28.git.4f94f0cd-8
- Update to commit 4f94f0cdd72621fbba60ff9f690ce78ddd2068b7

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~27.git.14a8017a-8
- Update to commit 14a8017aafb87f471b43274912ca75947c04c6a1

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 27.0.0~26.git.8d2f221f-8
- Drop RHEL, x86 and s390x conditionals
- Drop d3d12 and dzn
- Drop vendored NVK crates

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
