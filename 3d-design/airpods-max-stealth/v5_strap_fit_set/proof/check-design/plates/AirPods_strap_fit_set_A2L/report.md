# AirPods_strap_fit_set_A2L.3mf: 7 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 86 x 59 x 10 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 3 parts, 740 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | held at 165,178.3,5,12, pushed 206.5,191.4,5>3.65,0,0 and 123.5,191.4,5>-3.65,0,0 N: 4.5 MPa pulling the layers apart and 15.6 MPa in all, worst at 123, 182, 5. 2.5x margin, moves 2.3 mm | small cubes of 0.6 mm, elastic, within about 15% on plain bars |
| PASS | 5. Stays up on the moving bed | 10 mm tall on a 15 mm base, bed slows to 7.7 m/s2 up there, 6 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 21 min, 6 g, 50 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| PASS | 9. Saved for the A2L | Bambu Lab A2L 0.4 nozzle, 0.20mm Standard @BBL A2L, Bambu PLA Basic @BBL A2L 0.4 nozzle | the file's own settings |
