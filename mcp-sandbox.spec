# SPDX-FileCopyrightText: 2026 Peter Lemenkov <lemenkov@gmail.com>
# SPDX-License-Identifier: MIT

Name:           mcp-sandbox
Version:        1.0.0
Release:        %autorelease
Summary:        MCP server for isolated scientific script execution
License:        Apache-2.0
URL:            https://github.com/lemenkov/mcp-sandbox
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
# Packaging glue not carried in the upstream tree: the system user that runs
# the rootless containers, and the staging directory for capability outputs.
Source1:        %{name}.sysusers
Source2:        %{name}.tmpfiles
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
BuildSystem:    pyproject
BuildOption(install): mcp_sandbox
# Also make it installable as python3-mcp-sandbox
%py_provides    python3-%{name}

# The server shells out to `podman run` for every execution.
Requires:       podman
# Structured journald logging; the server falls back to stderr without it.
Recommends:     python3-systemd
# Default HTTP server for the by-reference capability outputs (pluggable).
Recommends:     nginx
# Label the capability-output dir so the HTTP server may read it (semanage,
# restorecon). restorecon comes via policycoreutils (a dependency of -utils).
Requires(post):   policycoreutils-python-utils
Requires(postun): policycoreutils-python-utils

%description
An MCP (Model Context Protocol) server that runs scientific scripts -- R,
Python, GMT, GRASS GIS, LaTeX, Octave, Julia, gnuplot and shell -- inside
disposable, rootless podman containers: one fresh container per call, deleted
afterwards (--rm), with no host filesystem access. Output files are returned by
reference as short-lived capability URLs rather than inlined, which bounds the
context cost of large outputs for LLM agents.

The scientific runtimes themselves live in a container image built from the
shipped Containerfile (%{_datadir}/%{name}/Containerfile) -- build it as the
sandbox user after installation. See the README for the full deployment guide:
subuid/subgid and linger for the sandbox user, the output tmpfs mount, the HTTP
server, SELinux labelling and the GC timer.

%install -a
install -Dpm0644 mcp-sandbox.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 deploy/mcp-sandbox-gc.service %{buildroot}%{_unitdir}/%{name}-gc.service
install -Dpm0644 deploy/mcp-sandbox-gc.timer %{buildroot}%{_unitdir}/%{name}-gc.timer
install -Dpm0644 mcp-sandbox.sysconfig %{buildroot}%{_sysconfdir}/sysconfig/%{name}
install -Dpm0644 %{SOURCE1} %{buildroot}%{_sysusersdir}/%{name}.conf
install -Dpm0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/%{name}.conf
# The image recipe and host-side deployment examples.
install -Dpm0644 Containerfile %{buildroot}%{_datadir}/%{name}/Containerfile
install -Dpm0644 deploy/nginx-sandbox-out.conf %{buildroot}%{_datadir}/%{name}/nginx-sandbox-out.conf
install -Dpm0644 deploy/outputs.fstab.example %{buildroot}%{_datadir}/%{name}/outputs.fstab.example

%pre
# Create the sandbox user up front (inline, at %%pre time) so it exists before
# %%post chowns the cache dir via %%tmpfiles_create -- the sysusers file trigger
# alone runs too late for that.
%sysusers_create_package %{name} %{SOURCE1}

%post
%systemd_post %{name}.service %{name}-gc.timer
# SELinux: register the fcontext so the HTTP server can read the staged
# capability outputs, then create and relabel the cache dir. A production
# tmpfs sets the same label via its mount context= option; this additionally
# covers a plain-directory deployment, and is idempotent across upgrades.
if command -v semanage >/dev/null 2>&1; then
    semanage fcontext -a -t httpd_sys_content_t '/var/cache/mcp-sandbox/outputs(/.*)?' 2>/dev/null || :
fi
%tmpfiles_create %{_tmpfilesdir}/%{name}.conf
if command -v restorecon >/dev/null 2>&1; then
    restorecon -RF /var/cache/mcp-sandbox >/dev/null 2>&1 || :
fi

%preun
%systemd_preun %{name}.service %{name}-gc.timer

%postun
%systemd_postun_with_restart %{name}.service
%systemd_postun %{name}-gc.timer
# On final removal, drop the fcontext rule we added.
if [ $1 -eq 0 ] && command -v semanage >/dev/null 2>&1; then
    semanage fcontext -d '/var/cache/mcp-sandbox/outputs(/.*)?' 2>/dev/null || :
fi

%files -f %{pyproject_files}
%license LICENSE
%doc README.md AGENTS.md
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
%{_bindir}/mcp-sandbox
%{_unitdir}/%{name}.service
%{_unitdir}/%{name}-gc.service
%{_unitdir}/%{name}-gc.timer
%{_sysusersdir}/%{name}.conf
%{_tmpfilesdir}/%{name}.conf
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/Containerfile
%{_datadir}/%{name}/nginx-sandbox-out.conf
%{_datadir}/%{name}/outputs.fstab.example

%changelog
%autochangelog
