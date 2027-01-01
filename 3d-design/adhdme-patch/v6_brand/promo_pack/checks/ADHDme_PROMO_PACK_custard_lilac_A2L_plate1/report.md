# ADHDme_PROMO_PACK_custard_lilac_A2L.3mf plate 1: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 318 x 88 x 2 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 16 parts, 144,130 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 0 mm in, 0.0 MPa, 99.0x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 2 mm tall on a 35 mm base, bed slows to 8.0 m/s2 up there, 28 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 58 min, 28 g, 8 layers, 4 colours, 11 changes on 8 layers, 3.8 g wasted on colour changes. One colour: 43 min, 24 g | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PLA Basic @BBL A2L 0.4 nozzle | the file's own settings |
