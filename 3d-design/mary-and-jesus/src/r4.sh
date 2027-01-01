cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f r3.done r3a.done
$P garm.py gown > gown.log 2>&1
$P - <<'X'
import sys; sys.path.insert(0,'/tmp/w'); import numpy as np, tidy
d=np.load('/tmp/w/gown.npz'); np.savez('/tmp/w/gown_t.npz',v=tidy.fair(d['v'],d['f'],40),f=d['f'])
X
bash r3.sh
