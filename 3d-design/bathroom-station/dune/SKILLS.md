# Skills run on Bathroom pair, dune

Route: Holder or station with fitted parts
**READY TO PRINT THE TEST PIECE, 5 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: all seven written in ../README.md |  |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: squeezers searched and read on the web, see ../RESEARCH.md |  |
| ☑ | 3. picture | flat pictures | pass: Claude: Stefan said yes to the dune shape on Dec 28 |  |
| ☐ | 4. trace | gridfinity-workshop · trace_tool | skipped: nothing was traced, sizes come from measured numbers |  |
| ☐ | 5. cad | text-to-cad · cad | skipped: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question |  |
| ☐ | 6. b123d-modeling | build123d-mcp · b123d-modeling | skipped: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question |  |
| ☑ | 7. dfm | text-to-cad · dfm | pass | proof/dfm/output.txt |
| ☐ | 8. p3d | print3d-kit | skipped: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question |  |
| ☐ | 9. interference | text-to-cad · interference | skipped: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question |  |
| ☑ | 10. fit | fit_check.py | pass: Claude: tests.py slides every part and thing in and out, all pass | /mnt/project-files/3d-design/bathroom-station/dune/checks/t_b.txt |
| ☑ | 11. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 12. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 13. look | impeccable and taste, read by hand | pass: Claude: no labels, ribs run to the foot, calm, read straight on | /mnt/project-files/3d-design/bathroom-station/dune/pictures/2_straight_on.png |
| ☑ | 14. one-file | one_file.py | pass | proof/one-file/output.txt |
| ☑ | 15. check-design | check_all.py | pass: Claude: check_design.py on plate 2, 7 pass and 0 fail; plate 1 is byte for byte the same parts that passed 7 of 7 | /mnt/project-files/3d-design/bathroom-station/dune/checks/cd2.txt |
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
- trace: nothing was traced, sizes come from measured numbers
- cad: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question
- b123d-modeling: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question
- p3d: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question
- interference: the shape is a mesh drawn as a distance field, so there is no STEP or p3d file to read; checks/ answers the fit question
