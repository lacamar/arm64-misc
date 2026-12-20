%global debug_package %{nil}
%global _smp_ncpus_max 4
%global rustflags_debuginfo 0
%global rustflags_codegen_units 16

Name:           cass
Version:        0.12.0
Release:        2%{?dist}
Summary:        Unified TUI search over local coding agent histories

License:        MIT
URL:            https://github.com/Dicklesworthstone/coding_agent_session_search
Source0:        %{url}/archive/v%{version}/coding_agent_session_search-%{version}.tar.gz

ExclusiveArch:  aarch64
BuildRequires:  cargo
BuildRequires:  anda-srpm-macros
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  openssl-devel

%description
Coding Agent Session Search: index and search conversation histories of
Claude Code, Codex, Cursor, Gemini and other coding agents from one TUI/CLI.

%prep
%autosetup -n coding_agent_session_search-%{version}
rm rust-toolchain.toml

%build
%cargo_prep_online
export OPENSSL_NO_VENDOR=1
export CARGO_PROFILE_RPM_LTO=thin
%cargo_build -- --bin %{name}

%install
install -Dpsm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}
target/rpm/%{name} completions bash | install -Dm0644 /dev/stdin %{buildroot}%{bash_completions_dir}/%{name}
target/rpm/%{name} completions zsh | install -Dm0644 /dev/stdin %{buildroot}%{zsh_completions_dir}/_%{name}
target/rpm/%{name} completions fish | install -Dm0644 /dev/stdin %{buildroot}%{fish_completions_dir}/%{name}.fish
target/rpm/%{name} man | install -Dm0644 /dev/stdin %{buildroot}%{_mandir}/man1/%{name}.1

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{bash_completions_dir}/%{name}
%{zsh_completions_dir}/_%{name}
%{fish_completions_dir}/%{name}.fish
%{_mandir}/man1/%{name}.1*

%changelog
* Sun Dec 20 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-2
- Exclude x86_64 COPR chroots (no anda-srpm-macros)

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-1
- Update to 0.12.0

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.11.0-1
- Update to 0.11.0

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.0-1
 - Update to 0.10.0

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.0-1
- Initial package
