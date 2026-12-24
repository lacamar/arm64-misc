%global debug_package %{nil}
%global _smp_ncpus_max 4
%global rustflags_debuginfo 0
%global rustflags_codegen_units 16

Name:           xf
Version:        0.5.1
Release:        2%{?dist}
Summary:        Search and query X (Twitter) data archives

License:        MIT
URL:            https://github.com/Dicklesworthstone/xf
Source0:        %{url}/archive/v%{version}/xf-%{version}.tar.gz

BuildRequires:  cargo
BuildRequires:  cargo-rpm-macros
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  openssl-devel
BuildRequires:  git-core

%description
xf: fast CLI to index, search and query X (Twitter) data archive exports with
lexical and semantic search.

%prep
%autosetup -n xf-%{version}
rm rust-toolchain.toml
%cargo_prep -N
sed -i 's/^offline = true$/offline = false/' .cargo/config.toml

%build
export CARGO_PROFILE_RPM_LTO=thin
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
* Thu Dec 24 2026 arm64-misc maintainer - 0.5.1-2
- Drop anda-srpm-macros build dependency

* Tue Nov 24 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.1-1
- Update to 0.5.1

* Sun Nov 22 2026 Lachlan Marie <lchlnm@pm.me> - 0.5.0-1
- Update to 0.5.0

* Fri Oct 16 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.3-1
 - Update to 0.4.3

* Mon Sep 28 2026 Lachlan Marie <lchlnm@pm.me> - 0.4.2-1
- Initial package
