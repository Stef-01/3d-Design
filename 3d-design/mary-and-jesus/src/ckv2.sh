export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH; cd /tmp/w; rm -f ck/v2.done
printf '%s\n' 1_faces:3 2_hands_feet:3 3_jesus_hair:3 4_gown:10 10_base_pins:10 | xargs -P 2 -I{} bash -c 'x={}; n=${x%%:*}; l=${x##*:}; timeout 900 python /mnt/project-files/skills/3d-design/check_design.py print/$n.3mf --load z:$l --no-render --out ck/$n > ck/$n.tmp 2>&1; mv ck/$n.tmp ck/$n.txt'
bash slb.sh 1_faces 2_hands_feet 3_jesus_hair 4_gown 10_base_pins; touch ck/v2.done
