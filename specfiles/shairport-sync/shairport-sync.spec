Name:           shairport-sync
Version:        5.8.2
Release:        1%{?dist}
Summary:        AirTunes emulator. Multi-Room with Audio Synchronisation
# MIT licensed except for tinysvcmdns under BSD,
# FFTConvolver/ under GPLv3+ and audio_sndio.c
# under ISC
# Automatically converted from old format: MIT and BSD and GPLv3+ and ISC - review is highly recommended.
License:        LicenseRef-Callaway-MIT AND LicenseRef-Callaway-BSD AND GPL-3.0-or-later AND ISC
URL:            https://github.com/mikebrady/shairport-sync
Source0:        https://github.com/mikebrady/%{name}/archive/%{version}/%{name}-%{version}.tar.gz
Source1:        shairport-sync-user.service

Requires: avahi
BuildRequires: make
BuildRequires:  systemd
BuildRequires:  pkgconfig(libconfig)
BuildRequires:  pkgconfig(popt)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(libdaemon)
BuildRequires:  pkgconfig(avahi-core)
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(soxr)
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:	gcc
BuildRequires:	gcc-c++
BuildRequires:	ffmpeg-free
BuildRequires:	pkgconfig(libpulse)
BuildRequires:	pkgconfig(libpipewire-0.3)
BuildRequires:  libsndfile-devel
# airplay2 support
Requires:       libavcodec-freeworld
Requires:       nqptp
BuildRequires:  pkgconfig(uuid)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libgcrypt)
BuildRequires:  pkgconfig(libsodium)
BuildRequires:  pkgconfig(libplist-2.0)
BuildRequires:  xxd

%description
Shairport Sync emulates an AirPort Express for the purpose of streaming audio
 from iTunes, iPods, iPhones, iPads and AppleTVs. Audio played by a Shairport
 Sync-powered device stays synchronised with the source and hence with similar
 devices playing the same source. Thus, for example, synchronised multi-room
 audio is possible without difficulty. (Hence the name Shairport Sync, BTW.)

Shairport Sync does not support AirPlay video or photo streaming.

%prep
%setup -q

# Create a sysusers.d config file
cat >shairport-sync.sysusers.conf <<EOF
u shairport-sync - '%{name} User' %{_sharedstatedir}/%{name} -
m shairport-sync audio
EOF

%build
autoreconf -i -f
%configure \
--with-systemd-startup \
--without-create-user-group \
--with-os=linux \
--with-dummy \
--with-stdout \
--with-pipe \
--with-configfiles \
--with-ssl=openssl \
--with-soxr \
--with-metadata \
--with-avahi \
--with-alsa \
--with-pulseaudio \
--with-pipewire \
--with-convolution \
--with-ffmpeg \
--with-mpris-interface \
--with-dbus-interface \
--with-airplay-2

sed -i '/getent group shairport-sync/ d' Makefile
sed -i '/getent passwd shairport-sync/ d' Makefile
sed -i 's|ExecStart=@prefix@/bin/shairport-sync --log-to-syslog|ExecStart=@prefix@/bin/shairport-sync -vv -o pipewire --log-to-syslog|' scripts/shairport-sync.service.in

%make_build

%install
%make_install
rm %{buildroot}/etc/shairport-sync.conf.sample
mkdir -p %{buildroot}/%{_sharedstatedir}/%{name}

install -m0644 -D shairport-sync.sysusers.conf %{buildroot}%{_sysusersdir}/shairport-sync.conf
install -m0644 -D %{SOURCE1} %{buildroot}%{_userunitdir}/%{name}.service


%post
%systemd_post %{name}.service
%systemd_user_post %{name}.service

%preun
%systemd_preun %{name}.service
%systemd_user_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%config(noreplace) /etc/shairport-sync.conf
%config(noreplace) /etc/dbus-1/system.d/shairport-sync-mpris.conf
%config(noreplace) /etc/dbus-1/system.d/shairport-sync-dbus.conf
/usr/bin/shairport-sync
/usr/share/man/man1/shairport-sync.1.gz
%{_unitdir}/%{name}.service
%{_userunitdir}/%{name}.service
%doc README.md RELEASENOTES.md TROUBLESHOOTING.md
%license LICENSES
%attr(-, %{name}, %{name}) %{_sharedstatedir}/%{name}
%{_sysusersdir}/shairport-sync.conf

%changelog
* Fri Dec 11 2026 Lachlan Marie <lchlnm@pm.me> - 5.8.2-1
- Update to 5.8.2

* Thu Dec 10 2026 Lachlan Marie <lchlnm@pm.me> - 5.8.1-1
- Update to 5.8.1

* Sat Dec 05 2026 Lachlan Marie <lchlnm@pm.me> - 5.6.3-2
- Add user unit

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 5.6.3-1
- Normalize spec for mx-rpm -U

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 5.6.3-1
- Update to 5.6.3

* Mon Oct 26 2026 Lachlan Marie <lchlnm@pm.me> - 5.6.2-1
- Update to 5.6.2

* Thu Oct 22 2026 Lachlan Marie <lchlnm@pm.me> - 5.6.1-1
- Update to 5.6.1

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 5.6-1
- Update to 5.6

* Sat Oct 03 2026 Lachlan Marie <lchlnm@pm.me> - 5.5.2-7
- Enable AirPlay 2

* Tue Sep 15 2026 Lachlan Marie <lchlnm@pm.me> - 5.5.2-6
- Update to 5.5.2

* Wed Sep 09 2026 Lachlan Marie <lchlnm@pm.me> - 5.5.1-6
- Update to 5.5.1

* Fri Sep 04 2026 Lachlan Marie <lchlnm@pm.me> - 5.5-6
- Update to 5.5

* Tue Aug 25 2026 Lachlan Marie <lchlnm@pm.me> - 5.2.3-6
- Update to 5.2.3

* Tue Aug 25 2026 Lachlan Marie <lchlnm@pm.me> - 5.2.2.2-6
- Update to 5.2.2.2

* Thu Jul 30 2026 Lachlan Marie <lchlnm@pm.me> - 5.2.1-6
- Update to 5.2.1

* Thu Jul 09 2026 Lachlan Marie <lchlnm@pm.me> - 5.2-6
- Update to 5.2

* Tue Jun 09 2026 Lachlan Marie <lchlnm@pm.me> - 5.1-6
- Update to 5.1

* Sun Apr 12 2026 Lachlan Marie <lchlnm@pm.me> - 5.0.3-6
- Update to 5.0.3

* Tue Apr 07 2026 Lachlan Marie <lchlnm@pm.me> - 5.0.2-5
- Update to 5.0.2
- Fixed erroneous group creation in build
- Set default backend to pipewire

* Mon Apr 06 2026 Lachlan Marie <lchlnm@pm.me> - 4.3.7-4
- Modified build flags

* Sat Jan 17 2026 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.7-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_44_Mass_Rebuild

* Wed Dec 17 2025 Tom Callaway <spot@fedoraproject.org> - 4.3.7-2
- rebuild for new libconfig

* Fri Jul 25 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.7-1
- Rebuilt for https://fedoraproject.org/wiki/Fedora_43_Mass_Rebuild

* Tue Mar 04 2025 Bill Peck <bpeck@redhat.com> - 4.3.7-0
- Disable airplay2, Unfortantely airplay2 support requires libavcodec-freeworld

* Mon Mar 03 2025 Bill Peck <bpeck@redhat.com> - 4.3.5-3
- Enable airplay2 support

* Tue Feb 11 2025 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 4.3.5-2
- Add sysusers.d config file to allow rpm to create users/groups automatically

* Sun Jan 19 2025 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.5-1
- Rebuilt for https://fedoraproject.org/wiki/Fedora_42_Mass_Rebuild

* Thu Dec 19 2024 Bill Peck <bpeck@redhat.com> - 4.3.5-0
- New Upstream release

* Wed Sep 04 2024 Miroslav Suchý <msuchy@redhat.com> - 4.3.3-2
- convert license to SPDX

* Sat Jul 20 2024 Fedora Release Engineering <releng@fedoraproject.org> - 4.3.3-1
- Rebuilt for https://fedoraproject.org/wiki/Fedora_41_Mass_Rebuild

* Sun Jun 09 2024 Bill Peck <bpeck@redhat.com> - 4.3.3-0
- New upstream release

* Fri Feb 23 2024 Bill Peck <bpeck@redht.com> - 4.3.2-0
- New upstream release

* Sat Jan 27 2024 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.9-6
- Rebuilt for https://fedoraproject.org/wiki/Fedora_40_Mass_Rebuild

* Sat Jul 22 2023 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.9-5
- Rebuilt for https://fedoraproject.org/wiki/Fedora_39_Mass_Rebuild

* Sat Jan 21 2023 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.9-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_38_Mass_Rebuild

* Sat Jul 23 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.9-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_37_Mass_Rebuild

* Sat Jan 22 2022 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.9-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_36_Mass_Rebuild

* Wed Dec 08 2021 Bill Peck <bpeck@redhat.com> - 3.3.9-1
- New upstream release
- Fixes automake bug

* Tue Nov 30 2021 Bill Peck <bpeck@redhat.com> - 3.3.8-1
- New upstream release

* Tue Sep 14 2021 Sahana Prasad <sahana@redhat.com> - 3.3.7-5
- Rebuilt with OpenSSL 3.0.0

* Fri Jul 23 2021 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.7-4
- Rebuilt for https://fedoraproject.org/wiki/Fedora_35_Mass_Rebuild

* Tue Mar 02 2021 Zbigniew Jędrzejewski-Szmek <zbyszek@in.waw.pl> - 3.3.7-3
- Rebuilt for updated systemd-rpm-macros
  See https://pagure.io/fesco/issue/2583.

* Wed Jan 27 2021 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.7-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_34_Mass_Rebuild

* Sat Jan 16 2021 Bill Peck <bpeck@redhat.com> - 3.3.7-1
- Add avahi requires

* Thu Jan 14 2021 Bill Peck <bpeck@redhat.com> - 3.3.7-0
- New upstream release

* Wed Jul 29 2020 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.6-1
- Rebuilt for https://fedoraproject.org/wiki/Fedora_33_Mass_Rebuild

* Fri Feb 21 2020 Bill Peck <bpeck@redhat.com> - 3.3.6-0
- New upstream release
- gcc10 fixes

* Tue Feb 11 2020 Bill Peck <bpeck@redhat.com> - 3.3.5-0
- New upstream release

* Thu Jan 30 2020 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.1-3
- Rebuilt for https://fedoraproject.org/wiki/Fedora_32_Mass_Rebuild

* Fri Jul 26 2019 Fedora Release Engineering <releng@fedoraproject.org> - 3.3.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_31_Mass_Rebuild

* Thu Jun 20 2019 Bill Peck <bpeck@redhat.com> - 3.3.1-1
- New upstream release

* Sat Feb 02 2019 Fedora Release Engineering <releng@fedoraproject.org> - 3.2.1-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_30_Mass_Rebuild

* Thu Aug 09 2018 Bill Peck <bpeck@redhat.com> - 3.2.1-1
- New upstream release

* Tue Jul 24 2018 Adam Williamson <awilliam@redhat.com> - 3.1.7-8
- Rebuild for new libconfig

* Sat Jul 14 2018 Fedora Release Engineering <releng@fedoraproject.org> - 3.1.7-7
- Rebuilt for https://fedoraproject.org/wiki/Fedora_29_Mass_Rebuild

* Fri Jun 15 2018 Bill Peck <bpeck@redhat.com> 3.1.7-6
- Include pulseaudio support

* Mon Feb 19 2018 Bill Peck <bpeck@redhat.com> 3.1.7-5
- Include gcc and gcc-c++ as BuildRequires now

* Mon Feb 12 2018 Bill Peck <bpeck@redhat.com> 3.1.7-4
- Added additional backends, stdout, pipe and dummy

* Fri Feb 09 2018 Fedora Release Engineering <releng@fedoraproject.org> - 3.1.7-2
- Rebuilt for https://fedoraproject.org/wiki/Fedora_28_Mass_Rebuild

* Thu Dec 21 2017 Bill Peck <bpeck@redhat.com> 3.1.7-1
- New upstream release
- In recent versions of iOS (11.2) and mac OS (10.13.2), when play
  is resumed after a pause, the volume level is not always restored,
  and, if software volume control is being used, Shairport Sync plays
  at full volume. This issue has been addressed by storing the last
  airplay volume setting when a play session ends and using it as a
  default when a new play session begins.
- Better AirPlay synchronisation. Older versions of Shairport Sync
  added an 11,025 frame (0.25 seconds) offset to all the latencies
  negotiated with the sender. This seems now only to be correct for
  iTunes and ForkedDaapd sources, but incorrect for AirPlay sources.
  Accordingly, the offset is only added for iTunes and ForkedDaapd.
  The result is better sync with videos, e.g, YouTube, while iTunes
  and ForkedDaapd synchronisation is unaffected.
- A bug in the hardware volume control affected output devices that
  have hardware mixers but that do not allow the volume to be set in dB.
  One example is the Softvol plugin in ALSA. Shairport Sync failed
  silently when presented with such a device when hardware volume
  control is enabled: the volume events have no effect. The bug has been
  fixed by adding two missing lines of code to the init() function in
  audio_alsa.c. Thanks to Jakub Nabaglo for finding and fixing the bug.
- A number of bug fixes due to belboj. Many thanks for these!
- Enhancements to the handling of quit requests by threads, thanks(again) to belboj!
* Wed Sep 13 2017 Bill Peck <bpeck@redhat.com> 3.1.2-1
- New upstream release
- The default value for the alsa setting mute_using_playback_switch has
  been changed to "no" for compatability with other audio players on the
  same machine. Because of this you may need to unmute your audio device
  if you are upgrading from an older release.
- Fixed bugs that made Shairport Sync drop out or become unavailable when
  playing YouTube videos, SoundCloud streams etc. from the Mac.
* Sun Aug 20 2017 Bill Peck <bpeck@redhat.com> 3.1.1-1
- A bug in the sndio backend has been fixed that caused problems on some
  versions of Linux.
- A change has been made to how Shairport Sync responds to a TEARDOWN request,
  which should make it respond better to sequences of rapid termination and
  restarting of play sessions. This can happen, for example, playing YouTube
  videos in Safari or Chrome on a Mac.
- Choosing soxr interpolation in the configuration file will now cause
  Shairport Sync to terminate with a message if Shairport Sync has not been
  compiled with SoX support.
- Other small changes.
* Thu Aug 17 2017 Bill Peck <bpeck@redhat.com> 3.1-1
- new backend offering synchronised PulseAudio support.
- new optional loudness and convolution filters
- improvements in non-synchronised backends
- enhancements, stability improvements and bug fixes
* Fri Feb 24 2017 Mike Brady <mikebrady@eircom.net> 2.8.6
- Many changes including 8- 16- 24- and 32-bit output
* Fri Oct 21 2016 Mike Brady <mikebrady@eircom.net> 2.8.6
- Advertise self as ShairportSync rather than AirPort device 2.8.6
* Sun Sep 25 2016 Mike Brady <mikebrady@eircom.net> 2.8.5
- Bug fixes and small enhancements 2.8.5
* Sat May 28 2016 Mike Brady <mikebrady@eircom.net> 2.8.4
- Bug fixes and a few small enhancements 2.8.4
* Fri Apr 15 2016 Mike Brady <mikebrady@eircom.net> 2.8.2
- Stability improvements, bug fixes and a few special-purpose settings 2.8.2
* Wed Mar 02 2016 Mike Brady <mikebrady@eircom.net> 2.8.1
- Stability improvements and important bug fixes 2.8.1
* Sat Jan 30 2016 Mike Brady <mikebrady@eircom.net> 2.8.0
- Enhancements and bug fixes 2.8.0
* Sun Oct 18 2015 Mike Brady <mikebrady@eircom.net> 2.6
- Important enhancements and bug fixes 2.6
* Thu Aug 27 2015 Mike Brady <mikebrady@eircom.net> 2.4.1
- Minor bug fixes 2.4.1
* Thu Aug 27 2015 Mike Brady <mikebrady@eircom.net> 2.4
- Prepare for stable release 2.4
* Wed Aug 26 2015 Mike Brady <mikebrady@eircom.net> 2.3.13.1-1
- Harmonise release numbers
* Fri Jul 24 2015 Bill Peck <bill@pecknet.com> 2.3.7-1
- Initial spec file
