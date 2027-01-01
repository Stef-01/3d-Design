# Skills run on AirPods Max strap fit set

Route: Clip, hook or part that carries weight
**READY TO PRINT THE TEST PIECE**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: A2L Combo, worn on the cup, grip held only by bending, 86 x 15 x 10 mm, same shape as v4, any PLA, v4 file opened today |  |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: web search, MakerWorld page opened. Clip-on cup covers exist, one gives no cup sizes, so a fit set is still needed |  |
| ☑ | 3. cad | text-to-cad · cad | pass | proof/cad/output.txt |
| ☑ | 4. b123d-modeling | build123d-mcp · b123d-modeling | pass | proof/b123d-modeling/output.txt |
| ☑ | 5. cadquery | parametric-3d-printing | pass | proof/cadquery/output.txt |
| ☑ | 6. dfm | text-to-cad · dfm | pass | proof/dfm/output.txt |
| ☑ | 7. fea | text-to-cad · fea | pass | proof/fea/output.txt |
| ☑ | 8. p3d | print3d-kit | pass | proof/p3d/output.txt |
| ☑ | 9. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 10. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 11. preview | bambu-studio-ai · preview | pass | proof/preview/output.txt |
| ☑ | 12. one-file | one_file.py | pass | proof/one-file/output.txt |
| ☑ | 13. check-design | check_all.py | pass | proof/check-design/output.txt |
| ☑ | 14. orca | OrcaSlicer · text-to-cad print3d | pass: -1% hours against Bambu Studio | proof/orca/output.txt |
| ☐ | 15. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| openscad-bosl2 | he wants sliders to change sizes | not needed or not run |
| build123d-mcp · b123d-edit | it replaces an older version | pass |
| build123d-mcp · b123d-repair | the gate fails | not needed or not run |
| fit_check.py | it slides over something | not needed or not run |
| text-to-cad · engineering-drawing | someone measures it by hand | not needed or not run |
| impeccable and taste, read by hand | it shows when worn | pass: Claude: opened the four-view picture. Plain strap, 1 to 3 small ribs on one clip, nothing else added |
