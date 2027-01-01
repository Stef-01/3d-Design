# 03_drill_guide_print_1x.3mf: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 130 x 121 x 116 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 5,316 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 57 mm in, 0.1 MPa, 99.0x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 116 mm tall on a 120 mm base, bed slows to 4.4 m/s2 up there, 74 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 2 h 20 min, 74 g, 580 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PETG HF @BBL A2L | the file's own settings |
