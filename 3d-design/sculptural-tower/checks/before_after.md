# Before and after, sliced in Bambu Studio 2.9.2.65

## v4 against v5 (Dec 26, evening)

All nine plates sliced from the project file with its own settings. No warning on any plate in v5. Slicer estimates, not print results.

| Plate | Hours v4 | v5 | Grams v4 | v5 |
|---|---|---|---|---|
| Test piece | 4.6 | 4.2 | 172 | 161 |
| Tank with the name | 23.5 | 19.8 | 1246 | 1172 |
| Lid, hatch and shower | 7.8 | 7.7 | 402 | 402 |
| Plant level, each of 4 | 13.4 | 10.6 | 375 | 345 |
| Crown and caps | 16.4 | 12.1 | 440 | 423 |
| Baskets, 12 | 9.0 | 8.9 | 244 | 244 |
| **All plates, without the test piece** | **110** | **90.8** | **3,833** | **3,621** |

Minutes by feature, v5:

- Test piece: Outer wall 79  Inner wall 46  Sparse infill 37  Travel 30  Internal solid infill 27  Bridge 10  Top surface 9  Custom 7  Bottom surface 7  Brim 6
- Tank with the name: Inner wall 356  Outer wall 345  Internal solid infill 252  Sparse infill 80  Travel 62  Bottom surface 35  Top surface 35  Bridge 19  Custom 7  Brim 4
- Lid, hatch and shower: Inner wall 95  Internal solid infill 95  Bridge 64  Outer wall 60  Sparse infill 41  Top surface 36  Bottom surface 36  Travel 27  Custom 7  Brim 4
- Plant level, each of 4: Outer wall 244  Inner wall 177  Travel 82  Sparse infill 81  Internal solid infill 32  Bridge 11  Custom 7  Top surface 5  Brim 2  Bottom surface 1
- Crown and caps: Outer wall 288  Inner wall 254  Travel 55  Internal solid infill 45  Sparse infill 42  Bridge 21  Bottom surface 12  Top surface 8  Custom 7  Brim 3
- Baskets, 12: Outer wall 240  Travel 111  Internal solid infill 82  Top surface 29  Bridge 23  Sparse infill 21  Bottom surface 18  Custom 7  Brim 4  Gap infill 1

### Tried for v5

Plant level, one change at a time (v4 = 13.36 h):

| Change | Hours | Kept? |
|---|---|---|
| Middle line 0.5 mm instead of 0.65 | 12.04 | step on the way |
| Middle line 0.45 mm, and no switching between line counts (`wall_transition_filter_deviation` 50%) | 11.56 | step on the way |
| The same at 100%, with 0.28 mm layers | 10.59 | **yes**, after shaving a 0.4 mm burr that set off "floating regions" |
| One wide middle line, 0.65 or 0.8 mm, 0.28 mm layers | 12.17 / 11.02 | no, still breaks or uses 50 g more |
| Classic walls, 4 x 0.465 mm | 12.0 to 14.4 | no, leaves slivers of gap fill |
| Pocket undersides at 90 mm/s instead of 50 | 12.91 (at v4 settings) | no, 0.4 h isn't worth rougher undersides |
| Faster short moves, nearest seam | 13.23 / 13.11 | no, almost nothing |
| Arc moves (G2/G3) on top of the kept settings | 10.43 | no, 0.2 h; left at Bambu's default |

Tank (v4 = 23.45 h): four wide lines and part-filled floor 21.29 h (bridging over the fill eats the gain); four wide lines and a 2.44 mm solid floor 21.07 h; the same with stipple points 2 mm apart 19.8 h (**kept**); no stipple 19.1 h.
Lid with one top layer fewer: 0.1 h, not kept.

## Earlier the same day: Dec 24 file against v4

Printer Bambu Lab A2L 0.4 nozzle, Bambu PETG HF, Bambu's own presets. Before = the Dec 24 project, after = v4, all nine plates sliced on Dec 26, evening. Slicer estimates, not print results.

| Plate | Hours before | after | Grams before | after | Warning before | after |
|---|---|---|---|---|---|---|
| Test piece | 4.5 | 4.6 | 141 | 172 | none | none |
| Tank with the name | 30.6 | 23.5 | 1403 | 1246 | none | none |
| Lid, hatch and shower | 8.9 | 7.8 | 428 | 402 | none | none |
| Plant level, each of 4 | 19.0 | 13.4 | 353 | 375 | tier has floating cantilever | none |
| Crown and caps | 20.8 | 16.4 | 429 | 440 | none | none |
| Baskets, 12 | 10.3 | 9.0 | 306 | 244 | basket has floating regions | none |
| **All plates, without the test piece** | **147** | **110** | **3,977** | **3,833** | | |

Minutes by feature, after:

- Test piece: Outer wall 82, Inner wall 62, Sparse infill 39, Travel 33, Internal solid infill 19, Bridge 12, Top surface 9, Bottom surface 7, Brim 7, Custom 7
- Tank with the name: Inner wall 458, Outer wall 384, Internal solid infill 320, Sparse infill 75, Travel 70, Top surface 36, Bottom surface 35, Bridge 19, Custom 7
- Lid, hatch and shower: Inner wall 95, Internal solid infill 95, Bridge 64, Outer wall 60, Sparse infill 41, Bottom surface 36, Top surface 36, Travel 27, Custom 7
- Plant level, each of 4: Outer wall 258, Inner wall 217, Travel 184, Sparse infill 80, Internal solid infill 21, Bridge 12, Custom 7
- Crown and caps: Outer wall 317, Inner wall 282, Travel 244, Internal solid infill 46, Sparse infill 44, Bridge 21, Bottom surface 12, Top surface 8, Custom 7
- Baskets, 12: Outer wall 240, Travel 111, Internal solid infill 82, Top surface 29, Bridge 23, Sparse infill 21, Bottom surface 18, Custom 7

OrcaSlicer 2.5.4 with the same presets: tank 21.6 h and 1,247 g, plant level 12.5 h and 385 g. So the two agree within 8% on time and 3% on weight.

The name in black instead of white: tank 29.2 h and 1,336 g, 228 colour changes (+5.7 h, +89 g).

Tried on the plant level and turned down: lightning fill 11.9 h (leaves the joints hollow), 0.28 mm layers 12.2 h (brings back a floating warning), fewer retractions 12.9 h (more risk of PETG strings).
