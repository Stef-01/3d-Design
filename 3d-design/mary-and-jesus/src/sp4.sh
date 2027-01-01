cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f fine.done
$P split3.py >sp3.log 2>&1; while [ ! -f body.done ]; do sleep 1; done; $P split4f.py >sp4f.log 2>&1; $P eyez.py > ez.log 2>&1; touch ez.done; $P split5.py > sp5.log 2>&1 && $P plates.py > pl.log 2>&1; touch fine.done
