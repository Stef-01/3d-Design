# Skills run on Doberman

Route: Figure or animal
**NOT READY: brief missing, find missing, picture missing, analyze failed, look missing, check-design failed, orca failed, test-piece missing, colorize failed**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☐ | 1. brief | our brief | **missing** |  |
| ☐ | 2. find | bambu-studio-ai · search | **missing** |  |
| ☐ | 3. picture | flat pictures | **missing** |  |
| ☑ | 4. match-colour | match_colour.py | pass | proof/match-colour/output.txt |
| ☑ | 5. blender-core | blender-core | pass | proof/blender-core/output.txt |
| ☑ | 6. sculpting | blender-sculpting | pass | proof/sculpting/output.txt |
| ☑ | 7. retopology | blender-retopology-uv | pass | proof/retopology/output.txt |
| ☑ | 8. likeness | print3d-blender-x2d · likeness | pass | proof/likeness/output.txt |
| ☑ | 9. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 10. asset-qa | blender-asset-qa | pass | proof/asset-qa/output.txt |
| ☐ | 11. analyze | bambu-studio-ai · analyze | fail: Score 5/10 | proof/analyze/output.txt |
| ☐ | 12. look | impeccable and taste, read by hand | **missing** |  |
| ☐ | 13. check-design | check_all.py | fail: with no failed line, 1 | proof/check-design/output.txt |
| ☐ | 14. orca | OrcaSlicer · text-to-cad print3d | fail: error_string": "The selected printer is not compatible with the process preset in the 3mf. | proof/orca/output.txt |
| ☐ | 15. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| mesh-repair · auto-repair | check-cad finds a fault | not needed or not run |
| fit_check.py | it comes in parts | not needed or not run |
| BumpMesh | fur, cloth or a rough base | not needed or not run |
| bambu-studio-ai · colorize | you have a coloured model | fail: exit 1 |
| text-to-cad · fea | a part of it carries weight | not needed or not run |
| blender-export-pipelines | it goes on a web page | pass |
