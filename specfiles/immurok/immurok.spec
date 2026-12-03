%global debug_package %{nil}

Name:           immurok
Version:        0.9.4
Release:        3%{?dist}
Summary:        Wireless fingerprint key companion for Linux

License:        Apache-2.0
URL:            https://github.com/immurok/app-linux-rs
Source0:        %{url}/archive/v%{version}/app-linux-rs-%{version}.tar.gz
Patch0:         0001-pam-show-the-touch-prompt-through-the-PAM-conversati.patch
Patch1:         0002-daemon-leave-the-polkit-1-prompt-to-the-polkit-agent.patch

BuildRequires:  anda-srpm-macros
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pam-devel
BuildRequires:  dbus-devel
BuildRequires:  systemd-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  gtk4-devel
BuildRequires:  libadwaita-devel
BuildRequires:  desktop-file-utils

Requires:       bluez
Requires:       polkit
Requires:       pam
Requires:       python3-dbus-fast
Requires:       libnotify
Recommends:     immurok-gui
%{?systemd_requires}

%description
BLE daemon, PAM module, CLI/TUI, session agent and the imk agent command
wrapper for the immurok fingerprint key.

%package gui
Summary:        GTK settings app and auth dialog for immurok
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       python3-gobject
Requires:       gobject-introspection
Requires:       gtk4
Requires:       libadwaita

%description gui
GTK settings app, quick-fill panel and fingerprint auth dialog for immurok.

%prep
%autosetup -p1 -n app-linux-rs-%{version}

%build
%cargo_prep_online
%cargo_build
%make_build -C pam CFLAGS="%{build_cflags} -fPIC %{build_ldflags}"

%install
install -Dm755 target/rpm/immurok-daemon target/rpm/immurok-cli target/rpm/imk \
    target/rpm/immurok-session-agent target/rpm/immurok-gui -t %{buildroot}%{_bindir}
install -Dm755 scripts/immurok-auth-dialog scripts/immurok-pam-helper scripts/ble-notify-helper.py \
    -t %{buildroot}%{_bindir}
install -Dm755 pam/pam_immurok.so -t %{buildroot}%{_libdir}/security
install -Dm644 packaging/immurok-daemon.service -t %{buildroot}%{_unitdir}
install -Dm644 packaging/immurok-session-agent.service -t %{buildroot}%{_userunitdir}
install -Dm644 packaging/sysusers.d/immurok.conf -t %{buildroot}%{_sysusersdir}
install -Dm644 packaging/tmpfiles.d/immurok.conf -t %{buildroot}%{_tmpfilesdir}
install -Dm644 packaging/dbus/immurok.conf -t %{buildroot}%{_datadir}/dbus-1/system.d
install -Dm644 packaging/com.immurok.Settings.service -t %{buildroot}%{_datadir}/dbus-1/services
install -Dm644 packaging/polkit/49-immurok.rules -t %{buildroot}%{_datadir}/polkit-1/rules.d
install -dm755 %{buildroot}%{_datadir}/polkit-1/actions
sed 's|@HELPER_PATH@|%{_bindir}/immurok-pam-helper|' scripts/com.immurok.pam-helper.policy.in \
    > %{buildroot}%{_datadir}/polkit-1/actions/com.immurok.pam-helper.policy
desktop-file-install --dir=%{buildroot}%{_datadir}/applications packaging/com.immurok.Settings.desktop
install -Dm644 packaging/com.immurok.Settings.autostart.desktop \
    %{buildroot}%{_sysconfdir}/xdg/autostart/com.immurok.Settings.desktop
for d in packaging/icons/hicolor/*/apps; do
    install -Dm644 $d/com.immurok.Settings.png -t %{buildroot}%{_datadir}/icons/hicolor/$(basename $(dirname $d))/apps
done
install -dm755 %{buildroot}%{_presetdir} %{buildroot}%{_userpresetdir}
echo 'enable immurok-daemon.service' > %{buildroot}%{_presetdir}/90-immurok.preset
echo 'enable immurok-session-agent.service' > %{buildroot}%{_userpresetdir}/90-immurok.preset

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/com.immurok.Settings.desktop
make -C pam test
%cargo_test -- --workspace --exclude immurok-gui -- --skip pid_1_is_not_mine

%post
%tmpfiles_create %{name}.conf
%systemd_post immurok-daemon.service
%systemd_user_post immurok-session-agent.service

%preun
if [ $1 -eq 0 ]; then
    %{_bindir}/immurok-pam-helper remove sudo polkit-1 gdm-password >/dev/null 2>&1 || :
fi
%systemd_preun immurok-daemon.service
%systemd_user_preun immurok-session-agent.service

%postun
%systemd_postun_with_restart immurok-daemon.service
%systemd_user_postun_with_restart immurok-session-agent.service

%files
%license LICENSE
%doc README.md CHANGELOG.md docs/usage.md docs/troubleshooting.md
%{_bindir}/immurok-daemon
%{_bindir}/immurok-cli
%{_bindir}/imk
%{_bindir}/immurok-session-agent
%{_bindir}/immurok-pam-helper
%{_bindir}/ble-notify-helper.py
%{_libdir}/security/pam_immurok.so
%{_unitdir}/immurok-daemon.service
%{_userunitdir}/immurok-session-agent.service
%{_presetdir}/90-immurok.preset
%{_userpresetdir}/90-immurok.preset
%{_sysusersdir}/immurok.conf
%{_tmpfilesdir}/immurok.conf
%{_datadir}/dbus-1/system.d/immurok.conf
%{_datadir}/polkit-1/rules.d/49-immurok.rules
%{_datadir}/polkit-1/actions/com.immurok.pam-helper.policy

%files gui
%{_bindir}/immurok-gui
%{_bindir}/immurok-auth-dialog
%{_datadir}/applications/com.immurok.Settings.desktop
%{_datadir}/dbus-1/services/com.immurok.Settings.service
%config(noreplace) %{_sysconfdir}/xdg/autostart/com.immurok.Settings.desktop
%{_datadir}/icons/hicolor/*/apps/com.immurok.Settings.png

%changelog
* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-3
- Skip pid 1 test in mock

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-2
- Disable debuginfo

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-1
- Initial package
- Split GTK app into gui subpackage
- Touch prompt through PAM conversation
- No extra dialog for polkit agents
