# Shower_station_smooth_A2L.3mf plate 2: 6 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 300 x 290 x 87 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 4 parts, 152,068 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| FAIL | 3. Walls and overhangs | 1.8 cm2 hangs flatter than 30 degrees: turn it, or rerun with --supports; a 43 mm wide flat ceiling at 77.5 mm up is too far to bridge | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 40 mm in, 0.0 MPa, 99.0x margin (assumed knock at the top: give the real load with --load) | beam sections, 3 walls + 8% infill |
| PASS | 5. Stays up on the moving bed | 87 mm tall on a 164 mm base, bed slows to 5.3 m/s2 up there, 600 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 17 h 39 min, 600 g, 445 layers, 2 colours, 1 changes on 1 layers, 15.8 g wasted on colour changes. One colour: 17 h 16 min, 589 g | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PETG Basic @BBL A2L 0.4 nozzle | the file's own settings |
