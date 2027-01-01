#!/usr/bin/env bash
# orca_slice.sh PROJECT.3mf OUTDIR [PLATE]    second opinion from OrcaSlicer on plate 1, or on PLATE (0 = every plate). Run a Bambu project through orca_file.py first
set -u; F="$(realpath "$1")"; mkdir -p "$2"; O="$(realpath "$2")"; cd "$O"
timeout "${TO:-600}" xvfb-run -a "${P:-/opt/3d}/slicers/orca/squashfs-root/AppRun" --datadir "$O/data" --slice "${3:-1}" --allow-newer-file --debug 1 --outputdir "$O" --export-3mf sliced.gcode.3mf "$F" > log.txt 2>&1
ls plate_*.gcode >/dev/null 2>&1 || { tail -3 log.txt; exit 0; }
for g in $(ls plate_*.gcode | sort -V); do echo "$g: $(grep -m1 "total estimated time" $g) $(grep -m1 "filament used \[g\]" $g)"; done
