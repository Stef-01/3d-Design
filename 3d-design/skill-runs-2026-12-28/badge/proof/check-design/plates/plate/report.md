# plate.3mf: 6 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 43 x 82 x 4 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 33,916 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, Bambu Studio 02.09.02.65 |
| PASS | 4. Strong at its weak point | 10 N along z: weakest 3 mm in, 0.0 MPa, 99.0x margin (assumed knock at the top: give the real load with --load) | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 4 mm tall on a 42 mm base, bed slows to 7.9 m/s2 up there, 13 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 37 min, 13 g, 21 layers, 2 colours, 4 changes on 4 layers, 2.7 g wasted on colour changes. One colour: 27 min, 11 g | Bambu Studio 02.09.02.65 |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
| FAIL | 9. Saved for the A2L | the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | the file's own settings |
