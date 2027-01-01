# plate02_tier_print_6x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 218 x 218 x 234 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 26,038 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 100 N along z: weakest 37 mm in, 0.4 MPa, 44.1x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 234 mm tall on a 183 mm base, bed slows to 1.0 m/s2 up there, 360 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 8 h 06 min, 360 g, 1167 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
