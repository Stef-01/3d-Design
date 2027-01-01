cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f sp*.done
$P split3.py >sp3.log 2>&1; $P split4.py >sp4.log 2>&1; $P asm.py face >asm.log 2>&1; $P asm.py full >>asm.log 2>&1; $P asm.py hold >>asm.log 2>&1; touch spall.done
