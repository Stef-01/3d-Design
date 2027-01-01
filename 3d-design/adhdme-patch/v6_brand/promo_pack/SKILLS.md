# Skills run on ADHDme promo pack and dog badge

Route: Badge, sign or flat logo
**READY TO PRINT THE TEST PIECE, 1 skipped with a reason**


| | Step | Skill | Result | Proof |
|---|---|---|---|---|
| ☑ | 1. brief | our brief | pass: Claude: all seven written at the top of v6_brand/README.md; live site opened Dec 28 | ../README.md |
| ☑ | 2. find | bambu-studio-ai · search | pass: Claude: bambu-studio-ai search can't reach MakerWorld or Printables from here (blocked). A web search listed MakerWorld multicolour badge models, but none could be opened or checked; none found that I could vouch for. The Dec 23 patch research (real patch shapes) still stands |  |
| ☑ | 3. picture | flat pictures | pass: Stefan: picked custard and lilac for all badges and the squircle for the dog badge on Dec 28; spool picks still with him | 3_dog_squircles_custard.png |
| ☑ | 4. match-colour | match_colour.py | pass | proof/match-colour/output.txt |
| ☑ | 5. bosl2 | openscad-bosl2 | pass | proof/bosl2/output.txt |
| ☑ | 6. check-cad | mesh-repair · check-cad | pass | proof/check-cad/output.txt |
| ☑ | 7. analyze | bambu-studio-ai · analyze | pass | proof/analyze/output.txt |
| ☑ | 8. preview | bambu-studio-ai · preview | pass | proof/preview/output.txt |
| ☑ | 9. look | impeccable and taste, read by hand | pass: Claude: one subject per badge, logo centred by box and nudged by weight on stacked logos, even rims, nothing else on the face; impeccable and taste read by hand | 5_promo_pack_plates.png |
| ☑ | 10. check-design | check_all.py | pass | proof/check-design/output.txt |
| ☑ | 11. orca | OrcaSlicer · text-to-cad print3d | pass: +2% hours against Bambu Studio | proof/orca/output.txt |
| ☐ | 12. test-piece | test print | **missing** |  |

| Second opinion or fallback | Use it when | Result |
|---|---|---|
| Kromacut | the picture has shading, not flat colours | skipped: the live logo is flat colours, no shading: likeness on the logo.svg covers what kromacut would check |
| text-to-cad · cad | you need a STEP file | not needed or not run |
| print3d-blender-x2d · likeness | it must match a logo exactly | pass |
| fit_check.py | it comes in parts | not needed or not run |
| BumpMesh | a textured background | not needed or not run |

Skipped, with the reason:
- kromacut: the live logo is flat colours, no shading: likeness on the logo.svg covers what kromacut would check
