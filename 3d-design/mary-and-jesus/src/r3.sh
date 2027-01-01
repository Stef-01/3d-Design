cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f r3.done
$P solids.py > solids.log 2>&1; $P shots.py zoom > shots.log 2>&1; touch r3a.done; $P shots.py hero >> shots.log 2>&1; $P shots.py full >> shots.log 2>&1; touch r3.done
