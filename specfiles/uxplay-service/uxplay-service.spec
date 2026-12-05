Name:           uxplay-service
Version:        1.0.0
Release:        1%{?dist}
Summary:        Systemd user unit for the UxPlay AirPlay mirroring receiver
License:        MIT
URL:            https://github.com/lacamar/arm64-misc
Source0:        uxplay.service
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
Requires:       uxplay
Requires:       gstreamer1-plugins-bad-free

%description
Runs UxPlay as a systemd user service in the graphical session, with
video shown through the GStreamer waylandsink.

%prep

%build

%install
install -Dm644 %{SOURCE0} %{buildroot}%{_userunitdir}/uxplay.service

%post
%systemd_user_post uxplay.service

%preun
%systemd_user_preun uxplay.service

%files
%{_userunitdir}/uxplay.service

%changelog
* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 1.0.0-1
- Initial package
