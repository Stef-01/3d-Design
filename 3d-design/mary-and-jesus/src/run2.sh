cd /tmp/w; P=/opt/3d/blender-venv/bin/python
$P cloak.py > cloak.log 2>&1
$P - <<'X'
import sys; sys.path.insert(0,'/tmp/w'); import numpy as np, tidy
for n,it in (('cloak',10),('scarf',45),('gown',90),('bodice',60)):
    d=np.load(f'/tmp/w/{n}.npz'); np.savez(f'/tmp/w/{n}_t.npz',v=tidy.fair(d['v'],d['f'],it),f=d['f'])
X
$P solids.py 2>&1 | grep -E 'parts|Error|line'
for w in full close; do $P shots.py $w 2>&1 | grep -E 'Error|line' & done; wait
