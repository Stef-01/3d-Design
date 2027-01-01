# plate06_dark_parts_3_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 317 x 305 x 63 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 15 parts, 66,226 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 20 N along z: weakest 10 mm in, 1.0 MPa, 18.1x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 63 mm tall on a 37 mm base, bed slows to 6.1 m/s2 up there, 417 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 25 h 17 min, 417 g, 313 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
