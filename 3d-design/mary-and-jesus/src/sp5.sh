cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f *5x.done
$P split2.py >sp2.log 2>&1; $P split3.py >sp3.log 2>&1; $P split4.py >sp4.log 2>&1; $P trim.py >tr.log 2>&1; $P split5.py > sp5.log 2>&1; $P plates.py > pl.log 2>&1; touch b5x.done; $P fit.py > fit.log 2>&1; $P asm.py face >asm.log 2>&1; $P asm.py hold >asm.log 2>&1; $P asm.py full >asm.log 2>&1; touch a5x.done
