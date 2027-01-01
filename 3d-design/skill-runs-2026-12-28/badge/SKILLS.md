# Skills run on Biscoff sign

Route: Badge, sign or flat logo
**NOT READY: brief missing, find missing, picture missing, look missing, check-design failed, orca failed, test-piece missing**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☐ | 1. brief | our brief | **missing** |  |
| ☐ | 2. find | bambu-studio-ai · search | **missing** |  |
| ☐ | 3. picture | flat pictures | **missing** |  |
| ☑ | 4. match-colour | match_colour.py | pass | proof/match-colour/output.txt |
| ☑ | 5. bosl2 | openscad-bosl2 | pass | proof/bosl2/output.txt |
| ☑ | 6. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 7. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 8. preview | bambu-studio-ai · preview | pass | proof/preview/output.txt |
| ☐ | 9. look | impeccable and taste, read by hand | **missing** |  |
| ☐ | 10. check-design | check_all.py | fail: with no failed line, 1 | proof/check-design/output.txt |
| ☐ | 11. orca | OrcaSlicer · text-to-cad print3d | fail: error_string": "The selected printer is not compatible with the process preset in the 3mf. | proof/orca/output.txt |
| ☐ | 12. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| Kromacut | the picture has shading, not flat colours | pass |
| text-to-cad · cad | you need a STEP file | not needed or not run |
| print3d-blender-x2d · likeness | it must match a logo exactly | not needed or not run |
| fit_check.py | it comes in parts | not needed or not run |
| BumpMesh | a textured background | not needed or not run |
