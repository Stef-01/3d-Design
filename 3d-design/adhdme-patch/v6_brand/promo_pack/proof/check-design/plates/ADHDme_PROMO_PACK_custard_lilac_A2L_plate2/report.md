# ADHDme_PROMO_PACK_custard_lilac_A2L.3mf plate 2: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 317 x 307 x 2 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 55 parts, 645,930 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 1 mm in, 0.0 MPa, 99.0x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 2 mm tall on a 23 mm base, bed slows to 8.0 m/s2 up there, 112 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 2 h 55 min, 112 g, 8 layers, 4 colours, 10 changes on 8 layers, 3.3 g wasted on colour changes. One colour: 2 h 42 min, 109 g | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PLA Basic @BBL A2L 0.4 nozzle | the file's own settings |
