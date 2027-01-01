#!/usr/bin/env bash
# One-time setup on macOS. Safe to re-run; finished steps are skipped.
#   .venv     Python packages from requirements.txt
#   .tools/   gridfinity_extended_openscad (GPL-3.0), pinned, not committed
# OpenSCAD itself is checked, not installed. On Linux x86_64, gridfinity-workshop's own setup_env.sh can install it.
set -euo pipefail
cd "$(dirname "$0")/.."
LIB=.tools/gridfinity_extended_openscad
LIB_URL=https://github.com/ostat/gridfinity_extended_openscad.git
LIB_COMMIT=94d5a3e2d39e0b90894c042a255fc487cfcc9197

if command -v uv >/dev/null 2>&1; then
  [ -d .venv ] || uv venv --quiet --python 3.12 .venv
  uv pip install --quiet --python .venv/bin/python -r requirements.txt
else
  [ -d .venv ] || python3 -m venv .venv
  .venv/bin/python -m pip install --quiet -r requirements.txt
fi
echo "Python packages: ready"

if [ ! -d "$LIB/.git" ]; then
  mkdir -p "$LIB"
  git -C "$LIB" init --quiet
  git -C "$LIB" remote add origin "$LIB_URL"
fi
if ! git -C "$LIB" cat-file -e "$LIB_COMMIT" 2>/dev/null; then
  git -C "$LIB" fetch --quiet --depth 1 origin "$LIB_COMMIT"
fi
git -C "$LIB" checkout --quiet "$LIB_COMMIT"
echo "Gridfinity library: ready"

if ! tools/gf --openscad; then
  echo "OpenSCAD development snapshot not found. The 2021.01 release is too old for the library. Install it with:"
  echo "  brew install --cask openscad@snapshot"
  echo "then run tools/setup.sh again. Everything except Gridfinity generation works without it."
  exit 1
fi

mkdir -p out
tools/gf make_bin.py cup --width 1 --depth 1 --height 2 --no-render --out out/setup-check --name setup-check >/dev/null
tools/py tools/print_check.py out/setup-check/setup-check.stl
echo "Setup complete"
