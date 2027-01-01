# 0_test_piece.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 113 x 73 x 6 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 8 parts, 36,782 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | look in the preview at: long bridging extrusions; bridges 17 mm at 2.6 mm up | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 5 N along x: weakest 2 mm in, 6.7 MPa, 5.3x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 4 mm tall on a 18 mm base, bed slows to 7.9 m/s2 up there, 17 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 46 min, 17 g, 31 layers, 2 colours, 10 changes on 10 layers, 3.6 g purged. One colour: 29 min, 12 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 29 min, 12 g. Print it, then rerun with --printed | a real print |
