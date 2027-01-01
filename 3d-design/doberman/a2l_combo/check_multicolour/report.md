# Doberman_Biscoff_A2L_92pct_multicolour.3mf: 4 pass, 2 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 304 x 294 x 42 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 458,396 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | 102.2 cm2 of steep overhang, sliced with supports | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 20 N along x: weakest 27 mm in, 35.3 MPa, 1.1x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 42 mm tall on a 169 mm base with its supports, bed slows to 6.7 m/s2 up there, 228 g | Bambu A2L preset, height rule |
| FAIL | 6. Colour, time and waste | 11 h 52 min, 228 g, 208 layers, 2 colours, 203 changes on 203 layers, 74.2 g purged. One colour: 7 h 13 min, 142 g. purge is over half the weight of the part: print several at once or cut the colour layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 12 min, 6 g. Print it, then rerun with --printed | a real print |
