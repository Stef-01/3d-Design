#!/usr/bin/env bash
# bambu_slice.sh PROJECT.3mf PLATE OUTDIR    a real Bambu Studio slice with the project's own settings; prints hours, grams, minutes by feature and any warning
# a big ribbed part takes 2 to 5 minutes; run at most 3 at once on 4 cores
set -u; H="$(cd "$(dirname "$0")" && pwd)"; F="$(realpath "$1")"; mkdir -p "$3"; O="$(realpath "$3")"; cd "$O"
timeout "${TO:-600}" xvfb-run -a "${P:-/opt/3d}/slicers/bambu/squashfs-root/AppRun" --slice "$2" --debug 1 --outputdir "$O" --export-3mf sliced.gcode.3mf "$F" > log.txt 2>&1
python3 "$H/slice_result.py" "$O"
