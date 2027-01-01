cd /tmp/w; P=/opt/3d/blender-venv/bin/python
($P garm.py gown > gown.log 2>&1) & ($P scarf.py > scarf.log 2>&1; $P cloak.py > cloak.log 2>&1) & wait
$P - <<'X'
import sys; sys.path.insert(0,'/tmp/w'); import numpy as np, tidy
for n,it in (('gown',90),('cloak',10),('scarf',45),('bodice',60)):
    d=np.load(f'/tmp/w/{n}.npz'); np.savez(f'/tmp/w/{n}_t.npz',v=tidy.fair(d['v'],d['f'],it),f=d['f'])
X
