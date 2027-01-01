# plate04_dark_parts_1_print_1x.3mf: 5 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 317 x 307 x 12 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 7 parts, 8,344 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 20 N along x: weakest 10 mm in, 81.9 MPa, 0.4x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 12 mm tall on a 61 mm base, bed slows to 7.6 m/s2 up there, 179 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 4 h 14 min, 179 g, 60 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
