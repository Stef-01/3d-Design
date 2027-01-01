export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH; cd /tmp/w; rm -f ck/v3.done
while [ ! -f ck/v2.done ]; do sleep 2; done
printf '%s\n' 3_jesus_hair:3 10_base_pins:10 | xargs -P 2 -I{} bash -c 'x={}; n=${x%%:*}; l=${x##*:}; timeout 900 python /mnt/project-files/skills/3d-design/check_design.py print/$n.3mf --load z:$l --no-render --out ck/$n > ck/$n.tmp 2>&1; mv ck/$n.tmp ck/$n.txt'
bash slb.sh 3_jesus_hair 10_base_pins; touch ck/v3.done
