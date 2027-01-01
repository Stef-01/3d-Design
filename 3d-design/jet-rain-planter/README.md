# Jet rain planter v2

Two printer versions of the same v2 design: **Bambu Lab A2L Combo** (your target now, see the A2L section first) and X2D (kept).

A faceted jet flies over a planter on a tapering, twisting stone stream. Lift the canopy, pour water into the cockpit, and it runs down three hidden bores and comes out of the stream's underside at three heights onto the plant. v1 is kept unchanged in `v1/`.


## Bambu Lab A2L Combo (one nozzle + AMS Lite)
Bed 330 x 320 x 325 mm, no excluded areas, one 0.4 mm nozzle, from Bambu Studio's own A2L profile. With one nozzle, every colour change unloads, reloads and purges, so v2 for the A2L puts **one colour per part** instead of painting colour inside a part.

| Plate | File | Colours | Time | Grams (incl. purge) | Swaps |
|---|---|---|---|---|---|
| 1 | `JetRain_v2_A2L_plate1_planter_and_tray.3mf` | stone PETG | 7 h 44 min | 330 g | 0 |
| 2 | `JetRain_v2_A2L_plate2_jet_and_canopy_by_object.3mf` | blue canopy first, then charcoal jet (print by object) | 1 h 47 min | 67 g (0.3 g purge) | 1 |
| Kit | `JetRain_v2_A2L_test_kit.3mf` | any PETG | 2 h 14 min | 60 g | 0 |
| **Planter total** | | | **9 h 31 min** | **397 g** | **1** |

**Print this one file (Dec 28): `print_file/Jet_rain_planter_A2L.3mf`.** Three plates: 1 test kit (1 h 56, 58 g, print first), 2 planter and drip tray (7 h 56, 305 g), 3 canopy then jet (2 h 10, 65 g). It holds the same plates as the three copies below, and passes every script check.

**The separate copies it was made from.** The files above hold shapes only, so Bambu Studio would open them with 2 walls. The copies in `a2l_ready/` have the A2L, Bambu PETG HF and the settings saved inside. All three pass every script check, with no Bambu Studio warning. Times are Bambu Studio's own.

| Plate | File | Settings saved | Time | Grams |
|---|---|---|---|---|
| Kit, first | `a2l_ready/JetRain_A2L_test_kit_3walls.3mf` | 0.20 mm, 3 walls | 1 h 56 min | 58 g |
| 1 | `a2l_ready/JetRain_A2L_plate1_planter_and_tray_3walls.3mf` | 0.20 mm, 3 walls | 7 h 56 min | 305 g |
| 2 | `a2l_ready/JetRain_A2L_plate2_jet_and_canopy_by_object.3mf` | 0.20 mm, one object at a time. Slot 2 blue, slot 3 charcoal | 2 h 10 min | 65 g |

What the alternatives cost on the A2L (same model):
- Blue droplet inlays in the planter like the X2D version: 558 colour swaps, 15 h 52 min for plate 1 (+8 h) and 550 g (+220 g of purge). Not worth it, so the A2L planter has the same droplets debossed 0.8 mm into the stream in one colour; they read by shadow.
- Plate 2 printed by layer (Bambu's default) instead of by object: 62 swaps, 2 h 44 min, 30 g purge. The 3MF asks for print by object; check Plate settings > Print sequence = By object after opening.
- Everything in one colour: 9 h 30 min, 397 g, so the canopy accent costs about a minute.
- The bigger bed takes the planter and tray together, so the A2L needs 2 plates instead of 3.

Print by object rules on the A2L (from its profile): anything printed before the last object must stay under 25 mm (the gantry rod) and 73 mm away from the next object (the toolhead). The canopy (6 mm) sits 74 mm from the jet.

Moving bed check (the A2L's bed moves front to back): at its 8,000 mm/s2 Y acceleration the 284 g planter (centre of mass 87 mm up) sees an edge peel load of about 0.6 N, while 12,500 mm2 of PETG on textured PEI holds far more. The stream sways under 0.002 mm, much less than a layer. Kit C gets a 6 mm brim because its base is small.

Planter and tray are sliced with 3 walls (they hold water); the rest uses Bambu's A2L 0.20 mm Standard (2 walls, 15% grid). Profile: `src/a2l_petg.ini`. Purge and swap times follow Bambu Studio's own formulas (`src/a2l.py`). All times are PrusaSlicer estimates, not Bambu Studio's; full numbers in `tests/a2l_report.json`.


## What changed from v1, and why
| v1 problem (found by stress testing) | v2 fix |
|---|---|
| The column leaned so far over the planter that its weight sat 26 mm past its pin joint. Without glue it would tip into the planter. | Box and stream are one print (241 mm tall, fits the X2D's 261 mm). No joint left to fail. |
| The jet's weight sat 23 mm past the edge of the column top. Pins only locate it, so it would tip tail-down. | One hidden M3 x 16 screw, dropped in through the cockpit under the canopy cap, into a pilot hole in the stream top. |
| The funnel had a flat floor that held a film of water. | Cone funnel that ends in the bores; the screw pocket drains into the centre bore. Trap test: 0.0 ml. |
| Raised droplets, hex panels, intake slots, raised canopy frame: busy. | Flush two-colour droplet inlays in four lanes that twist with the stream; one canopy, one low fan disc; tapered stream (32 to 25.6 mm radius); 45 degree lifted base chamfer; blended stream foot. |

## X2D files (two nozzles, kept)
| Plate | File | Filaments | PrusaSlicer build (0.2 mm, 15% gyroid, PETG) |
|---|---|---|---|
| 1 | `JetRain_v2_plate1_planter.3mf` | slot 1 stone grey PETG, slot 2 translucent blue PETG (droplet inlays) | 279 g, 8 h 03 min plus nozzle swaps for the inlays |
| 2 | `JetRain_v2_plate2_jet_and_canopy.3mf` | slot 3 charcoal PETG (jet), slot 2 blue (canopy) | 66 g + 2 g, 2 h 21 min |
| 3 | `JetRain_v2_plate3_drip_tray.3mf` | slot 1 stone grey PETG | 46 g, 1 h 12 min |
| Kit | `JetRain_v2_test_kit.3mf` | any PETG | 62 g, about 2 h 45 min |

Total for the planter: about 395 g and 11 h 35 min. STLs are in `stl/` and `test-kit/`. Hardware: one M3 x 16 socket-head screw.

Single colour: set slot 2 to the same filament as slot 1. The inlays are flush, so in one colour the droplets disappear and the stream is plain.

## Print the test kit first
- **Kit A + B (pin and screw fit):** kit A has the stream-top pins and the M3 pilot hole. Kit B has three socket plates, marked with notches: 1 notch = 0.15 mm, 2 = 0.20 mm (what the planter uses), 3 = 0.25 mm. If 2 notches is too tight or too loose, change `pin_gap` in `src/build.py` to the one that fits and rebuild.
- **Kit C (drip section):** the real middle 50 mm of the stream with all three outlets and a 10 ml cup on top. Pour water in and watch it come out at three heights. It prints upright with a 6 mm brim.

## Assembly
1. Put the planter in the drip tray.
2. Seat the jet on the stream top (two pins, different sizes, one way only).
3. Lift off the canopy cap, drop the M3 x 16 screw into the pocket and screw it into the stream. Snug, not tight.
4. Put the canopy cap back. Plant, then water through the cockpit.

## Test results (src/check.py, tests/test_report.json)
All 17 checks pass. In short:
- Meshes watertight, one body each; no parts overlap when assembled; every part fits the X2D bed.
- Slicer: every plate sliced in PrusaSlicer with supports off, no warnings, no empty layers. Bambu Studio and OrcaSlicer could not be installed here (their downloads are blocked from this cloud machine), so slice in Bambu Studio for exact times.
- Walls: 1st percentile thickness 3.2 mm planter, 1.3 mm jet (its knife-edge wingtips), 1.9 mm tray.
- Water: one connected path, no trapped water, every bore keeps its full 12.6 mm2 cross-section. Outlets at 55, 74 and 93 mm above the rim; each drop falls straight to the soil, 11 to 13 mm in from the wall. The cockpit holds about 3 ml at a time; By my estimate (not measured), 10 ml drains in a second or two as three thin streams, then a few drips; kit C shows the real behaviour. It is a quick shower, not a slow drizzle.
- Stability (tips about its own base): empty 20.6 degrees, planted with a 10 cm pot about 37 degrees. Empty, a 0.6 N sideways push at jet height can tip it; planted, it takes 2.1 N. Add a layer of gravel under the pot for more.
- Jet joint: the screw needs 27 N to hold even with 5 N pressing on the tail; an M3 in PETG holds about 700 N (hand calc).
- Stream strength: worst bending stress 0.12 MPa under the jet plus a 5 N knock, about 125 times below PETG's layer strength (hand calc, beam theory).

## Rebuild
```
export PATH=/opt/3d/bin:/opt/3d/venv/bin:$PATH
cd src && python build.py && python test_kit.py && bash slice.sh && python check.py && python a2l.py && python package.py
/opt/3d/blender-venv/bin/python render.py hero2 detail section top parts front
```

## Renders
`render_overview_v2.png` (A2L hero, A2L drip detail, water-path cutaway, top), `render_hero_A2L.png`, `render_detail_A2L.png`, `render_hero_X2D.png`, `render_detail_X2D.png`, `render_section.png`, `render_top.png`, `render_front.png`, `render_parts.png`. The plant and falling drops are illustrations.
