# SPDX-FileCopyrightText: 2026 Peter Lemenkov <lemenkov@gmail.com>
# SPDX-License-Identifier: MIT

Name:           mcp-koji
Version:        1.0.0
Release:        %autorelease
Summary:        MCP server for the Koji build system
License:        Apache-2.0
URL:            https://github.com/lemenkov/mcp-koji
Source:         %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): -l mcp_koji
# Also make it installable as python3-mcp-koji
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that exposes a Koji build system as
read-only MCP tools (query builds, tasks, tags, task logs and user info). The
target hub is configurable, so the same server works with Fedora Koji, CentOS
CBS, RPM Fusion or any other Koji instance. It is a read-only client of the
Koji XML-RPC API.

%install -a
install -Dpm0644 mcp-koji.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 mcp-koji.sysconfig %{buildroot}%{_sysconfdir}/sysconfig/%{name}

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files -f %{pyproject_files}
%doc README.md
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
%{_bindir}/mcp-koji
%{_unitdir}/%{name}.service

%changelog
%autochangelog
