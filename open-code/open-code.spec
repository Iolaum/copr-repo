%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_lto %{nil}
%global __brp_strip_comment_note %{nil}

Name: open-code
# renovate: datasource=custom.opencode-desktop depName=opencode-desktop
Version: 2.6.6
Release: 1%{?dist}
Summary: The open source AI coding agent

License: MIT AND CC0-1.0
URL: https://github.com/anomalyco/opencode
Source0: https://opencode.ai/files/bin/%{version}/opencode-desktop-linux-x86_64.rpm

ExclusiveArch: x86_64

BuildRequires: appstream
BuildRequires: cpio
BuildRequires: desktop-file-utils
BuildRequires: rpm-build

# Preserve upstream's desktop runtime dependencies that RPM does not auto-detect.
Requires: alsa-lib%{?_isa}
Requires: at-spi2-atk%{?_isa}
Requires: atk%{?_isa}
Requires: cairo%{?_isa}
Requires: cups-libs%{?_isa}
Requires: dbus-libs%{?_isa}
Requires: fontconfig%{?_isa}
Requires: libdrm%{?_isa}
Requires: libXcomposite%{?_isa}
Requires: libXdamage%{?_isa}
Requires: libXfixes%{?_isa}
Requires: libxkbcommon%{?_isa}
Requires: libXrandr%{?_isa}
Requires: mesa-libgbm%{?_isa}
Requires: nspr%{?_isa}
Requires: nss%{?_isa}
Requires: pango%{?_isa}
# The desktop also loads this library at runtime when using X11.
Requires: libxkbcommon-x11%{?_isa}

%description
OpenCode is an open source AI coding agent desktop application.

This package republishes the upstream x86_64 desktop RPM payload through COPR.

%prep
%setup -q -c -T
rpm2cpio %{SOURCE0} | cpio -idm --quiet

%build

%install
cp -a opt usr %{buildroot}/
rm -rf %{buildroot}%{_prefix}/lib/.build-id

# Keep the software-center listing when the upstream RPM does not ship it.
metainfo=%{buildroot}%{_metainfodir}/ai.opencode.desktop.metainfo.xml
if [ ! -e "$metainfo" ]; then
  install -d "$(dirname "$metainfo")"
  cat > "$metainfo" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>ai.opencode.desktop</id>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>MIT</project_license>
  <name>OpenCode</name>
  <summary>Open source AI coding agent</summary>
  <developer id="ly.anoma">
    <name>Anomaly Innovations Inc.</name>
  </developer>
  <description>
    <p>OpenCode is an open source coding agent with a desktop interface. It helps you write and run code with AI models from multiple providers.</p>
  </description>
  <launchable type="desktop-id">ai.opencode.desktop.desktop</launchable>
  <url type="bugtracker">https://github.com/anomalyco/opencode/issues</url>
  <url type="homepage">https://opencode.ai</url>
  <url type="vcs-browser">https://github.com/anomalyco/opencode</url>
</component>
EOF
fi

%check
appstreamcli validate-tree --no-net %{buildroot}
test -x %{buildroot}%{_bindir}/opencode
test "$(readlink %{buildroot}/opt/OpenCode/ai.opencode)" = "../..%{_bindir}/opencode"
test -x %{buildroot}/opt/OpenCode/ai.opencode
for launcher in ai.opencode.desktop.desktop opencode-desktop.desktop; do
  entry="%{buildroot}%{_datadir}/applications/$launcher"
  desktop-file-validate "$entry"
  grep -Fxq 'Exec=%{_bindir}/opencode %%u' "$entry"
done

# Test the private CLI used by the unmodified desktop.
command=%{buildroot}%{_datadir}/opencode/opencode-cli
test "$(cat "$command.version")" = "%{version}"
test "$("$command" --version)" = "opencode v%{version}"
help=$("$command" --help 2>&1)
case "$help" in \
  *"opencode <subcommand>"*"service"*) ;; \
  *)
    printf '%s\n' "$command no longer exposes the expected OpenCode root help" >&2
    exit 1
    ;;
esac
help=$("$command" service --help 2>&1)
case "$help" in \
  *"opencode service <subcommand>"*"start"*"status"*"stop"*) ;; \
  *)
    printf '%s\n' "$command no longer exposes the expected OpenCode service help" >&2
    exit 1
    ;;
esac

%files
%dir %{_docdir}/opencode
%license %{_docdir}/opencode/LICENSE
%doc %{_docdir}/opencode/THIRD_PARTY_NOTICES.md
%{_bindir}/opencode
%{_datadir}/applications/ai.opencode.desktop.desktop
%{_datadir}/applications/opencode-desktop.desktop
%{_datadir}/icons/hicolor/*/apps/opencode.png
%{_metainfodir}/ai.opencode.desktop.metainfo.xml
%{_datadir}/opencode
/opt/OpenCode

%changelog
* Sun Dec 20 2026 Nikos <14947634+Iolaum@users.noreply.github.com> - 2.6.6-1
- repackage the new upstream desktop layout without replacing its opencode command
- drop the separate CLI artifact and compatibility command; check the bundled CLI
- declare desktop runtime libraries not picked up by RPM dependency scanning
- supply downstream AppStream metadata without a screenshot when upstream omits it

* Sun Oct 25 2026 Nikos <14947634+Iolaum@users.noreply.github.com> - 2.1.4-1
- follow stable v2 desktop and matching CLI artifacts from the upstream files service
- expose opencode with an opencode-cli compatibility symlink
- preserve the v2 desktop payload and verify all packaged CLI entry points

* Mon Mar 16 2026 Nikos <14947634+Iolaum@users.noreply.github.com> - 1.2.27-2
- disable RPM strip/post-processing steps that truncate the bundled OpenCode CLI payload
- add CLI smoke checks so builds fail if the packaged binary falls back to Bun behavior
