# v4 for the Bambu Lab A2L Combo

Same v4 design (jet on a slim strap), laid out for the A2L: 330 x 320 x 325 mm bed, one 0.4 mm nozzle,
AMS Lite for colour. The X2D files one folder up are unchanged.

## Plates (open in Bambu Studio; your own A2L presets apply)
| File | What | Colours | Est. time / grams |
|---|---|---|---|
| `AirPodsMax_v4_A2L_fit_test_one_strap.3mf` | One strap. Print this first and push it on a cup. | 1 | 11 min / 2 g |
| `AirPodsMax_v4_A2L_plate1_paint_version_jets_and_straps_1colour.3mf` | Chrome-paint version: both jets and both straps | 1 | 1 h 55 min / 33 g |
| `AirPodsMax_v4_A2L_plate2_nopaint_jets_silver_dark_canopy_2colour.3mf` | No-paint version: silver silk jets with a flush black canopy | 2 (slot 1 silver silk, slot 2 black) | 1 h 56 min / 49 g at 0.20 mm |
| `AirPodsMax_v4_A2L_plate3_nopaint_straps_black.3mf` | Straps in black, on their own plate so nothing purges | 1 | 22 min / 4.5 g |

No part needs supports.

## Print this one file (Dec 28)
`airpods-max-stealth/print_file/AirPods_Max_jet_A2L.3mf`, four plates: 1 strap fit set (24 min, print first), then either 3 jets and straps to paint (2 h 28), or 2 silver jets with black canopy (2 h 05) and 4 black straps (17 min). It holds the fit set and the three copies below, at the finer plate's gentler acceleration.

## The separate copies it was made from
The files above hold shapes only. The copies in `../a2l_ready/` have the A2L, the filament and the layer height saved inside, and pass every script check with no Bambu Studio warning. Times are Bambu Studio's own. **Print the strap fit set first:** `../../v5_strap_fit_set/`, 22 min, three grips to choose from.

| File | Settings saved | Time | Grams |
|---|---|---|---|
| `AirPodsMax_A2L_plate1_paint_version_0.12mm.3mf` | 0.12 mm High Quality, Bambu PLA Basic | 2 h 30 min | 33 g |
| `AirPodsMax_A2L_plate2_silver_jets_black_canopy.3mf` | 0.20 mm, slot 1 PLA Silk silver, slot 2 PLA Basic black | 2 h 01 min | 45 g |
| `AirPodsMax_A2L_plate3_straps_black.3mf` | 0.20 mm, Bambu PLA Basic | 15 min | 4 g |

## One colour vs two colours (both jets)
| Layer height | One colour | Two colours (dark canopy) | Cost of the canopy |
|---|---|---|---|
| 0.12 mm | 1 h 33 min, 28.9 g | 2 h 34 min, 50.7 g, 40 swaps | +1 h, +21.8 g mostly purge |
| 0.20 mm | 1 h 21 min, 34.7 g | 1 h 56 min, 49.4 g, 26 swaps | +35 min, +14.7 g mostly purge |

The canopy sits on sloped facets that span 5 mm of height, so every layer in that band needs a swap.
For the no-paint version, 0.20 mm is the better trade. Turning on "flush into object infill" in Bambu Studio
puts some of the purge inside the jet instead of the purge tower. If you'd rather have no swaps at all, print
the jets in one colour and fill the canopy with a black paint pen.

The paint version stays one colour: chrome paint covers everything, so extra colours are wasted.

## Where the numbers come from
PrusaSlicer 2.7.2, because Bambu Studio can't run on this cloud machine, with a profile set to the A2L's bed
and Bambu's published 10 m/s² acceleration. Purge volumes are my assumption (silver to black 200 mm³, black to
silver 520 mm³). Times are estimates and leave out the AMS Lite's own unload and load time per swap, so the
two-colour plates will take longer on the real printer. Bambu Studio will give the real numbers.
Raw data: `../src/a2l_slice_report.json`.
