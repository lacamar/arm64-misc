%bcond_without check

%global cargo_install_lib 0

# We want panic backtraces to work without installing the debuginfo package,
# so we leave the debuginfo in the main binary.
%global debug_package %{nil}
%global __strip /bin/true

# To reduce the file size, do some convincing of rust-srpm-macros
# to leave alone the chosen debug settings from Cargo.toml.
%global rustflags_debuginfo please-remove-me
%global build_rustflags %{shrink:
  -Copt-level=%rustflags_opt_level
  -Ccodegen-units=%rustflags_codegen_units
  -Cstrip=none
  %{expr:0%{?_include_frame_pointers} ? "-Cforce-frame-pointers=yes" : ""}
  -Clink-arg=-Wl,-z,relro
  -Clink-arg=-Wl,-z,now
  %[0%{?_package_note_status} ? "-Clink-arg=%_package_note_flags" : ""]
  --cap-lints=warn
}

# Convince rust-srpm-macros to use Cargo.lock with the Smithay commit.
%global __cargo_common_opts %{?_smp_mflags} -Z avoid-dev-deps --locked

%global bumpver 0
%global tag 26.12
%global commit 916ab0abcf2f5cb1021fd9c8e10689c01908aa54
%global shortcommit %{sub %{commit} 1 8}
%global smithay_commit 0bb29c0e6719d72b8f77dfdd95d79cf0b6e78497

Name:           niri
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        1%{?dist}
Summary:        Scrollable-tiling Wayland compositor

SourceLicense:  GPL-3.0-or-later

License:        ((MIT OR Apache-2.0) AND BSD-3-Clause) AND ((MIT OR Apache-2.0) AND Unicode-3.0) AND (0BSD OR MIT OR Apache-2.0) AND Apache-2.0 AND (Apache-2.0 AND MIT) AND (Apache-2.0 OR MIT) AND (Apache-2.0 OR MIT OR Unlicense) AND (Apache-2.0 WITH LLVM-exception OR Apache-2.0 OR MIT) AND BSD-2-Clause AND (BSD-2-Clause OR Apache-2.0 OR MIT) AND (BSD-3-Clause OR MIT OR Apache-2.0) AND GPL-3.0-or-later AND ISC AND MIT AND (MIT OR Apache-2.0) AND (MIT OR Apache-2.0 OR LGPL-2.1-or-later) AND (MIT OR Apache-2.0 OR Zlib) AND (MIT OR Zlib OR Apache-2.0) AND MPL-2.0 AND (Unlicense OR MIT) AND Zlib AND (Zlib OR Apache-2.0 OR MIT)
# LICENSE.dependencies contains a full license breakdown

URL:            https://github.com/niri-wm/niri
VCS:            git+%{url}#%{commit}:
Source:         %{url}/archive/%{commit}/niri-%{shortcommit}.tar.gz
Source1:        https://github.com/Smithay/smithay/archive/%{smithay_commit}/smithay-%{sub %{smithay_commit} 1 8}.tar.gz
Source2:        niri-battery.kdl
Patch:          niri-local-tweaks.patch
# https://github.com/niri-wm/niri/pull/4485
Patch:          niri-pr4485.patch
# https://github.com/niri-wm/niri/pull/4365
Patch:          niri-pr4365.patch
# https://github.com/niri-wm/niri/pull/4295
Patch:          niri-pr4295.patch
# https://github.com/niri-wm/niri/pull/4574
Patch:          niri-pr4574.patch
# https://github.com/niri-wm/niri/pull/4330
Patch:          niri-pr4330.patch
Patch:          niri-scratchpad.patch
Patch:          niri-session-management.patch
# https://github.com/niri-wm/niri/pull/3956
Patch:          niri-pr3956.patch
Patch:          niri-wp-protocols.patch
# https://github.com/niri-wm/niri/pull/4118
Patch:          niri-pr4118.patch
Patch:          niri-smithay-apple-planes.patch
Patch:          niri-gestures.patch
Patch:          niri-color-management.patch
Patch:          niri-xdg-toplevel-icon.patch
Patch:          niri-smithay-toplevel-icon-dead-client.patch
Patch:          niri-vulkan.patch
# move-column-to-index --id without focus shift; niri msg action --no-animation
Patch:          niri-move-column-by-id.patch
# wlr-output-power-management-v1
Patch:          niri-output-power.patch
# scratchpad windows as tray items
Patch:          niri-scratchpad-tray.patch
Patch:          niri-scratchpad-backdrop.patch
Patch:          niri-fifo-orphan-surfaces.patch
Patch:          niri-power-include.patch
Patch:          niri-vulkan-staging-pool.patch
Patch:          niri-max-fps.patch
Patch:          niri-frame-callback-rate.patch
Patch:          niri-vulkan-damage-render-area.patch
Patch:          niri-edr.patch
Patch:          niri-vulkan-offscreen-pre.patch
Patch:          niri-night-light.patch

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  pkgconfig(udev)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  wayland-devel
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pipewire-devel
BuildRequires:  pango-devel
BuildRequires:  libshaderc-devel
BuildRequires:  cairo-gobject-devel
# Needed for pipewire-rs
BuildRequires:  clang
# Needed for some tests with a surfaceless EGL renderer
BuildRequires:  mesa-libEGL

Requires:       mesa-dri-drivers
Requires:       mesa-libEGL

# Loaded through dlopen
Requires:       libwayland-server

# Integrated Xwayland support
Requires:       xwayland-satellite >= 0.7

# Portal implementations used by niri
Recommends:     xdg-desktop-portal-gtk
Recommends:     xdg-desktop-portal-gnome
Recommends:     gnome-keyring

# Suggested utilities
Recommends:     fuzzel
Recommends:     swaylock
Recommends:     waybar
Recommends:     swaybg

%description
A scrollable-tiling Wayland compositor.

Windows are arranged in columns on an infinite strip going to the right.
Opening a new window never causes existing windows to resize.

%prep
%setup -q -n niri-%{commit} -a1
mv smithay-%{smithay_commit} smithay
sed -i "/^source = \"git+https:\/\/github.com\/Smithay\/smithay.git/d" Cargo.lock
%autopatch -p1

%cargo_prep -N

# We're doing an online build.
sed -i 's/^offline = true$//' .cargo/config.toml

# Final step in leaving alone our debug settings.
sed -i 's/.*please-remove-me$//' .cargo/config.toml

# Set the commit string.
sed -i 's/\[env\]/[env]\nNIRI_BUILD_COMMIT="%{version}"/' .cargo/config.toml

%build
%cargo_build

target/rpm/niri completions bash > ./niri
target/rpm/niri completions fish > ./niri.fish
target/rpm/niri completions zsh > ./_niri

%install
%cargo_install

install -Dm755 -t %{buildroot}%{_bindir} ./resources/niri-session
install -Dm644 -t %{buildroot}%{_datadir}/wayland-sessions ./resources/niri.desktop
install -Dm644 -t %{buildroot}%{_datadir}/xdg-desktop-portal ./resources/niri-portals.conf
install -Dm644 -t %{buildroot}%{_userunitdir} ./resources/niri.service
install -Dm644 -t %{buildroot}%{_userunitdir} ./resources/niri-shutdown.target
install -Dm644 %{SOURCE2} %{buildroot}%{_datadir}/niri/battery.kdl

install -Dm644 -t %{buildroot}%{bash_completions_dir} ./niri
install -Dm644 -t %{buildroot}%{fish_completions_dir} ./niri.fish
install -Dm644 -t %{buildroot}%{zsh_completions_dir} ./_niri

%if %{with check}
%check
%cargo_test -- --workspace --exclude niri-visual-tests
printf 'include "%%s"\n' %{SOURCE2} > battery-check.kdl
target/rpm/niri validate -c battery-check.kdl
%endif

%files
%license LICENSE
%doc README.md
%doc resources/default-config.kdl
%doc docs/wiki
%{_bindir}/niri
%{_bindir}/niri-session
%{_datadir}/wayland-sessions/niri.desktop
%dir %{_datadir}/xdg-desktop-portal
%{_datadir}/xdg-desktop-portal/niri-portals.conf
%{_userunitdir}/niri.service
%{_userunitdir}/niri-shutdown.target
%dir %{_datadir}/niri
%{_datadir}/niri/battery.kdl
%{bash_completions_dir}/niri
%{fish_completions_dir}/niri.fish
%{zsh_completions_dir}/_niri

%changelog
* Wed Dec 30 2026 Lachlan Marie <lchlnm@pm.me> - 26.12^0.git.916ab0ab-1
- Update to 26.12
- Update smithay to 0bb29c0e6719d72b8f77dfdd95d79cf0b6e78497

* Tue Dec 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^43.git.3a0642fb-2
- Update to commit 3a0642fb493f66083c593bc0ec578437168b7550

* Mon Dec 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^42.git.d6754e6c-2
- dnglab 0.9.0-1: ported all five patches to 0.9.0, kept --full-size-preview and auto-bright behaviour
- Fix mesa-git source unpacking
- Update swayimg-git to cd9f912 and drop 0007-font-glyph-overhang.patch, which upstream now implements
- the remaining patches apply unchanged
- yazi-git: update to e6de697 and fix the build with Rust 1.100.1 (enable slice_split_once and vec_try
- Bump swayimg-git to f89e98f and rebase the 0009 configure patch
- the same-size redraw is now upstream

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^42.git.d6754e6c-1
- Raise bumpver to sort above 7ad955d7

* Sun Dec 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^41.git.d6754e6c-2
- Add night-light-exempt window rule
- Add niri-night-light-v1 protocol for exempt regions

* Sat Dec 26 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^41.git.d6754e6c-1
- Update to commit d6754e6ceac9fcbb19c7fd573799d457400b2a3e

* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^41.git.7ad955d7-2
- Fold frame-callback-rate follow-up patches
- Fold HDR on-demand patches into edr patch
- Fold scratchpad hide animation into backdrop patch

* Thu Dec 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^41.git.7ad955d7-1
- Update to commit 7ad955d730e45ebe9eb1401e8101018522630cbb

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^41.git.c8c137d1-1
- Update to commit c8c137d15ad550a5b955b6079d8cae53525df57a
- Update smithay to 907cdaa7
- Rebase pr4118, color-management patches

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^40.git.e94de141-3
- Keep scratchpad open on top and overlay layer clicks

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^40.git.e94de141-2
- Record independent offscreen draws in pre command buffer
- Keep main render pass open during xray blur

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^40.git.e94de141-1
- Update to commit e94de1414e75f4940aa8b2faf99573c44081efd7
- Bump bumpver for upgrade ordering

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^39.git.d9656a7b-1
- Update to commit d9656a7b99bf4f8e53af4bda1912092cbda6bd15
- Update smithay to ac5991ed
- Drop pr4001 patch, pointer warp is upstream
- Rebase pr4118, color-management patches

* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.042784b7-1
- Update to commit 042784b74fa9bcdb94818cd16d65a983981694e9
- Rebase session-management, wp-protocols, pr4118, pr4001 patches
- Rebase color-management, output-power, fifo-orphan-surfaces patches

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.1c42182a-2
- niri-git: updated to 1c42182a and smithay c1328901
- rebased local-tweaks and smithay-apple-planes patches
- patched tree passes cargo check
- lint/test pass

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.1c42182a-1
- Update to commit 1c42182a3e4bc9718dfbd7075c3a18247b14f07c
- Update smithay to c132890145517efe8a114767357afa392b7862dc
- Rebase local-tweaks, smithay-apple-planes patches

* Wed Dec 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.87b89442-1
- Update to commit 87b894424e1e190517690de099542679a0eddb97
- Rebase color-management, vulkan, move-column-by-id patches
- Adapt patch tests to skip-animation workspace actions

* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-10
- Send EDR factor only while HDR content is visible

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-9
- Limit Vulkan render area to damage bbox
- Scissor draws to their damage bbox

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-8
- Skip unfocused throttle for cast targets
- Stamp last callback only when sent
- Wake timer sends to throttled surfaces only
- Keep layout focus unthrottled under layer focus

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-7
- Add per-output max-fps presentation cap

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-6
- Pool Vulkan staging buffers over 1 MiB
- Keep 2 free buffers per size, 32 MiB cap

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-5
- Add hdr on-demand property
- Render SDR when no HDR surface is visible
- Hold HDR 2 s after last HDR surface

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-4
- Add include on-battery property
- Watch UPower OnBattery

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-3
- Ship battery profile at /usr/share/niri/battery.kdl
- Validate battery profile in %%check

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-2
- Add frame-callback-rate-layers option

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.7aa0d0ea-1
- Update to commit 7aa0d0ea570a4d71cc709586a0a709ea9ca97a3a
- Update smithay to 18f064c34da9d5d4aa32f0ba44408e5934f2475c

* Wed Dec 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.b116e1af-1
- Update to commit b116e1af4faee2700529609a11d309fd7ba9e8ec
- Update smithay to 2bfaac35071c939d093102ccb4edec072c55fe5b

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^38.git.cdd93aa1-57
- Update smithay to 908eee4889596c92edcba1a0d1b6d1f505fd4b66

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^37.git.cdd93aa1-57
- Keep fifo throttling on cursor and DnD icon surfaces

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^37.git.cdd93aa1-56
- Signal fifo barriers on surfaces outside a window tree

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^37.git.cdd93aa1-55
- Update to commit cdd93aa124872d7e6e13a8bac95522e688d7583d

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^36.git.531038d8-55
- Update to commit 531038d81871ab68c5d279156333ff52bee4df4b

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^35.git.6a6a6a79-55
- Update to commit 6a6a6a79e010e4e89f48f9b0df511268c8231219

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^34.git.81367d1c-55
- Rebased niri-vulkan.patch onto niri 81367d1c (winit.rs import hunk now keeps upstream Color32F)
- spec updated to commit 81367d1c, bumpver 34

* Fri Dec 04 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^34.git.81367d1c-54
- Update to commit 81367d1c9ba94ad7b137ef4efab6549057e7b7e3
- Rebase niri-vulkan.patch

* Thu Dec 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^33.git.0e0d706c-54
- Update smithay to 57e69728632a5bff49a1f278d5fc1559e847e57e

* Sun Nov 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^32.git.0e0d706c-54
- Update smithay to 840be4e6db402d2c3d92e624955e805a68604454

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^31.git.0e0d706c-54
- Update to commit 0e0d706c3bb7efec978ae4d16190a1c85755dbea

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^30.git.59a6615c-54
- Update to commit 59a6615cca01a19e462964593c94b2e099484aab

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^29.git.6072f67d-54
- Rebase wp-protocols, frame-callback-rate, vulkan patches on offscreen-fps

* Sat Nov 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^29.git.6072f67d-53
- Drop niri-pr4392.patch, superseded by upstream offscreen-fps
- Move find_window_and_output_by into niri-scratchpad.patch

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^29.git.6072f67d-52
- Update smithay to 46643d204d61eef18bfb17faa814559af70504ed

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^28.git.6072f67d-52
- Update to commit 6072f67d9fe0f1c1182f72cc5d4f2ca5f047bf9e
- Update smithay to 54cf9c10fe214066f2e69f43784aafde0d921682

* Wed Nov 25 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^27.git.886f4294-52
- Drop smithay source lines from Cargo.lock in %%prep
- Rebase niri-wp-protocols.patch

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^27.git.886f4294-50
- Update to commit 886f4294f9ab461099c4d85c8127203621a71a72

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^26.git.02ee0585-50
- Update to commit 02ee0585b9da359cb30aa2a13a6023a6e471cc23

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^25.git.2fbc6f3b-50
- Update to commit 2fbc6f3b5b5094098472ed620e28db1fed5fed91

* Mon Nov 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^24.git.b888f40f-50
- Rebase gestures, move-column-by-id patches

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^24.git.b888f40f-49
- Update to commit b888f40f8219ff2464bbb3e1514024b6955e34e2

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^23.git.ef54ab54-49
- Rebase pr4392, wp-protocols, frame-callback-rate, vulkan, scratchpad-backdrop patches on b888f40f
- Drop local decoration_destroyed stub (upstream)

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^23.git.ef54ab54-48
- Fade scratchpad backdrop blur on show and hide

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^23.git.ef54ab54-47
- Fix session-management for open-on-output list

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^23.git.ef54ab54-46
- Fade scratchpad backdrop dim on show and hide

* Sat Nov 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^23.git.ef54ab54-45
- Update to commit ef54ab5421d13ffed2b5fc1f0308998cac4808d0

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^22.git.a855fd51-45
- Update to commit a855fd519f7341d378577da6a7b2763baeb70f79
- Update smithay to a38bb709a0400759b6a4fab6129e0f1dd72808c3

* Fri Nov 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^21.git.f73c1456-45
- Rebase move-column-by-id onto upstream focus flag

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^21.git.f73c1456-44
- Update to commit f73c14563ba3bb29e9d6dd407116ac3df0245577

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^20.git.689c1e91-44
- Rebase session-management, color-management patches

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^20.git.689c1e91-43
- Fix truncated scratchpad-hide-anim patch

* Thu Nov 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^20.git.689c1e91-42
- Animate scratchpad hide with window-close animation

* Wed Nov 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^20.git.689c1e91-41
- Update smithay to 7ff0ede4df2af1ce3500da9ef1ee190d48b49103

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^19.git.689c1e91-41
- Scratchpad backdrop and click-outside work with focus-follows-mouse

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^19.git.689c1e91-40
- Update smithay to 33323a917af13676875c27fb7748ffdaea5f4c2f

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^18.git.689c1e91-40
- Add scratchpad backdrop-dim, backdrop-blur, hide-on-click-outside

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^18.git.689c1e91-39
- Scratchpad tray: one object path per item

* Mon Nov 16 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^18.git.689c1e91-38
- Update to commit 689c1e914a5af782a476e433b79c15554bf5a312
- Update smithay to fd8e3f50f9556aa6c0485989d1d49ff2c5eefae1

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^17.git.da0ab810-38
- Normalize spec for mx-rpm -U

* Sun Nov 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^17.git.da0ab810-38
- Fix abort when client with toplevel icon dies

* Sun Nov 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^17.git.da0ab810-37
- Add scratchpad tray items
- Fix do_action_instantly test call

* Sun Nov 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^17.git.da0ab810-36
- Update to commit da0ab810d463d26da2fa6d9cf9f7abdb1928f9a8
- Rebase pr4118, color-management, vulkan, move-column-by-id patches
- Pass InputTime in gestures, move-column-by-id do_action calls

* Fri Nov 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^16.git.2c0b311b-35
- Update to commit 2c0b311be3004b1376ea8086dc58766f58b709a4
- Refresh patch offsets

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^15.git.bc6d4ec0-34
- Update to commit bc6d4ec00fa422bce3043ba30faefda694c13024
- Update Smithay to 65aa86fa
- Add scratchpad ById actions
- Rebase local-tweaks, pr4392, scratchpad, session-management, wp-protocols, pr4118, vulkan, output-power patches

* Tue Nov 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^14.git.a8562a11-33
- Rebase gestures, vulkan patches for fuzz 0

* Tue Nov 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^14.git.a8562a11-32
- Update to commit a8562a1126922ed4c1c94d34c1dbb26633491d05
- Rebase pr4392 patch

* Sat Oct 31 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^13.git.b22eb842-31
- Add wlr-output-power-management-v1

* Sat Oct 31 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^13.git.b22eb842-30
- Update to commit b22eb842ca9506d4e2ff997b116031cdb3f650f8
- Rebase vulkan patch

* Thu Oct 29 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^12.git.fcbc971c-29
- Add niri msg action --no-animation

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^12.git.fcbc971c-28
- move-column-to-index --id: view follows focused column
- Reset previous-column focus memory on reorder
- Test focus and view preserved

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^12.git.fcbc971c-27
- move-column-to-index --id: reorder a window's column without shifting focus

* Wed Oct 28 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^12.git.fcbc971c-26
- Update to commit fcbc971cf49a987b1e8d5ff1d64da6b1f61a1787

* Tue Oct 27 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^11.git.9d8f4f89-26
- Update to 9d8f4f89
- Rebase scratchpad, wp-protocols, gestures, vulkan patches
- Map content-type VRR onto VrrRule

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^10.git.12de51d6-26
- Scale EDR output by the display gain

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^10.git.12de51d6-25
- Keep P3 primaries in the EDR render target

* Sat Oct 24 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^10.git.12de51d6-24
- HDR on Apple internal panels via FP16 EDR

* Mon Oct 19 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^10.git.12de51d6-23
 - Update to commit 12de51d6a60baad8896366920278a24f17921f52

* Sun Oct 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.45739bc0-23
- Fold local patches
- Drop scratchpad backdrop/modal
- Drop NIRI_CTM_GAMMA knob
- Simplify Vulkan renderer
- Drop alacritty/mako/swayidle Recommends

* Sun Oct 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.45739bc0-22
- Don't warp cursor to output on focus-window

* Sun Oct 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.45739bc0-21
- Add optional native Vulkan renderer (debug renderer "vulkan")

* Sun Oct 18 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.45739bc0-20
- Add xdg-toplevel-icon global

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.45739bc0-19
- Update to 45739bc0
- Update Smithay to 8a270232
- Rebase patches

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-18
- Resend preferred description on output change

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-17
- Fix HDR enable on reload with cursor plane
- Track damage in HDR output pass
- Free HDR metadata blobs

* Sat Oct 10 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-16
- Add opt-in HDR output (PQ/BT.2020)

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-15
- Add wp_color_management_v1
- Tone-map HDR surfaces to SDR
- Add output wide-gamut option (Display P3)

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-14
- Center scratchpads at their configured size

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-13
- Keep restored windows together on unnamed workspaces
- Never restore unnamed-workspace windows onto named ones

* Fri Oct 09 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^9.git.2c82b77a-12
 - Update to commit 2c82b77a7116a1241ea2fd41dd008ff00b609aae

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-12
- Add frame-callback-rate-unfocused option
- Add scratchpad hide-on-workspace-switch

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-11
- Add configurable touchpad gestures (swipe/pinch)
- Add workspace-swipe-forever

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-10
- Visible scratchpad follows workspace switches

* Wed Oct 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-9
- Scale scratchpad size to target monitor
- Add scratchpad width, height, backdrop-dim, backdrop-blur, modal options

* Wed Oct 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-8
- Walk commit timers only after timed commits

* Wed Oct 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-7
- Session restore: saved workspace index over active named workspace

* Wed Oct 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-6
 - Opaque-only overlay planes on apple-drm

* Wed Oct 07 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-5
 - Vendor Smithay at pinned rev
 - Overlay-plane hardware cursor on apple-drm

* Tue Oct 06 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-4
 - Add PR 3956: drm syncobj
 - Add fifo, commit-timing, content-type, alpha-modifier
 - Add PR 4118: xdg-toplevel-tag
 - Add PR 4001: pointer warp

* Mon Oct 05 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-3
 - Add xdg/xx-session-management-v1

* Sat Oct 03 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-2
 - Add scratchpad actions

* Fri Oct 02 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^8.git.ed22699d-1
 - Update to commit ed22699d99462f61ab171472d3ea67e844ea580d
 - Add NIRI_CTM_GAMMA knob
 - Add PR 4485: layer surface cleanup on output removal
 - Add PR 4365: precise solid color rounding
 - Add PR 4295: snap working area to output edges
 - Add PR 4574: ext-image-copy cursor session fix
 - Add PR 4330: refresh windows only after commit
 - Add PR 4392: force-render window rule

* Thu Oct 01 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^7.git.c7616326-1
 - Update to commit c7616326a60d00cafba8c5e0c92bc7a02c8c10f2
 - Drop CTM night light patch (upstreamed)

* Sat Sep 26 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^6.git.1f03391e-2
 - Update to commit 1f03391ea644c2a43597de7f637269e26d1e1b49

* Wed Sep 23 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^5.git.5f4469b6-2
 - Update to commit 5f4469b6a992492cf7221b269e9379f42e737649

* Tue Sep 22 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^4.git.9a35d377-2
 - Update to commit 9a35d3774a7ff1acdce07fde05bdc94dfa5a0258

* Mon Sep 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^3.git.8be4c6df-2
 - Add Argb2101010 output format

* Mon Sep 21 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^3.git.8be4c6df-1
 - Update to commit 8be4c6df68ddef2afd4ccdde7f27dbc782c30603

* Sun Sep 20 2026 Lachlan Marie <lchlnm@pm.me> - 26.04^2.git.7256ccf6-1
 - Update to commit 7256ccf6274a1f953c6987ade34ea1c0e4944c27

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 26.04^1.git.ee8a04bb-1
- Drop display-only scanout patch
- Switch to tag/bumpver versioning

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 0.0.git.2911.ee8a04bb-4
- Allow direct scanout on display-only devices

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 0.0.git.2911.ee8a04bb-3
- Add NIRI_CTM_GAMMA knob

* Fri Sep 18 2026 lm <lchlnm@pm.me> - 0.0.git.2911.ee8a04bb-2
- Add CTM gamma fallback for night light
