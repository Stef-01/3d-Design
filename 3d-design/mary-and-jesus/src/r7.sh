cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f r7*.done
$P garm.py gown > gown.log 2>&1
$P - <<'X'
import sys; sys.path.insert(0,'/tmp/w'); import numpy as np, tidy
d=np.load('/tmp/w/gown.npz'); np.savez('/tmp/w/gown_t.npz',v=tidy.fair(d['v'],d['f'],40),f=d['f'])
X
$P solids.py > solids.log 2>&1; $P shots.py zoom > shots.log 2>&1; touch r7a.done; $P shots.py hero >> shots.log 2>&1; touch r7.done
