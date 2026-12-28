# SPDX-FileCopyrightText: 2026 Peter Lemenkov <lemenkov@gmail.com>
# SPDX-License-Identifier: MIT

# Upstream (marcoeg/mcp-nvd) is dormant and has never tagged a release, so this
# packages a commit snapshot of its main branch.
%global commit      568a603946715b7b3d520556841d826d2f73a222
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global snapdate    20250324

Name:           mcp-nvd
Version:        0.0.1
Release:        %autorelease -p -s %{snapdate}git%{shortcommit}
Summary:        MCP server for the NVD (National Vulnerability Database) API
License:        MIT
URL:            https://github.com/marcoeg/mcp-nvd
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
# Out-of-tree patches, carried until offered upstream. The first two are the
# streamable-http transport and tool annotations the deployed service relies on
# (only on the lemenkov fork); the third stops server.py raising at import when
# NVD_API_KEY is unset -- it now queries NVD anonymously (lower rate limit),
# which both unblocks the build-time import check and is better behaviour.
Patch0:         0001-Add-streamable-HTTP.patch
Patch1:         0002-Add-annotations.patch
Patch2:         0003-Defer-NVD_API_KEY-check-to-runtime.patch
# systemd unit + example EnvironmentFile (upstream ships only a Dockerfile).
Source1:        mcp-nvd.service
Source2:        mcp-nvd.sysconfig
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(prep): -n %{name}-%{commit}
BuildOption(install): mcp_nvd
# Also make it installable as python3-mcp-nvd
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that exposes the NIST National
Vulnerability Database over read-only tools: fetch a CVE by ID (get_cve) and
keyword-search CVEs (search_cve), with CVSS scores, weaknesses (CWE),
references and affected configurations. It is a thin, read-only client of the
public NVD REST API; an NVD API key is optional but strongly recommended to
avoid the low anonymous rate limit.

%install -a
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/mcp-nvd.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/sysconfig/mcp-nvd

%post
%systemd_post mcp-nvd.service

%preun
%systemd_preun mcp-nvd.service

%postun
%systemd_postun_with_restart mcp-nvd.service

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-nvd
%{_bindir}/mcp-nvd
%{_unitdir}/mcp-nvd.service

%changelog
%autochangelog
