# 05_optional_net_cups_print_1x.3mf: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 302 x 302 x 54 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 24 parts, 102,720 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 8 mm in, 0.7 MPa, 26.6x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 54 mm tall on a 38 mm base, bed slows to 6.3 m/s2 up there, 285 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 11 h 04 min, 285 g, 270 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PETG HF @BBL A2L | the file's own settings |
