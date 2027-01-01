cd /tmp/w; export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH
while [ ! -f sl/all.done ]; do sleep 1; done
bash slb.sh 6_cloak_lower x_lower_two_colour; touch slices.done
bash chk.sh 0_face_test 1_faces 2_hands_feet 3_jesus_hair 4_gown 5_scarf 10_base_pins 7_cloak_upper 8_dress_lower 9_dress_upper 6_cloak_lower 5_scarf_leaves
