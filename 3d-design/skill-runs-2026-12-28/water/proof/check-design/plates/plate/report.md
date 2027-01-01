# plate.3mf: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 307 x 116 x 241 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 318,928 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 102 mm in, 0.6 MPa, 31.8x margin (assumed knock at the top: give the real load with --load) | beam sections, 3 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 241 mm tall on a 106 mm base, bed slows to 1.0 m/s2 up there, 305 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 7 h 56 min, 305 g, 1205 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PETG HF @BBL A2L | the file's own settings |
