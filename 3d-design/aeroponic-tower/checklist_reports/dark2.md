# plate05_dark_parts_2_print_1x.3mf: 5 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 317 x 307 x 63 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 7 parts, 20,480 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 20 N along x: weakest 10 mm in, 81.9 MPa, 0.4x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 63 mm tall on a 37 mm base, bed slows to 6.1 m/s2 up there, 225 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 9 h 55 min, 225 g, 313 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
