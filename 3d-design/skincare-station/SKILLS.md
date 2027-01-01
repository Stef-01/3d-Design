# Skills run on Skincare station, the dune

Route: Holder or station with fitted parts
**READY, 2 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: printer, use and load, size, form, colours, filament and references are all in the README. Bottle sizes are assumed, not measured | pictures/Dune_angled.png |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: Skincare holder by Laux (Stefan's base model) and the ribbed pen holder file Stefan sent, studied for ideas only, nothing copied |  |
| ☑ | 3. picture | flat pictures | pass: Stefan: turned down the lilies and the ribbon, asked for a more organic form, then asked for the words, order, ribs and print to be finished on the dune | pictures/Dune_front.png |
| ☐ | 4. trace | gridfinity-workshop · trace_tool | skipped: no photo of Stefan's bottles on a mat, so the sizes are assumed and written in the README |  |
| ☑ | 5. cad | text-to-cad · cad | pass | proof/cad/output.txt |
| ☑ | 6. b123d-modeling | build123d-mcp · b123d-modeling | pass | proof/b123d-modeling/output.txt |
| ☑ | 7. dfm | text-to-cad · dfm | pass | proof/dfm/output.txt |
| ☑ | 8. p3d | print3d-kit | pass | proof/p3d/output.txt |
| ☑ | 9. interference | text-to-cad · interference | pass | proof/interference/output.txt |
| ☑ | 10. fit | fit_check.py | pass | proof/fit/output.txt |
| ☑ | 11. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 12. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 13. look | impeccable and taste, read by hand | pass: Claude: front, angled and plate pictures looked at. Names level and centred, ribs all round, a dark spot on one sleeve traced to stray skins and fixed. Not seen printed | pictures/Dune_one_plate.png |
| ☑ | 14. one-file | one_file.py | pass | proof/one-file/output.txt |
| ☑ | 15. check-design | check_all.py | pass | proof/check-design/output.txt |
| ☑ | 16. orca | OrcaSlicer · text-to-cad print3d | pass: +4% hours against Bambu Studio | proof/orca/output.txt |
| ☐ | 17. test-piece | test print | skipped: Stefan asked for one long print instead of a fit test first (Dec 28). If a pump doesn't fit, only its sleeve is reprinted |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| parametric-3d-printing | cad fails, or a second build to compare | not needed or not run |
| openscad-bosl2 | he wants sliders to change sizes | not needed or not run |
| text-to-cad · fea | it is pushed or lifted | pass |
| BumpMesh | a ribbed or matt outside | not needed or not run |
| blender-hardsurface-modeling | the model lives in Blender | not needed or not run |
| text-to-cad · engineering-drawing | someone measures it by hand | not needed or not run |
| text-to-cad · render | he is choosing a look | not needed or not run |

Skipped, with the reason:
- trace: no photo of Stefan's bottles on a mat, so the sizes are assumed and written in the README
- test-piece: Stefan asked for one long print instead of a fit test first (Dec 28). If a pump doesn't fit, only its sleeve is reprinted
