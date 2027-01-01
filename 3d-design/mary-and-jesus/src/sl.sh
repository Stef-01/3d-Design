S=/mnt/project-files/skills/3d-design/_tools/bambu_slice.sh; cd /tmp/w; one(){ TO=1500 bash $S $1 1 sl/$2 > sl/$2.txt 2>&1; }
(one vv/c_light.3mf c_light) & (one vv/c_cubic.3mf c_cubic) & wait; touch sl/v.done
