# plate03_lid_two_colour_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 212 x 212 x 25 mm on 330 x 320 x 325, with room for the purge tower | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 2 parts, 8,530 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | no supports needed | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 20 N along z: weakest 7 mm in, 0.0 MPa, 99.0x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 25 mm tall on a 189 mm base, bed slows to 7.2 m/s2 up there, 116 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 2 h 55 min, 116 g, 125 layers, 2 colours, 4 changes on 4 layers, 1.6 g purged. One colour: 2 h 46 min, 114 g | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
