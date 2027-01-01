cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f r6*.done
($P garm.py gown > gown.log 2>&1) & ($P garm.py bodice > bodice.log 2>&1; $P cloak.py > cloak.log 2>&1) & wait
$P - <<'X'
import sys; sys.path.insert(0,'/tmp/w'); import numpy as np, tidy
for n,it in (('gown',40),('cloak',10),('scarf',45),('bodice',60)):
    d=np.load(f'/tmp/w/{n}.npz'); np.savez(f'/tmp/w/{n}_t.npz',v=tidy.fair(d['v'],d['f'],it),f=d['f'])
X
$P solids.py > solids.log 2>&1; $P shots.py zoom > shots.log 2>&1; touch r6a.done; $P shots.py hero >> shots.log 2>&1; touch r6.done
