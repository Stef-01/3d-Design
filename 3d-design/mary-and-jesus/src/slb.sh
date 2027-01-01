# slice a list of plates two at a time
S=/mnt/project-files/skills/3d-design/_tools/bambu_slice.sh; cd /tmp/w; rm -f sl/all.done
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'mkdir -p sl/{}; TO=1500 bash '$S' print/{}.3mf 1 sl/{} > sl/{}.txt 2>&1'; touch sl/all.done
