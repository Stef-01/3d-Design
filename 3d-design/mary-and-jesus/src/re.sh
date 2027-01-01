cd /tmp/w; P=/opt/3d/blender-venv/bin/python; rm -f re*.done; export PATH=/opt/3d/bin:/opt/3d/venv/bin:$PATH
$P redo_mary.py > redo.log 2>&1; touch re1.done; $P split5.py > sp5.log 2>&1; $P plates.py test faces base > pl.log 2>&1; bash slb.sh 1_faces 0_face_test 10_base_pins; touch re2.done; $P fit.py > fit.log 2>&1; touch re3.done
