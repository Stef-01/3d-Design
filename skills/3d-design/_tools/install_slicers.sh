#!/usr/bin/env bash
# Bambu Studio 2.9.2.65 and OrcaSlicer 2.5.4 without a screen, for Ubuntu 24.04. Official GitHub release files, checked by sha256, unpacked (no FUSE needed).
# Stefan said yes to downloading and running both on Claude's own cloud computer on Dec 26 2026, for the sculptural tower. Never sends anything to a printer.
set -euo pipefail
P="${P:-/opt/3d}/slicers"; HERE="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$P"; cd "$P"
sudo apt-get update -q >/dev/null; sudo apt-get install -y -q xvfb libwebkit2gtk-4.1-0 libsecret-1-0 libmspack0t64 libsoup-3.0-0 libgstreamer-plugins-base1.0-0 >/dev/null
get() { # NAME SHA256 URL
  [ -x "$1/squashfs-root/AppRun" ] && return 0; mkdir -p "$1"; curl -fsSL --retry 3 -o "$1/a.AppImage" "$3"; echo "$2  $1/a.AppImage" | sha256sum -c -; chmod +x "$1/a.AppImage"; (cd "$1" && ./a.AppImage --appimage-extract >/dev/null && rm a.AppImage); }
get bambu 7a94fed5e851157dd6ec18877a7657dd6d6407284c592736d3144555ed5bc04c https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.65/BambuStudio_ubuntu24.04-v02.09.02.65-20261208142859.AppImage
get orca aea86c5739040cec064a9e39b60ed3ac2eaa9e8955d2f5a72a2dc021cb91f594 https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v2.5.4/OrcaSlicer_Linux_AppImage_Ubuntu2404_V2.5.4.AppImage
# wrappers, so the skills that look for a slicer on PATH find one
mkdir -p ../bin; for k in bambu:bambu-studio orca:orca-slicer; do printf '#!/bin/sh\n[ "$1" = --version ] && { echo "%s"; exit 0; }\nexec xvfb-run -a %s/%s/squashfs-root/AppRun "$@"\n' "${k#*:}" "$P" "${k%:*}" > "../bin/${k#*:}"; chmod +x "../bin/${k#*:}"; done
echo "slicers ready in $P. Try: bash $HERE/bambu_slice.sh FILE.3mf 1 OUTDIR"
