# fit_test_TPU_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 188 x 78 x 9 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 4 parts, 2,480 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | look in the preview at: loose extrusions; no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 2 N along z: weakest 0 mm in, 5.5 MPa, 3.4x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 9 mm tall on a 19 mm base, bed slows to 7.7 m/s2 up there, 7 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 18 min, 7 g, 47 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
