# AirPods Max strap fit set: print this first

Three v4 straps that differ only in how hard they grip the cup. Print one plate, try all three on a cup, keep the one that fits.

**File:** `AirPods_strap_fit_set_A2L.3mf` (Bambu Lab A2L, 0.20 mm, any PLA). 22 min, 6 g, no supports, no Bambu Studio warning.

| Strap | Ribs on one clip | Each bead presses in |
|---|---|---|
| 1 | one | 0.15 mm, loose |
| 2 | two | 0.30 mm, the same as v4 |
| 3 | three | 0.45 mm, tight |

Tell Claude the number of ribs on the one that stays put without scraping. That strap can be used as it is, and the jets are glued to a pair of that size.

## The brief
Printer: A2L Combo. Use: worn on the cup, held only by the clips' bend. Size: 86 x 15 x 10 mm for an 83 mm cup, a size nobody has measured on the real headphones. Form: v4's strap, unchanged, plus ribs 0.5 mm high. Colour: any PLA. Reference: the v4 file.

## Results
- All 13 steps before the test print passed: `SKILLS.md`, with every command's output in `proof/`.
- Strap 3, the tightest: 15.8 MPa when it opens by its full 0.45 mm, 2.8x margin in PLA (text-to-cad fea). Our own check gives 2.5x.
- Built twice, in build123d and CadQuery: 1602.7 and 1603.0 mm3.
- OrcaSlicer agrees with Bambu Studio's time within 1%.
- Not checked: heat in a hot car, months of wear.

Rebuild: `bash src/build.sh`, then `python src/study.py` and `python src/plate.py`.
