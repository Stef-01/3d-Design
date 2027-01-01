# 2_bone_tag_only.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 43 x 82 x 4 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 33,916 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 10 N along y: weakest 23 mm in, 15.0 MPa, 2.3x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 4 mm tall on a 42 mm base, bed slows to 7.9 m/s2 up there, 12 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 29 min, 12 g, 21 layers, 2 colours, 5 changes on 5 layers, 3.1 g purged. One colour: 16 min, 7 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 29 min, 12 g. Print it, then rerun with --printed | a real print |
