# Skills run on Bathroom station

Route: Holder or station with fitted parts
**READY TO PRINT THE TEST PIECE, 5 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: printer, use, size, form, colours, filament and references are in README.md |  |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: the script's sites are closed to this computer, so I searched and read the pages another way; see RESEARCH.md |  |
| ☑ | 3. picture | flat pictures | pass: Claude: Stefan chose two units (option A) on Dec 28; pictures of the refit sent the same day, no answer yet |  |
| ☐ | 4. trace | gridfinity-workshop · trace_tool | skipped: nothing was traced: every shape is drawn from measured numbers |  |
| ☐ | 5. cad | text-to-cad · cad | skipped: the model is a mesh drawn in Python (manifold), so there is no STEP file for it to read |  |
| ☐ | 6. b123d-modeling | build123d-mcp · b123d-modeling | skipped: the model is a mesh drawn in Python (manifold), not build123d |  |
| ☑ | 7. dfm | text-to-cad · dfm | pass: Claude: its one complaint is that it could not measure 17 small flat undersides; Bambu Studio slices them with no support and no warning, longest bridge 13 mm |  |
| ☐ | 8. p3d | print3d-kit | skipped: the model is a mesh, there is no p3d source to run |  |
| ☐ | 9. interference | text-to-cad · interference | skipped: needs a STEP assembly; the same question is answered by src/tests.py fit, saved in checks/tests |  |
| ☑ | 10. fit | fit_check.py | pass: Claude: src/tests.py slides every part and every thing in and out, all pass, checks/tests/t_*_fit.txt | /mnt/project-files/3d-design/bathroom-station/checks/tests/t_teeth_fit.txt |
| ☑ | 11. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 12. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 13. look | impeccable and taste, read by hand | pass: Claude: two calm units, one front line, every name readable from the front, nothing hidden | /mnt/project-files/3d-design/bathroom-station/pictures/3_both_units_front.png |
| ☑ | 14. one-file | one_file.py | pass | proof/one-file/output.txt |
| ☑ | 15. check-design | check_all.py | pass: Claude: check_design.py run on plates 1, 2 and 3, 7 pass and 0 fail each, checks/plates | /mnt/project-files/3d-design/bathroom-station/checks/plates/plate_3.txt |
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
- cad: the model is a mesh drawn in Python (manifold), so there is no STEP file for it to read
- b123d-modeling: the model is a mesh drawn in Python (manifold), not build123d
- trace: nothing was traced: every shape is drawn from measured numbers
- p3d: the model is a mesh, there is no p3d source to run
- interference: needs a STEP assembly; the same question is answered by src/tests.py fit, saved in checks/tests
