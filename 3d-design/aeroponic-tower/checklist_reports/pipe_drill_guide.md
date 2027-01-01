# plate03_drill_guide_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 130 x 121 x 116 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 5,250 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 20 N along z: weakest 57 mm in, 0.3 MPa, 71.6x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 116 mm tall on a 136 mm base, bed slows to 4.4 m/s2 up there, 79 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 2 h 04 min, 79 g, 580 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
