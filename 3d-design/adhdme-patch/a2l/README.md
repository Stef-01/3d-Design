# ADHDme yellow patch for the Bambu Lab A2L Combo (AMS Lite)

Same sleek v3 design (squircle tile, rounded edge, website "A D H D / me." lockup), tuned for the A2L. The X2D files are kept in `../yellow/v3/` and `../`.

## What's different for the A2L
- The A2L has one nozzle, so every colour change means unloading, loading and purging (11 s unload + 12 s load in Bambu's A2L profile, plus the purge). So the relief is 0.4 mm (2 layers) instead of 0.6 mm: only **2 layers** carry colour changes, **3 changes in total** per plate (yellow to black, black to red, red to black). It never goes from black back to yellow, which is the most expensive purge.
- 80 x 58 x 1.6 mm (1.2 mm yellow backing + 0.4 mm lettering and dot).
- 3 colours, so it fits the AMS Lite's 4 slots with one spare.
- The 6-colour white version will not load on one AMS Lite (4 slots + 1 external spool = 5 at most). The 4-colour white version in `../` does fit.

## Files
- `ADHDme_patch_A2L.3mf` - one patch, centred on the A2L plate, parts on filament slots 1-3.
- `ADHDme_patch_A2L_plate_x15.3mf` - 15 patches on one plate (5 x 3, rotated, 6 mm apart), the back strip left free for the purge tower.
- `ADHDme_test_coupon_A2L.3mf` - 76 x 16 mm strip with "A D H D" and the dot at patch scale. Print first.
- `stl/`, `preview_A2L.png`, `build-reports/`, `src/` (profile, slicing and layout scripts).

## Cost per patch (estimates)
| | Time | Filament | Purge + tower | Per patch |
|---|---|---|---|---|
| 1 patch | ~21 min | 10.4 g | 2.8 g | 21 min, 10.4 g |
| 15-patch plate | ~2 h 53 min | 107.8 g | 2.8 g | **11.5 min, 7.2 g, 0.19 g purge** |
| Test coupon | ~14 min | 5.2 g | 2.8 g | - |
| v3 with 0.6 mm relief, for comparison | ~24 min | 11.2 g | 3.5 g | 3 swap layers instead of 2 |

The purge is the same for 1 or 15 patches because it is spent per colour-change layer, so a full plate cuts purge per patch from 2.8 g to under 0.2 g.

**Where these numbers come from:** PrusaSlicer 2.7 multi-material slices with settings copied from Bambu Studio's own A2L profiles (bed 330 x 320 x 325, "0.20mm Standard @BBL A2L" speeds and walls, "Bambu PLA Basic @BBL A2L 0.4 nozzle" 1.26 g/cm3, 11 s load / 12 s unload). Bambu Studio can't run on this machine. Purge per change is an assumption modelled on Bambu's colour-based flush defaults (150-600 mm3 depending on light-to-dark direction), and PrusaSlicer primes every filament once at the start, which Bambu doesn't, so the purge figures lean high. Bambu Studio will show the real numbers when you slice.

## Print
Load Sunflower Yellow, Black and Orange (Bambu PLA Basic) in AMS Lite slots 1-3, open the 3MF, choose "0.20mm Standard @BBL A2L". The A2L is open-frame and the bed moves front to back: keep the patches flat on a clean textured or smooth PEI plate; no brim needed at this size.
