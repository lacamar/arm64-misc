%global debug_package %{nil}
%global _smp_ncpus_max 4
%global rustflags_debuginfo 0
%global rustflags_codegen_units 16

Name:           cass
Version:        0.12.0
Release:        4%{?dist}
Summary:        Unified TUI search over local coding agent histories

License:        MIT
URL:            https://github.com/Dicklesworthstone/coding_agent_session_search
Source0:        %{url}/archive/v%{version}/coding_agent_session_search-%{version}.tar.gz

%if 0%{?fedora} == 43
ExcludeArch:    %{x86_64}
%endif

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  openssl-devel

%description
Coding Agent Session Search: index and search conversation histories of
Claude Code, Codex, Cursor, Gemini and other coding agents from one TUI/CLI.

%prep
%autosetup -n coding_agent_session_search-%{version}
rm rust-toolchain.toml
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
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
* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-4
- Skip fedora-43 on x86_64 (rust/LLVM 21 AVX512-VNNI mismatch)

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-3
- Restored the rpcs3-git x86_64 link fix (7172747-2) that an automatic smoke check reverted
- the curl error was transient and COPR build 11574527 of the same spec passes on all 8 chroots. Risk:
- cass: drop the anda-srpm-macros build dependency, which x86_64 COPR chroots cannot resolve, and use 
- release 0.12.0-2. x86_64 compile not yet verified
- credentialsd 0.4.0-12: restore the Fedora 43 x86_64 ExcludeArch lost in revert ef85813, because f43 

* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-2
- Drop anda-srpm-macros build dependency

* Tue Dec 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.12.0-1
- Update to 0.12.0

* Sat Nov 14 2026 Lachlan Marie <lchlnm@pm.me> - 0.11.0-1
- Update to 0.11.0

* Thu Oct 08 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.0-1
 - Update to 0.10.0

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.9.0-1
- Initial package
