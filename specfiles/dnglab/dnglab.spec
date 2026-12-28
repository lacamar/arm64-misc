%undefine __brp_mangle_shebangs

Name:           dnglab
Version:        0.9.0
Release:        2%{?dist}
Summary:        Camera RAW to DNG file format converter

License:        LGPL-2.1-only
URL:            https://github.com/dnglab/dnglab
Source0:        %{url}/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz
# Not upstream: --full-size-preview renders the DNG preview from raw data
Patch0:         0001-full-size-preview.patch
# Not upstream: LibRaw-style auto-bright in the default develop pipeline
Patch1:         0002-auto-bright-preview.patch
# Adobe DNG Converter parity: keep camera Make/lens/EXIF tags. Not upstream.
Patch2:         0003-preserve-camera-exif-and-lens.patch
# Adobe DNG Converter parity: makernotes in DNGPrivateData (ARW). Not upstream.
Patch3:         0004-adobe-dng-private-data.patch
# Adobe DNG Converter parity: per-camera DNG tags (ILCE-7RM3). Not upstream.
Patch4:         0005-adobe-dng-camera-tags.patch

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
Recommends:     libjxl

%description
DNGlab is a fast, cross-platform converter for camera RAW images to the
Digital Negative (DNG) format, written in Rust. It also supports the reverse
operation, extracting the original raw file that is embedded in a DNG.

%prep
%autosetup -n %{name}-%{version} -p1
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
%cargo_build
target/rpm/%{name}-mangen manpages
for shell in bash fish zsh; do
    target/rpm/%{name} completions $shell > %{name}.$shell
done

%install
install -Dm755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}

install -Dm644 -t %{buildroot}%{_mandir}/man1 manpages/*.1

install -Dm644 %{name}.bash %{buildroot}%{bash_completions_dir}/%{name}
install -Dm644 %{name}.fish %{buildroot}%{fish_completions_dir}/%{name}.fish
install -Dm644 %{name}.zsh %{buildroot}%{zsh_completions_dir}/_%{name}

%check
%cargo_test -- -p rawler -p dnglab_lib --lib

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_mandir}/man1/%{name}*.1*
%{bash_completions_dir}/%{name}
%{fish_completions_dir}/%{name}.fish
%{zsh_completions_dir}/_%{name}

%changelog
* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.0-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.0-1
- Update to 0.9.0
- Port patches to 0.9.0
- Generate man pages and completions at build time
- Recommend libjxl
- Run tests

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-7
- Drop anda-srpm-macros build dependency

* Wed Sep 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-6
- Keep camera LensModel/LensSpecification, don't substitute lens DB names
- Write camera EXIF Make (e.g. SONY)
- Copy ExifVersion, FileSource, SceneType, CustomRendered, DigitalZoomRatio,
  FocalLengthIn35mmFormat, Contrast, Saturation, Sharpness
- Derive ApertureValue/ShutterSpeedValue
- Always write OriginalRawFileName
- Fix Tamron 35-150mm F2-2.8 (A058) max aperture
- Store ARW makernotes + SR2 data in DNGPrivateData
- Add BaselineExposure/Noise/Sharpness, BayerGreenSplit, CameraCalibration,
  FocalPlaneResolution for ILCE-7RM3
- Add AnalogBalance, LinearResponseLimit, ShadowScale, AntiAliasStrength
- Round color matrices instead of truncating
- 256px thumbnail

* Tue Sep 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-5
- Add an auto-bright exposure-normalization step to RawDevelop's default
  pipeline, closing the gap between the --full-size-preview render and a
  properly-exposed shot as rendered by other raw viewers (e.g. swayimg,
  via LibRaw's dcraw_process() with its default auto-bright). See
  0002-auto-bright-preview.patch.

* Tue Sep 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-4
- 0.8.0-3 built with a stale cached copy of 0001-full-size-preview.patch from
  ~/.local/rpm/sources/dnglab/ (mx-rpm doesn't re-sync a local Patch0 already
  present there), so it shipped without the writer.rs fix below despite the
  changelog claiming it. Re-synced the source-dir patch copy and rebuilt.

* Tue Sep 01 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-3
- Fix --full-size-preview to actually produce a full-size preview:
  DngWriter::preview() (rawler/src/dng/writer.rs) was unconditionally
  resizing the preview subframe to fit 1024x768 regardless of source, so
  the 0.8.0-2 patch only changed where the pre-resize image came from
  (embedded JPEG vs. full raw develop) without changing the output size.
  Thread full_size_preview through to preview() and skip the resize cap
  when it's set.

* Sun Aug 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-2
- Add patch for a --full-size-preview convert/ftpserver flag (renders the DNG
  preview/thumbnail from the full raw data instead of the camera's own,
  often much smaller, embedded preview)

* Sun Aug 30 2026 Lachlan Marie <lchlnm@pm.me> - 0.8.0-1
- Initial packaging
