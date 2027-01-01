# Skills run on AirPods strap on its cup, standing in for a holder

Route: Holder or station with fitted parts
**NOT READY: brief missing, find missing, picture missing, cad missing, b123d-modeling missing, dfm missing, p3d missing, interference failed, fit failed, check-cad missing, analyze missing, look missing, check-design missing, orca missing, test-piece missing**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☐ | 1. brief | our brief | **missing** |  |
| ☐ | 2. find | bambu-studio-ai · search | **missing** |  |
| ☐ | 3. picture | flat pictures | **missing** |  |
| ☑ | 4. trace | gridfinity-workshop · trace_tool | pass | proof/trace/output.txt |
| ☐ | 5. cad | text-to-cad · cad | **missing** |  |
| ☐ | 6. b123d-modeling | build123d-mcp · b123d-modeling | **missing** |  |
| ☐ | 7. dfm | text-to-cad · dfm | **missing** |  |
| ☐ | 8. p3d | print3d-kit | **missing** |  |
| ☐ | 9. interference | text-to-cad · interference | fail: overlapping_parts at on_cup/strap: shares 11.63 mm | proof/interference/output.txt |
| ☐ | 10. fit | fit_check.py | fail: FAIL | proof/fit/output.txt |
| ☐ | 11. check-cad | mesh-repair · check-cad | **missing** |  |
| ☐ | 12. analyze | bambu-studio-ai · analyze | **missing** |  |
| ☐ | 13. look | impeccable and taste, read by hand | **missing** |  |
| ☐ | 14. check-design | check_all.py | **missing** |  |
| ☐ | 15. orca | OrcaSlicer · text-to-cad print3d | **missing** |  |
| ☐ | 16. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| parametric-3d-printing | cad fails, or a second build to compare | not needed or not run |
| openscad-bosl2 | he wants sliders to change sizes | not needed or not run |
| text-to-cad · fea | it is pushed or lifted | not needed or not run |
| BumpMesh | a ribbed or matt outside | pass |
| blender-hardsurface-modeling | the model lives in Blender | pass |
| text-to-cad · engineering-drawing | someone measures it by hand | pass |
| text-to-cad · render | he is choosing a look | pass |
