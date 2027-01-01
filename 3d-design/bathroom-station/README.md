# Bathroom pair: teeth unit and shaving unit (Bambu Lab A2L)
Dec 28 2026. **Nothing has been printed, so nothing here is proven yet.** The current design is in `dune/`. Everything else here (the version with names, box version, One line, Tide) is older and not to be printed.
**No labels, on Stefan's word (Dec 28, 11:10pm).** The file with names is in `earlier/v6_dune_with_names`, marked REPLACED. **Plate 1 did not change:** all 20 parts, their places and settings are the same, so a plate 1 started from the older file is good.

| | Teeth | Shaving |
|---|---|---|
| Holds, left to right | 2 brushes, floss, toothpaste with its key, mouthwash | hand soap, gel can, clippers in front of comb and straight razor, Mach3 |
| Size | 24.3 x 11 cm, 14.8 high | 31.2 x 11 cm, 19.3 high |

## The brief
Printer A2L Combo, 0.4 nozzle. Use: open counter, wet hands, two pumps. Form: one smooth, ribbed, dune-like body each. Colours: white units, dark brown parts, no labels. Filament: Bambu PETG Basic White (slot 1), Dark Brown (slot 2).

## Print: `dune/print_file/Bathroom_station_A2L.3mf`, two plates
| Plate | Time | Weight |
|---|---|---|
| 1 Fit test first, with the brown parts | 6.0 h | 204 g brown |
| 2 Both units | 26.1 h | 691 g, all white, no colour changes. With names it was 28.6 h, 727 g and 78 colour changes |

**Stop after plate 1.** It holds the toothpaste key, the razor peak, the comb slot with its two springs, rings for bottle, can, tube cap and straight razor, and the finished soles, mats and plugs. Try the real things before plate 2.
Compared before choosing: 0.2 mm layers with 3 walls took 37.6 h and 850 g; 0.24 mm with 2 walls is the one used; 0.28 mm saved 2 h more but steps show on the slopes. Teeth unit upright 11.9 h and 292 g, on its back 19.1 h and 390 g with supports.

## Buy
3 neodymium discs 10 x 3 mm; one thin 8 mm steel disc, stick-on (for the razor handle, if it isn't magnetic); about 1.1 kg dry sand; neutral cure silicone; 8 stick-on silicone feet.

## Put together
1. Push a magnet up each of the two round holes under the clippers' dish and one into the hole behind the razor peak, with a drop of glue, then the plug behind it.
2. Turn the unit upside down on a towel, fill every room with dry sand to 2 mm below the edge (about 500 g teeth, 600 g shaving).
3. Silicone all round, press the brown sole on (its two pegs find their rooms). Leave a day. Stick a foot near each corner, as far out as the sole allows.
4. Drop in the mats. Slide one comb spring to each end of the comb slot.

## The toothpaste key
Hook the flat end of the tube through the slit and turn the pebble. Leave it on the tube, tube cap down in its seat. New tube: the key lives on the dune, its stem goes right through to the back so it can be rinsed.
- A slider pushed down the standing tube was tried in the simulation and dropped: it folds the empty tail instead of sliding.
- Drawn along a tube held by its tail, two bars 1.5 mm apart need about 10 to 19 N (30 N for a stiff tube).
- With the tail wound up and the key on top, a firm knock (0.8 m/s) moves the cap 0.1 to 2.2 mm at 85, 50 and 30% of the tube left.
- NOT tested: whether the wound tail creeps back, how much paste is left. The last third of the tube is easier in the hand, because the key then reaches the walls of the seat.

## Tested on the drawing (`dune/checks`)
- Ribs 1.1 mm deep, 4.8 mm apart, now down to the foot. They stop at the seats, the rims, the razor peak and the wall behind the clippers, which gets wet and stays smooth to wipe. Thinnest wall round the sand 1.4 mm, at the foot.
- Mach3: must be lifted 6.5 mm before it can come forward, without any magnet.
- Comb: 2.5 to 5.5 mm thick held with 0.1 to 0.9 N, strain under 0.4%.
- Seats printed 0.15 mm tight still take 49 to 55 mm cans, three combs, the straight razor and the Mach3.
- Tipping, sand in, everything nearly empty, pump pressed 25 N 10 degrees off: teeth 1.5x back, 1.9x forward; shaving 1.6x and 2.1x. Without sand 1.3x: fill both.
- Print checks: ONE FILE: READY, check_design 7 of 7 on both plates, OrcaSlicer pass.
Assumed: round 62 mm bottles, the floss box (56 x 17 x 55), the Mach3's thickness (12), a stick-on steel disc.

GPTHero and impeccable's checker: not run.
Rebuild: `GRID=.7 python t1.py teeth; GRID=.7 python t1.py shave; python tests.py; python one_file.py OUT.3mf` in dune/src (make a folder `out` beside it).
