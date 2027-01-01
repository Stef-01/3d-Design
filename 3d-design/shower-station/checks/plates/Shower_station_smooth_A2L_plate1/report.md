# Shower_station_smooth_A2L.3mf plate 1: 6 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 311 x 304 x 64 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 23 parts, 47,822 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| FAIL | 3. Walls and overhangs | a 43 mm wide flat ceiling at 20.5 mm up is too far to bridge | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 2 mm in, 3.9 MPa, 4.8x margin (assumed knock at the top: give the real load with --load) | beam sections, 3 walls + 8% infill |
| PASS | 5. Stays up on the moving bed | 64 mm tall on a 58 mm base, bed slows to 6.0 m/s2 up there, 197 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 5 h 59 min, 197 g, 348 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PETG Basic @BBL A2L 0.4 nozzle | the file's own settings |
