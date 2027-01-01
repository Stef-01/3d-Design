cd /tmp/w; export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH; rm -f ckall.done
bash slb.sh 10_base_pins
bash chk.sh 1_faces 0_face_test 10_base_pins 2_hands_feet 3_jesus_hair 4_gown 5_scarf 7_cloak_upper 8_dress_lower 9_dress_upper 6_cloak_lower 5_scarf_leaves; touch ckall.done
