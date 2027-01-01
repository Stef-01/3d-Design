# Skills run on Doberman, the file Stefan uploaded

Route: Changing someone else's file
**NOT READY: brief missing, check-cad out of date, auto-repair out of date, detect out of date, analyze out of date, preview out of date, check-design missing, orca missing, test-piece missing, b123d-repair failed**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☐ | 1. brief | our brief | **missing** |  |
| ☐ | 2. check-cad | mesh-repair · check-cad | **out of date**, stl changed since | proof/check-cad/output.txt |
| ☐ | 3. auto-repair | mesh-repair · auto-repair | **out of date**, stl changed since | proof/auto-repair/output.txt |
| ☑ | 4. openscad | openscad | pass | proof/openscad/output.txt |
| ☐ | 5. detect | 3d-printing-bambu · detect_features | **out of date**, stl changed since | proof/detect/output.txt |
| ☐ | 6. analyze | bambu-studio-ai · analyze | **out of date**, stl changed since | proof/analyze/output.txt |
| ☐ | 7. preview | bambu-studio-ai · preview | **out of date**, stl changed since | proof/preview/output.txt |
| ☐ | 8. check-design | check_all.py | **missing** |  |
| ☑ | 9. project | 3d-printing-bambu · project_3mf | pass | proof/project/output.txt |
| ☐ | 10. orca | OrcaSlicer · text-to-cad print3d | **missing** |  |
| ☐ | 11. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| 3d-printing-bambu · smart_scale | it needs another size | pass |
| build123d-mcp · b123d-edit | you have STEP files | not needed or not run |
| build123d-mcp · b123d-repair | a STEP file fails | fail: gate: FAIL |
| print3d-blender-x2d · likeness | it must stay like the original | not needed or not run |
| blender-retopology-uv | the mesh is too heavy to edit | not needed or not run |
