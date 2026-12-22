%global debug_package %{nil}
%global _smp_ncpus_max 4
%global rustflags_debuginfo 0
%global rustflags_codegen_units 16

Name:           ms
Version:        0.4.2
Release:        2%{?dist}
Summary:        Mine coding agent sessions into Claude Code skills

License:        MIT
URL:            https://github.com/Dicklesworthstone/meta_skill
Source0:        %{url}/archive/v%{version}/meta_skill-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  openssl-devel
BuildRequires:  git-core

%description
Meta Skill: a CLI to mine CASS coding agent sessions and manage, search and
generate Claude Code skills.

%prep
%autosetup -n meta_skill-%{version}
rm rust-toolchain.toml
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
export CARGO_PROFILE_RPM_LTO=thin
export OPENSSL_NO_VENDOR=1
%cargo_build

%install
install -Dpsm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/%{name}

%changelog
* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.2-2
- Drop anda-srpm-macros build dependency

* Wed Dec 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.2-1
- Update to 0.4.2

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.1-1
- Update to 0.4.1

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.0-1
- Update to 0.4.0

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.3.0-1
- Update to 0.3.0

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.2.3-1
 - Update to 0.2.3

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.2.2-1
- Initial package
