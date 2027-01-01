# optional_net_cups_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 302 x 302 x 54 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 24 parts, 102,720 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 20 N along z: weakest 8 mm in, 1.4 MPa, 13.3x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 54 mm tall on a 54 mm base, bed slows to 6.3 m/s2 up there, 301 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 21 h 15 min, 301 g, 270 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
