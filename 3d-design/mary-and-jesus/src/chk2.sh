export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH; cd /tmp/w; rm -f ck/b.done
printf "%s\n" 2_hands_feet:3 3_jesus_hair:3 10_base_pins:10 9_dress_upper:10 | xargs -P 3 -I{} bash -c 'x={}; n=${x%%:*}; l=${x##*:}; timeout 1500 python /mnt/project-files/skills/3d-design/check_design.py print/$n.3mf --load x:$l --no-render --out ck/$n > ck/$n.txt 2>&1'
bash slb.sh 3_jesus_hair 10_base_pins 2_hands_feet 9_dress_upper; touch ck/b.done
