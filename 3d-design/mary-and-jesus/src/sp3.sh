cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f body.done
$P split4.py >sp4.log 2>&1 && $P split5.py > sp5.log 2>&1 && $P plates.py > pl.log 2>&1; touch body.done; $P asm.py full >asm.log 2>&1;  $P asm.py hold >asm.log 2>&1; touch asm.done
