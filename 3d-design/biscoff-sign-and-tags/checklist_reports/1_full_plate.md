# 1_full_plate.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 322 x 312 x 14 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 12 parts, 117,500 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | look in the preview at: floating bridge anchors, long bridging extrusions; bridges 17 mm at 2.6 mm up | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 5 N along y: weakest 11 mm in, 15.5 MPa, 2.3x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 14 mm tall on a 12 mm base, bed slows to 7.6 m/s2 up there, 212 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 6 h 32 min, 212 g, 70 layers, 3 colours, 27 changes on 24 layers, 10.8 g purged. One colour: 5 h 50 min, 201 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 29 min, 12 g. Print it, then rerun with --printed | a real print |
