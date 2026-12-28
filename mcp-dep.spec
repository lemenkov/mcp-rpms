# SPDX-FileCopyrightText: 2026 Peter Lemenkov <lemenkov@gmail.com>
# SPDX-License-Identifier: MIT

Name:           mcp-dep
Version:        1.0.0
Release:        %autorelease
Summary:        MCP server for querying package metadata across language registries
License:        Apache-2.0
URL:            https://github.com/lemenkov/mcp-dep
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): -l mcp_dep
# Also make it installable as python3-mcp-dep
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that exposes package metadata from
several language registries (PyPI, npm, crates.io, Hex.pm, RubyGems) as
read-only MCP tools: for a given package name it returns the latest version,
recent versions, description, license and registry URL. It is a thin, read-only
client of each registry's public HTTP API and needs no credentials.

%install -a
install -Dpm0644 mcp-dep.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 mcp-dep.sysconfig %{buildroot}%{_sysconfdir}/sysconfig/%{name}

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files -f %{pyproject_files}
%doc README.md
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
%{_bindir}/mcp-dep
%{_unitdir}/%{name}.service

%changelog
%autochangelog
