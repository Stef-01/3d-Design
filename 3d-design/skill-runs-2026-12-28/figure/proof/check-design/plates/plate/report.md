# plate.3mf: 5 pass, 2 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 304 x 294 x 42 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 385,494 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| FAIL | 3. Walls and overhangs | Bambu Studio warns: an overhang that its supports cannot reach. Open the preview to see where; 102.2 cm2 of steep overhang, sliced with supports | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 2 mm in, 0.3 MPa, 44.1x margin (assumed knock at the top: give the real load with --load) | beam sections, 4 walls + 30% infill |
| PASS | 5. Stays up on the moving bed | 42 mm tall on a 169 mm base with its supports, bed slows to 6.7 m/s2 up there, 193 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 11 h 40 min, 193 g, 208 layers | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| FAIL | 9. Saved for the A2L | the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | the file's own settings |
