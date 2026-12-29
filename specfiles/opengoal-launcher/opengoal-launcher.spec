%global tag 2.13.3
%global bumpver 0
%global commit 40ab350f76ff3dc45def1fb46f4ebe3fe6a08c41
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global debug_package %{nil}
%global appid OpenGOAL-Launcher
%global jakcommit efb21c3e8c5a40a74f2e86510f915da55eaeba34
%global jakraw https://raw.githubusercontent.com/open-goal/jak-project/%{jakcommit}/game/assets

Name:           opengoal-launcher
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        1%{?dist}
Summary:        Launcher for OpenGOAL (Jak and Daxter trilogy PC port)
License:        ISC
URL:            https://github.com/open-goal/launcher
Source0:        %{url}/archive/%{commit}/launcher-%{commit}.tar.gz
Source1:        opengoal-play
Source10:       %{jakraw}/jak1/app64.png#/jak1-64.png
Source11:       %{jakraw}/jak1/app256.png#/jak1-256.png
Source12:       %{jakraw}/jak2/app64.png#/jak2-64.png
Source13:       %{jakraw}/jak2/app256.png#/jak2-256.png
Source14:       %{jakraw}/jak3/app64.png#/jak3-64.png
Source15:       %{jakraw}/jak3/app256.png#/jak3-256.png
# Use system opengoal tooling, hide x86 downloads, native wayland for gk
Patch0:         0001-linux-aarch64.patch

ExclusiveArch:  aarch64

BuildRequires:  cargo
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  rust
BuildRequires:  nodejs-npm
BuildRequires:  pkgconfig(webkit2gtk-4.1)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(libsoup-3.0)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(librsvg-2.0)
BuildRequires:  desktop-file-utils

Requires:       opengoal
Requires:       webkit2gtk4.1
Requires:       jq

%description
Official launcher for OpenGOAL. Uses the system opengoal package as its
tooling version.

%prep
%autosetup -n launcher-%{commit} -p1
# Fedora rust lags upstream MSRV
sed -i '/^rust-version/d' src-tauri/Cargo.toml
grep -rlZE 'trim_(prefix|suffix)\(' src-tauri/src | xargs -0r sed -i 's/\.trim_prefix(/.trim_start_matches(/; s/\.trim_suffix(/.trim_end_matches(/'

%build
npm install --no-save --prefix .yarnbin yarn@1
export PATH=$PWD/.yarnbin/node_modules/.bin:$PATH YARN_CACHE_FOLDER=$PWD/.yarn-cache
yarn install --frozen-lockfile
export CFLAGS="${CFLAGS//-O2/}"
yarn tauri build --no-bundle

%install
install -Dpm0755 src-tauri/target/release/%{appid} %{buildroot}%{_bindir}/%{name}
for s in 32 128; do
  install -Dpm0644 src-tauri/icons/${s}x${s}.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/%{appid}.png
done
install -Dpm0644 src-tauri/icons/128x128@2x.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{appid}.png
install -Dpm0644 src-tauri/icons/icon.png %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/%{appid}.png
install -dm0755 %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/%{name}.desktop <<EOF
[Desktop Entry]
Type=Application
Name=OpenGOAL Launcher
Comment=%{summary}
Exec=%{name}
Icon=%{appid}
Categories=Game;
StartupWMClass=%{name}
EOF
install -Dpm0755 %{SOURCE1} %{buildroot}%{_bindir}/opengoal-play
while read -r game title; do
  for s in 64 256; do
    install -Dpm0644 %{_sourcedir}/$game-$s.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/opengoal-$game.png
  done
  cat > %{buildroot}%{_datadir}/applications/opengoal-$game.desktop <<DESKTOP
[Desktop Entry]
Type=Application
Name=$title
Comment=Play with OpenGOAL
Exec=opengoal-play $game
Icon=opengoal-$game
Categories=Game;
StartupWMClass=opengoal-$game
DESKTOP
done <<GAMES
jak1 Jak and Daxter: The Precursor Legacy
jak2 Jak II
jak3 Jak 3
GAMES
desktop-file-validate %{buildroot}%{_datadir}/applications/*.desktop

%files
%license LICENSE
%doc README.md
%{_bindir}/%{name}
%{_bindir}/opengoal-play
%{_datadir}/applications/*.desktop
%{_datadir}/icons/hicolor/*/apps/*.png

%changelog
* Tue Dec 29 2026 Lachlan Marie <lchlnm@pm.me> - 2.13.3^0.git.40ab350-1
- Update to 2.13.3

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 2.13.2^0.git.e4b51d1-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 2.13.2^0.git.e4b51d1-1
- Update to 2.13.2

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - 2.13.1^1.git.9cdf11a-1
- Update to 2.13.1

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 2.13.0^1.git.77d43f4-1
- Update to 2.13.0

* Wed Dec 16 2026 Lachlan Marie <lchlnm@pm.me> - 2.12.1^1.git.966f425-1
- Update to 2.12.1
- Rebase aarch64 patch

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^4.git.c48106d-3
- Update to commit c48106de9cf0b2eb59b33fbb4b39c7805cfdd536

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^3.git.96da540-3
- Update to commit 96da540c191f43d93a21c6ed63763c562a4e5502

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^2.git.e5d3e97-3
- Avoid trim_prefix/trim_suffix (rust 1.100)

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^2.git.e5d3e97-2
- Relax MSRV to packaged rust

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^2.git.e5d3e97-1
- Update to commit e5d3e97a99dcdcd7d103ebd5987f75a6935d95a9

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^1.git.9e4fc05-1
- Normalize spec for mx-rpm -U

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^1.git.9e4fc05-1
- Update to commit 9e4fc050d98ed452e7e340b62c981e3df00699c0

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.2^0.git.a32643d-1
- Update to 2.11.2
- Drop -O2 from CFLAGS for aws-lc-sys jitterentropy

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.1^1.git.7e1c23b-4
- Match launcher desktop file to app_id

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.1^1.git.7e1c23b-3
- Add Jak 1-3 desktop entries
- Add opengoal-play
- Per-game wayland app_id

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.1^1.git.7e1c23b-2
- Bootstrap yarn via npm

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 2.11.1^1.git.7e1c23b-1
- Initial package
- Use system opengoal tooling
- Native wayland for gk
