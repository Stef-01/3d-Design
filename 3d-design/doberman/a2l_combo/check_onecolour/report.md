# Doberman_Biscoff_A2L_92pct_onecolour.3mf: 5 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 304 x 294 x 42 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 385,494 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | 102.2 cm2 of steep overhang, sliced with supports | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 20 N along x: weakest 27 mm in, 35.3 MPa, 1.1x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 42 mm tall on a 169 mm base with its supports, bed slows to 6.7 m/s2 up there, 143 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 7 h 19 min, 143 g, 208 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 12 min, 6 g. Print it, then rerun with --printed | a real print |
