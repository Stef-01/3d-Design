# 04_TPU_seals_thick_for_3.3mm_wall_print_2x.3mf: 5 pass, 2 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| FAIL | 1. Fits the A2L | TPU is not set up here. The A2L is open and its bed stops at 80 C, so use PLA or PETG | Bambu A2L preset |
| PASS | 2. Closed mesh | 36 parts, 18,672 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| FAIL | 4. Strong at its weak point | 10 N along z: weakest 0 mm in, 27.6 MPa, 0.5x margin (assumed knock at the top: give the real load with --load), needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 9 mm tall on a 3 mm base, bed slows to 7.7 m/s2 up there, 39 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 1 h 49 min, 39 g, 47 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu TPU 95A HF @BBL A2L | the file's own settings |
