# Doberman_Biscoff_A2L_92pct_lettering-only.3mf: 5 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 304 x 294 x 42 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 392,064 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | 102.2 cm2 of steep overhang, sliced with supports | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 20 N along x: weakest 27 mm in, 35.3 MPa, 1.1x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 42 mm tall on a 169 mm base with its supports, bed slows to 6.7 m/s2 up there, 171 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 8 h 34 min, 171 g, 208 layers, 2 colours, 54 changes on 54 layers, 19.7 g purged. One colour: 7 h 15 min, 143 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | piece slices: 12 min, 6 g. Print it, then rerun with --printed | a real print |
