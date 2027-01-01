# Skills run on Shower ledge

Route: Planter or tower that holds water
**NOT READY: dfm failed, analyze failed, check-design failed, test-piece missing, 3 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: printer, use and load, size, form, colours, filament and reference are in README.md | ../../README.md |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: compared shop shower shelves and the pen holder Stefan sent, and drew own shapes |  |
| ☑ | 3. picture | flat pictures | pass: Stefan: asked for this shape without ribs on Dec 29, for cleaning |  |
| ☐ | 4. cad | text-to-cad · cad | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 5. b123d-modeling | build123d-mcp · b123d-modeling | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 6. dfm | text-to-cad · dfm | fail: Claude: its errors are the 0.46 mm feet of the snap-out props, thin on purpose. A real slice is on the fit test |  |
| ☑ | 7. detect | 3d-printing-bambu · detect_features | pass | proof/detect/output.txt |
| ☑ | 8. fit | fit_check.py | pass: Claude: flow/src/lcheck.py lifts every bottle and scrubber in and out, all clear, checks/fit.txt | ../fit.txt |
| ☑ | 9. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☐ | 10. asset-qa | blender-asset-qa | skipped: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read |  |
| ☐ | 11. analyze | bambu-studio-ai · analyze | fail: Claude: 7 of 10, it asks for supports under the propped seat walls and the 12 mm glue channels |  |
| ☑ | 12. look | impeccable and taste, read by hand | pass: Claude, by eye: one plain front, names level and centred, rims even. Creases, notch and screw holes found in close-ups are gone | ../../flow/pictures/Shower_ledge_smooth_front.png |
| ☑ | 13. one-file | one_file.py | pass: Claude: same file, READY in the holder route |  |
| ☐ | 14. check-design | check_all.py | fail: Claude: one failed line on each plate, a wide flat ceiling. It does not count the snap-out props. A real slice is on the fit test |  |
| ☑ | 15. orca | OrcaSlicer · text-to-cad print3d | pass: Claude: same file, passed in the holder route |  |
| ☐ | 16. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| text-to-cad · fea | a full tank or a tall stack | not needed or not run |
| text-to-cad · interference | more than two parts | not needed or not run |
| blender-geometry-nodes | ribs or a repeated pattern | not needed or not run |
| BumpMesh | a stone or stipple finish | not needed or not run |
| blender-retopology-uv | over 300,000 faces | not needed or not run |

Skipped, with the reason:
- cad: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- b123d-modeling: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
- asset-qa: the shape is a mesh drawn as a distance field, so there is no STEP, p3d or Blender file for it to read
