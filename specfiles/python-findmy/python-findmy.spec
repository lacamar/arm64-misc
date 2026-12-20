%global commit      f2d24c86c3357f93cc19dd605fa9dc34d6d1b1c6
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global tag 0.10.2
%global bumpver 1

Name:           python-findmy
Epoch:          1
Version:        %{tag}^%{bumpver}.git.%{shortcommit}
Release:        3%{?dist}
Summary:        Apple Find My library

License:        MIT
URL:            https://github.com/malmeloo/FindMy.py
Source0:        https://github.com/sacca97/FindMy.py/archive/%{commit}/FindMy.py-%{shortcommit}.tar.gz

BuildArch:      noarch
ExclusiveArch:  aarch64 noarch
BuildRequires:  python3-devel

%global _description %{expand:
Apple Find My library (PR 279, macOS anisette backend).}

%description %_description

%package -n python3-findmy
Summary:        %{summary}

%description -n python3-findmy %_description

%prep
%autosetup -n FindMy.py-%{commit}
sed -i 's/^requires-python = .*/requires-python = ">=3.10"/' pyproject.toml
sed -i 's/"bleak>=3.0.2,<3.1.0"/"bleak>=3.0.2"/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l findmy

%check
%pyproject_check_import

%files -n python3-findmy -f %{pyproject_files}

%changelog
* Sat Dec 19 2026 Lachlan Marie <lchlnm@pm.me> - 1:0.10.2^1.git.f2d24c8-3
- Exclude x86_64 COPR chroots (no bleak, anisette, srp)

* Fri Dec 18 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^1.git.f2d24c8-3
- Limit python-findmy to aarch64 with ExclusiveArch. The interrupted build 11505760 later succeeded on
- the fedora-45-x86_64 log shows bleak, anisette and srp missing. factory rpm excludes chroots outside
- release -3 is not yet built on COPR

* Tue Nov 17 2026 Lachlan Marie <lchlnm@pm.me> - 1:0.10.2^1.git.f2d24c8-2
- Drop bleak upper bound
- Add Epoch to supersede date snapshots

* Sun Nov 15 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^1.git.f2d24c8-1
- Replace date snapshot with bumpver

* Fri Nov 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-7
- Drop Python upper bound

* Fri Nov 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-6
- Rebuild against bleak 3.0.2-5

* Fri Nov 06 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-5
- Rebuild for F45

* Sun Oct 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-4
- Rebuild against new anisette

* Sun Oct 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-3
- Rebuild against new anisette

* Sun Oct 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-2
- Rebuild against new anisette

* Sun Oct 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2^20261021gitf2d24c8-1
- Update to PR 279 head (macOS anisette)

* Sun Oct 25 2026 Lachlan Marie <lchlnm@pm.me> - 0.10.2-3
- Fix subpackage name
- Lowercase source URL
