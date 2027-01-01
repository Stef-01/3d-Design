#!/usr/bin/env bash
# Rebuild the 3D design tools on a fresh cloud session (about 5 min, mostly Blender's 430 MB).
# Skill folders live next to this script and persist; the tools go to $P and do not. Versions are pinned.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; P="${P:-/opt/3d}"
command -v prusa-slicer >/dev/null && command -v openscad >/dev/null && command -v admesh >/dev/null || { sudo apt-get update -q && sudo apt-get install -y -q openscad xvfb admesh prusa-slicer; }
sudo mkdir -p "$P/bin" && sudo chown "$(id -u):$(id -g)" "$P" "$P/bin"; cd "$P"
# the shared folder cannot host a Python build, so build the two bundled packages from a copy
B="$(mktemp -d)"; cp -r "$HERE/print3d-kit__skurzynowski" "$HERE/print3d-blender-x2d__mfranzon" "$B/"
at() { # at DIR REPO COMMIT [sparse paths...]
  [ -d "$1/.git" ] && return 0; git init -q "$1"; git -C "$1" remote add origin "https://github.com/$2.git"
  [ $# -gt 3 ] && { git -C "$1" config remote.origin.promisor true; git -C "$1" config remote.origin.partialclonefilter blob:none; git -C "$1" sparse-checkout set "${@:4}"; git -C "$1" fetch -q --depth 1 --filter=blob:none origin "$3"; } || git -C "$1" fetch -q --depth 1 origin "$3"
  git -C "$1" checkout -q FETCH_HEAD; }
# CAD and mesh tools (Python 3.12: CadQuery's kernel has no 3.13 wheels)
[ -d venv ] || uv venv -q --python 3.12 venv
uv pip install -q --python venv/bin/python cadquery==2.8.0 build123d==0.12.0 trimesh==5.2.6 manifold3d==4.0.0 shapely==2.2.0 pymeshlab==2025.7.post1 lib3mf==2.5.0 \
  'numpy<2.6' scikit-image==0.26.0 scipy networkx lxml rtree Pillow matplotlib pyrender vtk opencv-contrib-python-headless ezdxf reportlab paho-mqtt requests build123d-mcp==0.3.93 mesh-repair-mcp==0.6.0 
# the two bundled packages: only when missing, since pip can't replace them in place
venv/bin/python -c 'import print3d' 2>/dev/null || uv pip install -q --python venv/bin/python "$B/print3d-blender-x2d__mfranzon"
[ -x venv/bin/p3d ] || uv pip install -q --python venv/bin/python "$B/print3d-kit__skurzynowski"
# build123d pulls a kernel build that breaks CadQuery; put the full one back (order matters)
uv pip uninstall -q --python venv/bin/python cadquery-ocp-novtk || true
uv pip install -q --python venv/bin/python --reinstall "cadquery-ocp==$(venv/bin/python -c 'import importlib.metadata as m;print(m.version("cadquery-ocp"))')"
# Blender 5.3 as a Python module, plus a `blender` command the skills can call
[ -d blender-venv ] || uv venv -q --python 3.13 blender-venv
uv pip install -q --python blender-venv/bin/python bpy==5.3.1 trimesh numpy manifold3d
cp "$HERE/_tools/blender_shim.py" bin/blender && chmod +x bin/blender
# text-to-cad: CAD plus stress simulation (CalculiX). It reports usage by default, so switch that off
uv tool install -q cad==0.11.30; "$HOME/.local/bin/cad" telemetry off >/dev/null
at openscad-libs/BOSL2 BelfrySCAD/BOSL2 e3d33174a6c971cccd78fd3d7913c18387b89a43
# Bambu Studio's own printer presets and measured purge data (files only, not the program)
at bambu-profiles bambulab/BambuStudio 9d78c04efd9d0bb9354c1b7ee547a291c5d9f50e resources/profiles/BBL resources/flush
# looks: surface textures (BumpMesh) and image to layered colour print (Kromacut)
at bumpmesh CNCKitchen/stlTexturizer fd50bdc466fddccbd2f64f92783e5634a6d0c990
[ -d bumpmesh/node_modules ] || (cd bumpmesh && npm i --no-save --no-package-lock --ignore-scripts --no-audit --no-fund --loglevel=error three@0.170.0 fflate@0.8.3 >/dev/null)
at kromacut vycdev/Kromacut 54f746e6a4ed6b92e629f6d6072048db0e78a847
[ -d kromacut/node_modules ] || (cd kromacut && npm ci --ignore-scripts --no-audit --no-fund --loglevel=error >/dev/null)
printf '#!/bin/sh\nexec node --no-warnings --experimental-strip-types %s/kromacut/cli/run.ts "$@"\n' "$P" > bin/kromacut; chmod +x bin/kromacut
printf '#!/bin/sh\n# OpenSCAD needs a screen for pictures only\ncase "$*" in *.png*) [ -z "$DISPLAY" ] && exec xvfb-run -a /usr/bin/openscad "$@";; esac\nexec /usr/bin/openscad "$@"\n' > bin/openscad; chmod +x bin/openscad
rm -rf "$B"
venv/bin/python -c "import cadquery, build123d, trimesh, manifold3d, pymeshlab, lib3mf; print('CAD env OK')"
bin/blender --version; bin/kromacut --version
echo "In each shell:  source $HERE/_tools/env.sh"
echo "Then prove the checker:  $P/venv/bin/python $HERE/_check/selftest.py"
# Real slices: Bambu Studio and OrcaSlicer without a screen, about 10 s. Stefan said yes to both on Dec 26 2026, for this cloud computer only
if [ "${1:-}" = --slicers ]; then P="$P" bash "$HERE/_tools/install_slicers.sh"; else echo "Real slicer times: bash install-tools.sh --slicers (see README)"; fi
