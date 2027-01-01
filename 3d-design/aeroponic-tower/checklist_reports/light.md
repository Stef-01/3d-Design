# plate01_light_parts_1_print_1x.3mf: 6 pass, 0 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 296 x 294 x 95 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 12 parts, 14,778 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d, lib3mf |
| PASS | 3. Walls and overhangs | look in the preview at: floating bridge anchors, long bridging extrusions; bridges 18 mm at 16.4 mm up | shapely, PrusaSlicer |
| PASS | 4. Strong at its weak point | 20 N along z: weakest 12 mm in, 1.5 MPa, 12.9x margin | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 30 mm tall on a 26 mm base, bed slows to 7.1 m/s2 up there, 372 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 14 h 35 min, 372 g, 475 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
