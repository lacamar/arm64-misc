%global debug_package %{nil}

Name:           immurok
Version:        0.9.6
Release:        1%{?dist}
Summary:        Wireless fingerprint key companion for Linux

License:        Apache-2.0
URL:            https://github.com/immurok/app-linux-rs
Source0:        %{url}/archive/v%{version}/app-linux-rs-%{version}.tar.gz
Patch0:         0001-pam-show-the-touch-prompt-through-the-PAM-conversati.patch
Patch1:         0002-daemon-leave-the-polkit-1-prompt-to-the-polkit-agent.patch
Patch2:         0003-pam-skip-the-fingerprint-once-a-password-was-typed.patch
Patch3:         0004-daemon-hold-AUTH-while-the-key-reconnects.patch
Patch4:         0005-daemon-report-a-key-with-no-enrolled-fingerprint-sto.patch

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pam-devel
BuildRequires:  dbus-devel
BuildRequires:  systemd-devel
BuildRequires:  systemd-rpm-macros

Requires:       bluez
Requires:       polkit
Requires:       pam
Requires:       python3-dbus-fast
Requires:       libnotify
Recommends:     immurok-qt
%{?systemd_requires}

%description
BLE daemon, PAM module, CLI/TUI, session agent and the imk agent command
wrapper for the immurok fingerprint key.

%prep
%autosetup -p1 -n app-linux-rs-%{version}
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
%cargo_build -- --workspace --exclude immurok-gui
%make_build -C pam CFLAGS="%{build_cflags} -fPIC %{build_ldflags}"

%install
install -Dm755 target/rpm/immurok-daemon target/rpm/immurok-cli target/rpm/imk \
    target/rpm/immurok-session-agent -t %{buildroot}%{_bindir}
install -Dm755 scripts/immurok-pam-helper scripts/ble-notify-helper.py \
    -t %{buildroot}%{_bindir}
install -Dm755 pam/pam_immurok.so -t %{buildroot}%{_libdir}/security
install -Dm644 packaging/immurok-daemon.service -t %{buildroot}%{_unitdir}
install -Dm644 packaging/immurok-session-agent.service -t %{buildroot}%{_userunitdir}
install -Dm644 packaging/sysusers.d/immurok.conf -t %{buildroot}%{_sysusersdir}
install -Dm644 packaging/tmpfiles.d/immurok.conf -t %{buildroot}%{_tmpfilesdir}
install -Dm644 packaging/dbus/immurok.conf -t %{buildroot}%{_datadir}/dbus-1/system.d
install -Dm644 packaging/polkit/49-immurok.rules -t %{buildroot}%{_datadir}/polkit-1/rules.d
install -dm755 %{buildroot}%{_datadir}/polkit-1/actions
sed 's|@HELPER_PATH@|%{_bindir}/immurok-pam-helper|' scripts/com.immurok.pam-helper.policy.in \
    > %{buildroot}%{_datadir}/polkit-1/actions/com.immurok.pam-helper.policy
install -dm755 %{buildroot}%{_presetdir} %{buildroot}%{_userpresetdir}
echo 'enable immurok-daemon.service' > %{buildroot}%{_presetdir}/90-immurok.preset
echo 'enable immurok-session-agent.service' > %{buildroot}%{_userpresetdir}/90-immurok.preset

%check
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
%systemd_postun immurok-daemon.service
%systemd_user_postun immurok-session-agent.service

%posttrans
if [ -d /run/systemd/system ]; then
    systemctl try-restart immurok-daemon.service || :
    for u in $(loginctl list-users --no-legend 2>/dev/null | awk '$1 >= 1000 { print $1 }'); do
        systemctl --user -M "$u@" daemon-reload || :
        systemctl --user -M "$u@" try-restart immurok-session-agent.service || :
    done
fi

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

%changelog
* Fri Dec 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.6-1
- Update to 0.9.6
- Rebase reconnect AUTH patch

* Wed Dec 23 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-10
- Drop anda-srpm-macros build dependency

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-9
- Report a key with no enrolled fingerprint
- Stop leaking BLE helper processes

* Mon Dec 07 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-8
- Hold AUTH while the key reconnects
- Accept the wake touch held by the key

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-7
- Skip fingerprint after a typed password
- Reload user units before restart

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-6
- Restart daemon and session agents after upgrade

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-5
- Touch prompt only while waiting
- Timeout hint before password

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-4
- Drop GTK gui subpackage
- Recommend immurok-qt

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-3
- Skip pid 1 test in mock

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-2
- Disable debuginfo

* Wed Dec 02 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.4-1
- Initial package
- Split GTK app into gui subpackage
- Touch prompt through PAM conversation
- No extra dialog for polkit agents
