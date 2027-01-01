# v4: minimal mount (print this one)

No cover. The jet floats 0.9 mm above the cup, held by one slim strap that runs across the cup face and
wraps over its front and back edges. The strap touches 12% of the cup face; the rest of the aluminium shows.
Two parts per cup: the strap (2 g) and the jet (14 g). v1, v2 and v3 stay in their folders.

**A2L Combo plates, including a no-paint silver and black version, are in `a2l/`.** The plate below is the X2D one.

## Parts
| Part | Size | Prints | Supports |
|---|---|---|---|
| Strap | 10 mm wide, 1.4 mm over the face, 1.2 mm clips wrapping 14 mm down each side | On its side, 11 min, 2.2 g | None |
| Jet (left / right) | 90 x 110 x 9.5 mm | On its belly, 46 min, 14.4 g | None |

`AirPodsMax_v4_all_parts_X2D_plate.3mf` has both jets and both straps on one plate: 33 g, about 1 h 55 min
in PrusaSlicer (Bambu Studio will be faster). The jet's belly has a 0.5 mm channel that drops over the
strap, so it lines up on its own. Glue it there with 5-minute epoxy (stronger than CA here).

## How it attaches
The strap's clips bend along the printed layers because it prints on its side, so they can grip firmer than
v3's without cracking. Each clip has a small bead 1.6 mm from its tip that presses 0.3 mm into the cup side.
Nothing covers the top or bottom of the cup, so the Digital Crown, the button and the port are clear.
The strap is also your fit test: print one (11 minutes) and push it on before printing the jets. Too tight
or too loose: change `GRIP` at the top of `src/build_v4.py` in 0.05 mm steps.

Look: chrome jet with the strap in chrome too, or print the strap in black or grey PLA to match your
cups so the jet looks like it's floating.

## Build and stress results
| Check | Result |
|---|---|
| Slicer build, every part (PrusaSlicer 2.7.2, X2D profile, 0.12 mm) | Pass, 0 warnings, 0 support |
| Watertight, one body per part, all four parts fit one 256 x 256 plate | Pass |
| Clip bending when pushed on, PLA | Pass: 15.9 MPa vs 45 MPa, safety 2.8 |
| Clip bending, PETG | Pass: safety 4.7 |
| Glue joint, 20 N knock on the tail tip, epoxy or CA | Pass: safety 2.4 (using 3 MPa for CA) |
| Stays put in normal wear (jet weight, head movement) | Pass: friction holds over 10 times the load |
| Hard 20 N knock on the tail | The strap slides around the cup before anything breaks. A strip of thin silicone tape under the strap stops that. |

Not checked: drops onto a hard floor, heat creep in a hot car.

## Rebuild
`cd src && /opt/3d/venv/bin/python build_v4.py && /opt/3d/venv/bin/python stress_v4.py && /opt/3d/venv/bin/python plate_v4.py`
Cup size comes from `../src/params.json`. Chrome steps: `../README.md`.
