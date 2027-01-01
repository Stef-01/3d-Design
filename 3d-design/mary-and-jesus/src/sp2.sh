cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f fine.done
$P split3.py >sp3.log 2>&1 && $P split4f.py >sp4f.log 2>&1 && $P split5.py > sp5.log 2>&1 && $P plates.py > pl.log 2>&1; touch fine.done; $P asm.py face >asm.log 2>&1;  touch asm.done
