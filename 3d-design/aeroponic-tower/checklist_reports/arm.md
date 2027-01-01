# arm.stl: 5 pass, 1 fail, 2 not run

| | Check | Result | Tool |
|---|---|---|---|
| PASS | 1. Fits the A2L | 113 x 32 x 26 mm on 330 x 320 x 325 | Bambu A2L preset, shapely |
| PASS | 2. Closed mesh | 1 part, 204 faces, closed, no parts overlapping | trimesh, PyMeshLab, manifold3d |
| PASS | 3. Walls and overhangs | look in the preview at: long bridging extrusions; bridges 18 mm at 16.4 mm up | shapely, PrusaSlicer |
| FAIL | 4. Strong at its weak point | 176 N along x: weakest 33 mm in, 34.6 MPa, 1.0x margin, needs 2x | beam sections, 2 walls + 15% infill |
| PASS | 5. Stays up on the moving bed | 26 mm tall on a 27 mm base, bed slows to 7.2 m/s2 up there, 25 g | Bambu A2L preset, height rule |
| PASS | 6. Colour, time and waste | 44 min, 25 g, 130 layers | PrusaSlicer with A2L settings, Bambu purge data |
| NOT RUN | 7. Looks right (person) | open look.png, judge it, then rerun with --looked [no picture: skipped] | Blender Cycles picture + a person |
| NOT RUN | 8. Test piece printed (person) | make a small piece of the riskiest joint, clip or letter and pass it with --test-piece | a real print |
