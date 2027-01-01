# Real A2L slices, Dec 26 2026

16 current plates sliced by Bambu Studio 2.9.2.65 on Claude's cloud computer with `check_design.py`. Nothing was printed, and no design file was changed.
A file that carries settings was sliced with them (Doberman, Biscoff, crown). A file with shapes only got the plain 0.20 mm A2L preset, PETG for the planter and PLA for the rest. The Biscoff and Doberman files were sliced from temporary copies with the wrong printer name corrected.

| Plate | Time | Weight | Colour changes | Wasted on colour | In one colour | Old PrusaSlicer time (off by) | Old weight off by | Checker |
|---|---|---|---|---|---|---|---|---|
| ADHDme_capsule_patch_A2L | 22 min | 7 g | 5 | 1.9 g | 14 min / 5 g | 18 min (-16%) | +23% | all automatic lines pass |
| ADHDme_round_patch_A2L | 26 min | 11 g | 5 | 1.9 g | 19 min / 10 g | 24 min (-9%) | +15% | all automatic lines pass |
| ADHDme_set_3round_3capsule_A2L | 1 h 14 | 46 g | 5 | 1.9 g | 1 h 07 / 44 g | 1 h 20 (+7%) | +6% | all automatic lines pass |
| JetRain_v2_A2L_plate1_planter_and_tray | 7 h 21 | 259 g | 0 | 0.0 g | same | 8 h 12 (+11%) | +7% | all automatic lines pass |
| JetRain_v2_A2L_plate2_jet_and_canopy_by_object | 2 h 09 | 65 g | 1 | 0.2 g | 2 h 08 / 65 g | 3 h 02 (+41%) | +17% | all automatic lines pass |
| JetRain_v2_A2L_test_kit | 1 h 49 | 51 g | 0 | 0.0 g | same | 2 h 19 (+28%) | +7% | all automatic lines pass |
| AirPodsMax_v4_A2L_fit_test_one_strap | 13 min | 2 g | 0 | 0.0 g | same | 6 min (-56%) | +6% | all automatic lines pass |
| AirPodsMax_v4_A2L_plate1_paint_version_jets_and_straps_1colour | 1 h 28 | 38 g | 0 | 0.0 g | same | 1 h 24 (-5%) | -3% | all automatic lines pass |
| AirPodsMax_v4_A2L_plate2_nopaint_jets_silver_dark_canopy_2colour | 1 h 50 | 42 g | 24 | 9.5 g | 1 h 16 / 34 g | 1 h 49 (-1%) | +6% | all automatic lines pass |
| AirPodsMax_v4_A2L_plate3_nopaint_straps_black | 15 min | 4 g | 0 | 0.0 g | same | 11 min (-28%) | +6% | all automatic lines pass |
| Doberman_Biscoff_A2L_92pct_onecolour | 11 h 40 | 193 g | 0 | 0.0 g | same | 7 h 19 (-37%) | -26% | line 9 fails |
| 0_test_piece | 59 min | 18 g | 11 | 4.7 g | 39 min / 14 g | 46 min (-21%) | -7% | line 9 fails |
| 1_full_plate | 6 h 07 | 198 g | 28 | 6.0 g | 5 h 37 / 195 g | 6 h 31 (+7%) | +7% | line 9 fails |
| 2_bone_tag_only | 37 min | 13 g | 4 | 2.7 g | 27 min / 11 g | 29 min (-21%) | -9% | line 9 fails |
| 3_paw_tag_only | 47 min | 16 g | 8 | 3.7 g | 32 min / 12 g | 35 min (-25%) | -20% | line 9 fails |
| 4_crown_and_cap | 16 h 23 | 440 g | 0 | 0.0 g | same | 15 h 13 (-7%) | -1% | all automatic lines pass |

## Second opinion from OrcaSlicer 2.5.4
| Plate | Bambu Studio | OrcaSlicer |
|---|---|---|
| Doberman, one colour | 11 h 40, 193 g | 12 h 49, 195 g |
| Biscoff full plate | 6 h 07, 198 g | 5 h 53, 200 g |

## What to know
- **Doberman, one colour: 11 h 40 and 193 g.** Its notes say 9 h 54 and 202 g. The old checker figure (7 h 19) was low partly because it ignored the file's own 4 walls and 30% infill.
- Bambu Studio warns that one overhang on the Doberman could not get support. I went through its toolpath layer by layer and found no patch over about 1 mm wide printing in mid air. Still worth a look in the preview.
- **Planter plate 2 (jet and canopy): 2 h 09, 65 g and one colour change**, because its plate asks for one object at a time. Printed by layer it takes 3 h and wastes 12 g on 32 changes, so check that Print sequence says "By object" when it opens.
- Line 9 fails on the four Biscoff files and the Doberman. They still name the Bambu Lab A1, as reported.
- The crown came out at the same 16.4 h and 440 g that the tower's own notes give, so the two setups agree.
