# Skills run on Jet planter

Route: Planter or tower that holds water
**NOT READY: brief missing, find missing, picture missing, cad missing, b123d-modeling failed, dfm failed, fit failed, asset-qa missing, look missing, test-piece missing**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☐ | 1. brief | our brief | **missing** |  |
| ☐ | 2. find | bambu-studio-ai · search | **missing** |  |
| ☐ | 3. picture | flat pictures | **missing** |  |
| ☐ | 4. cad | text-to-cad · cad | **missing** |  |
| ☐ | 5. b123d-modeling | build123d-mcp · b123d-modeling | fail: gate: FAIL | proof/b123d-modeling/output.txt |
| ☐ | 6. dfm | text-to-cad · dfm | fail: no verdict in its output | proof/dfm/output.txt |
| ☑ | 7. detect | 3d-printing-bambu · detect_features | pass | proof/detect/output.txt |
| ☐ | 8. fit | fit_check.py | fail: FAIL | proof/fit/output.txt |
| ☑ | 9. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☐ | 10. asset-qa | blender-asset-qa | **missing** |  |
| ☑ | 11. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☐ | 12. look | impeccable and taste, read by hand | **missing** |  |
| ☑ | 13. check-design | check_all.py | pass | proof/check-design/output.txt |
| ☑ | 14. orca | OrcaSlicer · text-to-cad print3d | pass: -8% hours against Bambu Studio | proof/orca/output.txt |
| ☐ | 15. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| text-to-cad · fea | a full tank or a tall stack | not needed or not run |
| text-to-cad · interference | more than two parts | not needed or not run |
| blender-geometry-nodes | ribs or a repeated pattern | not needed or not run |
| BumpMesh | a stone or stipple finish | not needed or not run |
| blender-retopology-uv | over 300,000 faces | not needed or not run |
