# Skincare_dune_A2L.3mf: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 316 x 312 x 88 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 15 parts, 323,568 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | bridges 11 mm at 0.8 mm up | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 2 mm in, 0.2 MPa, 68.9x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 10% infill |
| PASS | 5. Stays up on the moving bed | 36 mm tall on a 43 mm base, bed slows to 6.9 m/s2 up there, 467 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 18 h 41 min, 467 g, 368 layers, 2 colours, 58 changes on 58 layers, 30.4 g wasted on colour changes. One colour: 17 h 12 min, 443 g | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PLA Basic @BBL A2L 0.4 nozzle | the file's own settings |
