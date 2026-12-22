%global debug_package %{nil}
%global _smp_ncpus_max 4
%global rustflags_debuginfo 0
%global rustflags_codegen_units 16

Name:           dcg
Version:        0.18.1
Release:        2%{?dist}
Summary:        Block destructive commands run by AI coding agents

License:        MIT
URL:            https://github.com/Dicklesworthstone/destructive_command_guard
Source0:        %{url}/archive/v%{version}/destructive_command_guard-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  gcc-c++

%description
Destructive Command Guard: a pre-execution hook for Claude Code, Codex and
other coding agents that blocks destructive shell, git and database commands.

%prep
%autosetup -n destructive_command_guard-%{version}
rm rust-toolchain.toml
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
export CARGO_PROFILE_RPM_LTO=thin
export CFLAGS="${CFLAGS//-O2/}"
%cargo_build

%install
install -Dpsm0755 target/rpm/%{name} %{buildroot}%{_bindir}/%{name}
target/rpm/%{name} completions bash | install -Dm0644 /dev/stdin %{buildroot}%{bash_completions_dir}/%{name}
target/rpm/%{name} completions zsh | install -Dm0644 /dev/stdin %{buildroot}%{zsh_completions_dir}/_%{name}
target/rpm/%{name} completions fish | install -Dm0644 /dev/stdin %{buildroot}%{fish_completions_dir}/%{name}.fish

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/%{name}
%{bash_completions_dir}/%{name}
%{zsh_completions_dir}/_%{name}
%{fish_completions_dir}/%{name}.fish

%changelog
* Tue Dec 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.1-2
- Drop anda-srpm-macros build dependency

* Sun Dec 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.18.1-1
- Update to 0.18.1

* Fri Nov 27 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.2-1
- Update to 0.17.2

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.1-1
- Update to 0.17.1

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.17.0-1
- Update to 0.17.0

* Thu Nov 05 2026 Lachlan Marie <lchlnm@pm.me> - 0.16.0-1
- Update to 0.16.0

* Sat Oct 17 2026 Lachlan Marie <lchlnm@pm.me> - 0.15.3-1
- Update to 0.15.3
- Fix aws-lc-sys jitterentropy build

* Tue Sep 29 2026 Lachlan Marie <lchlnm@pm.me> - 0.15.1-1
 - Update to 0.15.1

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.14.4-1
- Initial package
