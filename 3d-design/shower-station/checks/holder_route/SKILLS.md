# Skills run on Shower ledge

Route: Holder or station with fitted parts
**NOT READY: dfm failed, analyze failed, check-design failed, test-piece missing, 5 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: printer, use and load, size, form, colours, filament and reference are in README.md | ../../README.md |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: compared shop shower shelves and the pen holder Stefan sent, and drew own shapes |  |
| ☑ | 3. picture | flat pictures | pass: Stefan: asked for this shape without ribs on Dec 29, for cleaning |  |
| ☐ | 4. trace | gridfinity-workshop · trace_tool | skipped: no photo of the bottles on a mat, so the sizes come from product pages |  |
| ☐ | 5. cad | text-to-cad · cad | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 6. b123d-modeling | build123d-mcp · b123d-modeling | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 7. dfm | text-to-cad · dfm | fail: Claude: its errors are the 0.46 mm feet of the snap-out props, thin on purpose. A real slice is on the fit test |  |
| ☐ | 8. p3d | print3d-kit | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 9. interference | text-to-cad · interference | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☑ | 10. fit | fit_check.py | pass: Claude: flow/src/lcheck.py lifts every bottle and scrubber in and out, all clear, checks/fit.txt | ../fit.txt |
| ☑ | 11. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☐ | 12. analyze | bambu-studio-ai · analyze | fail: Claude: 7 of 10, it asks for supports under the propped seat walls and the 12 mm glue channels |  |
| ☑ | 13. look | impeccable and taste, read by hand | pass: Claude, by eye: one plain front, names level and centred, rims even. Creases, notch and screw holes found in close-ups are gone | ../../flow/pictures/Shower_ledge_smooth_front.png |
| ☑ | 14. one-file | one_file.py | pass | proof/one-file/output.txt |
| ☐ | 15. check-design | check_all.py | fail: Claude: one failed line on each plate, a wide flat ceiling. It does not count the snap-out props. A real slice is on the fit test |  |
| ☑ | 16. orca | OrcaSlicer · text-to-cad print3d | pass | proof/orca/output.txt |
| ☐ | 17. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| parametric-3d-printing | cad fails, or a second build to compare | not needed or not run |
| openscad-bosl2 | he wants sliders to change sizes | not needed or not run |
| text-to-cad · fea | it is pushed or lifted | not needed or not run |
| BumpMesh | a ribbed or matt outside | not needed or not run |
| blender-hardsurface-modeling | the model lives in Blender | not needed or not run |
| text-to-cad · engineering-drawing | someone measures it by hand | not needed or not run |
| text-to-cad · render | he is choosing a look | not needed or not run |

Skipped, with the reason:
- cad: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- b123d-modeling: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- p3d: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- interference: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- trace: no photo of the bottles on a mat, so the sizes come from product pages
