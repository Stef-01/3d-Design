#!/bin/bash
# slice.sh OUT.json file.stl... : real PrusaSlicer builds with the A2L profile (EXTRA="--opt val" for options)
HERE=$(cd "$(dirname "$0")"&&pwd); 
one(){ f=$1; g=$(mktemp /tmp/XXXXXX.gcode); l=$(prusa-slicer --export-gcode --load ${INI:-$2/a2l_petg.ini} $EXTRA --center 165,160 --output $g "$f" 2>&1); rc=$?
 python3 - "$f" $g $rc "$l" <<'P'
import sys,re,json,os
f,g,rc,l=sys.argv[1:]; t=open(g,errors='ignore').read() if os.path.exists(g) else ''
q=lambda k:(re.search(r';\s*'+re.escape(k)+r'\s*=\s*(.+)',t) or [0,None])[1]
w=[x.strip() for x in l.splitlines() if re.search(r'(?i)warn|error|empty|outside|stab|bridg|support|floating|collaps|overhang',x) and 'Generating support' not in x]
tm=q('estimated printing time (normal mode)') or ''; h=sum(int(a)*b for a,b in zip([(re.search(r'(\d+)'+u,tm) or [0,0])[1] for u in 'dhms'],[24,1,1/60,1/3600]))
print(json.dumps(dict(file=os.path.basename(f),rc=int(rc),grams=float(q('total filament used [g]') or q('filament used [g]') or 0),hours=round(h,2),warn=w[:5])))
P
 rm -f $g; }
export -f one; printf '%s\n' "${@:1}" | xargs -P 4 -I{} bash -c 'one "$1" "$2"' _ {} $HERE
