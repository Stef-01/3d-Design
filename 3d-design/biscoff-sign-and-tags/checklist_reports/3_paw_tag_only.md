# 3_paw_tag_only.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 57 x 64 x 5 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 38,344 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 10 N along y: weakest 3 mm in, 8.3 MPa, 4.2x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 5 mm tall on a 59 mm base, bed slows to 7.8 m/s2 up there, 12 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 35 min, 12 g, 27 layers, 2 colours, 8 changes on 8 layers, 2.9 g purged. One colour: 19 min, 8 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 29 min, 12 g. Print it, then rerun with --printed | a real print |
