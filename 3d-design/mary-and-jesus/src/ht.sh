S=/mnt/project-files/skills/3d-design/_tools/bambu_slice.sh; cd /tmp/w; for a in -60 -25 0 90; do TO=100 bash $S print/h$a.3mf 1 sl/h$a > sl/h$a.txt 2>&1; done; touch sl/h.done
