#!/usr/bin/env bash
# Slice every printed part with PrusaSlicer and an X2D-like PETG profile (Bambu Studio/OrcaSlicer can't be installed here).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$HERE/../tests/slice"; mkdir -p "$OUT"
for p in planter_body jet canopy_cap tray "$@"; do
  f="$HERE/work/$p.stl"; [ -f "$f" ] || f="$HERE/../test-kit/$p.stl"
  xvfb-run -a prusa-slicer --export-gcode --load "$HERE/x2d_petg.ini" --center 128,128 --output "$OUT/$p.gcode" "$f" > "$OUT/$p.log" 2>&1
  echo "$p exit=$?"
done
