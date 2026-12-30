# SPDX-FileCopyrightText: 2026 Peter Lemenkov <lemenkov@gmail.com>
# SPDX-License-Identifier: MIT

Name:           mcp-bugzilla
Version:        0.23.0
Release:        %autorelease
Summary:        MCP server for Bugzilla
# Upstream code is Apache-2.0; the packaging glue carried here (systemd unit and
# the per-instance sysconfig files) is MIT, and is installed into the binary.
License:        Apache-2.0 AND MIT
URL:            https://github.com/openSUSE/mcp-bugzilla
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Relax the upstream version pins for distribution packaging: lower the fastmcp
# floor to the 3.x that Fedora ships, and lift the uv_build build-backend ceiling
# to admit rawhide's 0.14.x. Merged upstream but not yet in a release; drop once
# a release past v0.23.0 carries it.
Patch0:         %{name}-relax-pins.patch
# systemd template unit + example per-instance EnvironmentFiles. The third-party
# upstream ships none, so they are carried here in the (MIT) packaging repo.
Source1:        mcp-bugzilla@.service
Source2:        mcp-bugzilla-redhat
Source3:        mcp-bugzilla-suse
Source4:        mcp-bugzilla-mozilla
# NOTE: upstream (openSUSE) ships no license text, so rpm --licensefiles is
# empty. Fedora forbids the packager from adding a substitute license file, so
# there is deliberately no %%license here; the fix was requested upstream
# (openSUSE/mcp-bugzilla#194). Add "%%license LICENSE" once a release ships it.
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): mcp_bugzilla
# Also make it installable as python3-mcp-bugzilla
%py_provides    python3-%{name}

%description
An MCP (Model Context Protocol) server that bridges AI clients with Bugzilla
instances over the Bugzilla REST API: search bugs, read bug details, comments,
history, attachments and flags, and -- when explicitly enabled -- modify bugs.
It supports a read-only mode and server-side exclusion rules that hide sensitive
bugs from every tool.

The target Bugzilla is configurable, so the same server works with Red Hat
Bugzilla, SUSE's Bugzilla, Mozilla or any other instance. It is packaged as a
systemd template, one instance per Bugzilla: enable mcp-bugzilla@redhat,
mcp-bugzilla@suse or mcp-bugzilla@mozilla, each configured from
/etc/sysconfig/mcp-bugzilla-*.

%prep -a
# Clear the spurious executable bit upstream sets on README.md.
chmod 0644 README.md

%install -a
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/mcp-bugzilla@.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/sysconfig/mcp-bugzilla-redhat
install -Dpm0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/sysconfig/mcp-bugzilla-suse
install -Dpm0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/sysconfig/mcp-bugzilla-mozilla

# No %%check stanza: upstream's test suite targets the fastmcp 2.x API, whereas
# this package relaxes the floor to Fedora's fastmcp 3.x (see the relax-pins
# patch), so the suite is not yet validated against 3.x. Revisit once it is.

%post
%systemd_post mcp-bugzilla@.service

%preun
%systemd_preun mcp-bugzilla@\*.service

%postun
%systemd_postun_with_restart mcp-bugzilla@\*.service

%files -f %{pyproject_files}
%doc README.md
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-bugzilla-redhat
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-bugzilla-suse
%config(noreplace) %{_sysconfdir}/sysconfig/mcp-bugzilla-mozilla
%{_bindir}/mcp-bugzilla
%{_unitdir}/mcp-bugzilla@.service

%changelog
%autochangelog
