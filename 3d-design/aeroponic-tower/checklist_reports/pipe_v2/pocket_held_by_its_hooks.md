# pocket.stl: 6 pass, 0 fail, 3 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 72 x 80 x 85 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 7,986 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | held at -22.8,-14.0,11.5,3 and -21.0,-5.0,11.5,3 and -21.0,5.0,11.5,3 and -22.8,14.0,11.5,3 and -14.9,-4.9,81.5,3 and -14.9,4.9,81.5,3, pushed 34.2,-7.1,33.8>0,0,12 and 34.2,7.1,33.8>0,0,12 N: 0.0 MPa pulling the layers apart and 14.8 MPa in all, worst at 33, -6, 37. 2.4x margin, moves 0.7 mm | small cubes of 1.0 mm, elastic, within about 15% on plain bars |
| PASS | 5. Stays up on the moving bed | 85 mm tall on a 34 mm base, bed slows to 5.4 m/s2 up there, 23 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 1 h 23 min, 23 g, 425 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| NOT RUN | 9. Saved for the A2L | holds shapes only, no printer settings: pick the A2L 0.4 nozzle and the filament when it opens | the file's own settings |
