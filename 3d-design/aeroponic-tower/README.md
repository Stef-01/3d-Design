# SmartFarm on a drain pipe, for the Bambu Lab A2L Combo

**Pick: a 100 mm PVC drain pipe with 24 printed pockets that hook into round holes.** No glue and no screws.
Nothing here has been printed, filled or grown in. It counts as proven only once it is printed and holds water. Results are marked as a **calculation**, a **simulation**, a **slicer estimate** or an **online claim**.

**Version 2, 28 December. Print only from `print_files/5_pipe_tower_v2/`.** Bambu Studio found spots on the version 1 pocket and drill guide with nothing under them, so both were reshaped. Version 1 is kept in `0_pipe_fit_test` and `4_pvc_slot_in`, each with a note.

![The pipe tower](renders/smartfarm_pipe.png)

The earlier versions, their files and their tests are all kept. See `README_earlier_versions.md`.

## Whose designs this is built on
| Part | Base | Evidence it works (online claims) |
|---|---|---|
| Pipe size, three pockets per level, 100 mm levels, 49 mm pot at 45 degrees | **John Tran**, "Vertical Garden Tower parts for 100mm PVC DWV pipe" | His photo shows grown lettuce on a 65 cm Bunnings pipe with 15 plants. 440 downloads, 1 posted make. Licence CC BY 4.0 |
| Shower and lid at the top | **blove**, "Modular Hydroponic Tower" (your zip) | About 24,000 downloads, 84 posted makes, one-month update video. Licence CC BY-NC 4.0 |

Popular is not the same as proven. John Tran's is the only slot-in pipe design I found with a photo of a grown crop. How long he ran it is not stated.

I also read a design that puts a thin pipe up the middle of the zip's tower (OhLordy, Printables 1270441). It has no posted makes and no crop photos, and the tower walls still have to be printed. So the pipe is the outside wall here.

**The pocket is redrawn, not his file.** His files are free and need no account, but this workspace could not receive them, so I worked from his published sizes and photos. To print his originals instead, download "Pot Holder 49mm at 45degree" from https://www.printables.com/model/406594-vertical-garden-tower-parts-for-100mm-pvc-dwv-pipe, cut 64 mm holes in the same places and use silicone as he did.

## What I changed, and why
| Original | Now | Why |
|---|---|---|
| Pocket sealed with silicone (Tran) | Hooks over the hole, drops 6 mm, seals on a soft ring, locked by a soft pin | You asked for parts that slot in, and his needed silicone to stop leaks |
| 64 mm holes (Tran) | 70 mm holes | Room for the hook. The part also fits holes from 69 to 72 mm in the fit check |
| Plain pocket floor (Tran) | Drain groove and four slotted hook prongs | My first version held water behind the hook in the simulation |
| Three twist lugs on the shower's neck (blove) | Trimmed off | The neck then drops straight into 100 mm pipe. Its 72 holes are untouched |
| Pipe in couplings on a siphon (Tran) | Pipe stands in a slotted foot on the tub's floor | You have a tub, not an aquaponics bed. The tub's lid then carries no weight |
| Pocket, version 1 | Neck side walls at least 1.3 mm where they meet the roof | They thinned to 0.3 mm, vanished in the slicer and started again in mid air at 28.9 mm |
| Drain under the pot, version 1 | One wide V in place of a narrow groove | The groove left a ridge that started in mid air at 64.5 mm. **This changes the water path a little:** the drain is wider and slightly deeper, and still slopes into the pipe |
| Drill guide, version 1 | The three upper bushes grow out of the sleeve at a slope | Their lower edge hung 7.6 mm out at 97.3 mm |
| Lid (blove) | Unchanged | It already fits |

![How a pocket slots in](renders/how_the_pocket_slots_in_v2.png)

![Cutaway](renders/smartfarm_pipe_cutaway_v2.png)

## Print this first
`print_files/5_pipe_tower_v2/00_FIT_TEST_PETG_print_first.3mf` (2 h 39, 65 g), then `00_FIT_TEST_TPU_print_first.3mf` (20 min, 5 g).

1. **Wall gauge:** slide it on the cut end of your pipe. The slots are 3.15, 3.55, 3.75 and 4.15 mm (one to four dots). If the 3.55 slot goes on, print the **thick** seals. If only the 4.15 slot goes on, print the **thin** ones.
2. **Shower neck sample:** it should drop into the pipe's end by hand.
3. **Pocket, seal and pin:** cut one 70 mm hole in an offcut, lay the seal on the hole, tip the pocket about 14 degrees, put the hooks in first, swing the bottom in, let it drop, push the pin in at the notch. Pull on it. Then tape the ends, pour water down the inside and look for drips for 10 minutes.
4. **Net cup and stopper:** both should sit flat in the pocket.

Do not cut the long pipe until this works.

## Then print these
The files are saved for the A2L with a 0.4 mm nozzle, 0.20 mm layers, 4 walls, no supports and Bambu PETG HF or TPU 95A HF. The pockets have an 8 mm brim because they stand on narrow ends. If your spool is a different PETG, pick it in Bambu Studio and the times will change.

| Plate | Times | Each | Grams each | Colour |
|---|---|---|---|---|
| 01 pockets (12) | 2 | 13 h 29 | 289 | leaf green |
| 02 shower, lid, foot, collar | 1 | 6 h 31 | 258 | light stone |
| 03 drill guide | 1 | 2 h 20 | 74 | any leftover |
| 04 seals and pins, thick (or thin) | 2 | 1 h 49 (1 h 31) | 39 (28) | TPU 95A |
| 05 optional: 24 net cups | 1 | 11 h 04 | 285 | light stone |

**Total: about 39.5 h and 1.0 kg with bought cups, or 50.5 h and 1.27 kg with printed ones**, plus 3 h and 70 g for the fit test. These are real slices in Bambu Studio 2.9.2 with its own A2L settings. No time has been checked against your printer. Each plate is one colour, so there are no swaps and no purge waste. TPU does not run through the AMS Lite, so feed it from the spool holder.

## Against the earlier versions
Same 24 plants, same loads, same water model. The pipe column is a Bambu Studio slice. The other three are older PrusaSlicer estimates, so read those rows as rough.

| | Pipe, slot-in | SmartFarm, all printed | 150 mm pipe, glued pockets | Zip as downloaded |
|---|---|---|---|---|
| Print time with printed cups | **50.5 h** | 112 h | 88 h | 93 h |
| Printed filament | **1.3 kg** | 4.2 kg | 3.3 kg | 3.3 kg |
| Print runs | **7** | 12 | 9 | 9 |
| Uneven watering when straight (lower is better, goal 0.15) | 0.15 to 0.16 | 0.11 to 0.15 | 0.13 to 0.19 | 0.11 |
| Same, leaning 2 degrees | 0.54 to 0.64 | **0.12 to 0.23** | 0.16 to 0.28 | 0.15 to 0.23 |
| Same, leaning 4 degrees | 0.94 to 1.29, 8 to 12 dry | 0.18 to 0.47, up to 3 dry | 0.29 to 0.54, up to 3 dry | **0.17 to 0.42, none dry** |
| Root space per plant | 0.27 L | **1.3 L** | 0.95 L | 0.38 L |
| Space between plants | 133 mm | **207 mm** | 197 mm | 124 mm |
| Glued seams | **0** | 0 | 24 | 0 |
| Wind that tips it, leafy crop, 25 L in the tub (calculation) | **85 km/h** | 60 km/h | 61 km/h | 74 km/h |

**What you give up:** root room and tolerance to leaning. Treat this as a tower for lettuce, Asian greens and herbs. Leave every second pocket stoppered if you want full heads. For strawberries, chillies or tomatoes the all-printed SmartFarm is still the better one.
**It must stand straight.** At 1 degree the unevenness is already 0.34, so check it with a spirit level on two sides.

## Other checks
- **Leaks (simulation):** standing straight, no water reached a seal. With the seals left out, version 2 let 1.5% past at 1 degree and 5% at 2 degrees (version 1: 2.8% and 6.5%). With them in, none got past in 6 new runs with small plants, and at most 0.07% in the 12 version 1 runs. The runs with grown roots were not repeated for version 2. The model assumes a perfect seal, so only your water test settles it.
- **Pocket strength (simulation):** a 0.8 kg wet plant pulling outwards bends it 0.7 mm at 4.1 MPa. The checklist's own test, holding the pocket only at small points on its hooks, gives 14.8 MPa for the same load, a 2.4x margin. An elbow pushing down with 60 N gave 13.5 MPa on version 1, not repeated. PETG takes roughly 40 to 50 MPa along the layers and about half that across them.
- **Pipe strength (simulation):** 9 MPa at the bottom rows with a leafy crop in wind, 17 MPa with a heavy one. Rigid PVC yields at roughly 45 MPa.
- **Hooking in (fit check in 0.5 mm steps):** goes in and comes out with the pin removed, cannot come out with the pin in. Works for pipe walls from 3.0 to 4.3 mm.

## Which pipe to buy
**100 mm PVC DWV pipe.** Bunnings listed a Holman 3 m length at $33.65 (stored copy of the page, so check the price). One length makes two towers.

| Sold in Australia as | Outside | Wall | Fits these parts? |
|---|---|---|---|
| **100 mm DWV, SN6** | 110.0 to 110.4 mm | 3.3 mm | Yes, thick seals |
| **100 mm DWV, SN10** | 110.0 to 110.4 mm | 3.9 mm | Yes, thin seals |
| 90 mm stormwater | 90 mm | 1.9 or 2.5 mm | No. The zip's shower does not fit and roots get less room |
| 150 mm DWV | 160.0 to 160.5 mm | 4.0 mm | Not these files. The pocket can be redrawn for it, and it suits bigger plants |

Sizes are from the Vinidex and Iplex data sheets. John Tran used the same 100 mm pipe, so nothing had to be converted. White pipe can let light through and grow algae, so hold a torch inside and paint or wrap the outside if it glows.

## Cutting the pipe
`print_files/5_pipe_tower_v2/pipe_cutting_guide_and_template.pdf`: a hole map, steps, and a wrap-around template at true size. Print it at 100% and measure the 100 mm bar first. The printed drill guide does the same job more accurately.

## Parts to buy (nothing ordered)
- 100 mm PVC DWV pipe, 1.2 m
- 70 mm bi-metal hole saw, 6.5 mm and 22 mm drill bits, deburring tool or sandpaper
- 24 net cups, 49 to 51 mm at the top, rim up to 58 mm, about 50 mm deep. John Tran paid about $25 for 50. Or print them
- Tub, 35 to 60 L, solid colour but not black, with a lid up to 345 mm high
- Pump, about 15 W and 1,000 L/h, at least 1.8 m head. A 12 mm hose then carries roughly 400 L/h to the top (calculation)
- 12 mm inside diameter hose, 2 m, and an inline tap
- Cycle timer, start at 3 minutes on and 12 off
- PETG: 1 spool leaf green, 1 spool light stone. TPU 95A: about 95 g
- Plug the pump into an RCD-protected outlet, keep connections off the ground and leave a drip loop

## Putting it together
1. Cut the lid's centre hole at about 114 mm. Stand the foot in the tub beside the pump.
2. Feed the hose in through the 22 mm hole and out of the top of the pipe.
3. Lower the pipe through the lid into the foot, then slide the collar down to the lid.
4. Lay a seal on each hole, hook a pocket in, let it drop, push a pin in.
5. Push the hose onto the shower's inlet, set the shower in the pipe and put the lid on.
6. Level it on two sides. Run plain water for 24 h with a stopper in every pocket you are not using.
7. Outdoors, strap it to a post.

## Your pre-print checklist
`check_all.py` on every version 2 plate, 28 December, sliced in Bambu Studio. Any Bambu Studio warning is a fail.

| Plate | 1 Fits | 2 Mesh | 3 Overhangs | 4 Strength | 5 Stays up | 6 Colour/time | 7 Looks | 8 Test piece | 9 Saved for A2L |
|---|---|---|---|---|---|---|---|---|---|
| 00 fit test, PETG | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 00 fit test, TPU | **FAIL** | PASS | PASS | **FAIL** | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 01 pockets | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 02 shower, lid, foot, collar | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 03 drill guide | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 04 seals, thick | **FAIL** | PASS | PASS | **FAIL** | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 04 seals, thin | **FAIL** | PASS | PASS | **FAIL** | PASS | PASS | NOT RUN | NOT RUN | PASS |
| 05 net cups | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN | PASS |

- **Bambu Studio gives no warning on any of the eight plates.** Version 1 had warnings on three.
- **The two fails on the TPU plates are not cleared.** The checker only knows PLA and PETG. It fails any TPU on line 1, and on line 4 it knocks a soft 3 mm ring as if it were a stiff post. So nothing here has tested the seals' softness or grip. The fit test does that.
- Line 7 needs your eye. I looked at the pictures and the sliced layers and saw nothing wrong. Line 8 needs a real print. Line 10 (centred) only applies to designs with raised colours.
- Sliced layers at 22.7, 28.9, 64.5 and 66.1 mm on the pocket and 91.1 and 97.3 mm on the drill guide: `checklist_reports/pipe_v2/sliced_layers.png`. Full reports are beside it.

## What only a real build can settle
The fit test settles these:
- Whether the hook prongs print cleanly, since they stand on narrow ends
- Whether the pocket tips in, drops and locks on your actual pipe and your actual hole
- Whether the soft pin holds and still comes out
- Whether the seal is soft enough to close and stays dry for 10 minutes

Only the full tower settles these:
- Whether the soft seals stay dry for weeks
- How water runs over real roots, and whether roots fill the pipe
- How PETG and TPU age in the sun

## Files
- `print_files/5_pipe_tower_v2/`: the fit test (00), then 01 to 05
- `print_files/0_pipe_fit_test/` and `print_files/4_pvc_slot_in/`: version 1, do not print. Its shapes are in `src/tests/old/pipe_v1.py`
- `src/pipe.py` holds every size at the top (pipe outside, wall, hole, tilt), so another pipe is a changed number and a new check
- `renders/lineup_with_pipe.png` shows all five versions side by side. That picture and the one at the top show version 1, which looks the same from outside

## Credit and licence
- "Vertical Garden Tower parts for 100mm PVC DWV pipe" by **John Tran**, https://www.printables.com/model/406594-vertical-garden-tower-parts-for-100mm-pvc-dwv-pipe, CC BY 4.0. Layout and pot size used, pocket redrawn and changed.
- "Modular Hydroponic Tower" by **blove**, https://www.printables.com/model/720081-modular-hydroponic-tower, CC BY-NC 4.0. Shower trimmed, lid unchanged. **Personal use only, not for sale.**

## Pages I read for this version
- https://www.printables.com/model/406594-vertical-garden-tower-parts-for-100mm-pvc-dwv-pipe (details, files, comments, photos)
- https://www.printables.com/model/462532-hydroponic-tower-net-pot-for-vertical-pvc-pipe, https://www.printables.com/model/1270441-pvc-pipe-adapter-for-3d-printed-vertical-hydroponi and https://makerworld.com/en/models/572310-pvc-hydroponic-tower-shower-head-115mm-pvc-pipe
- HydroSnap build guide and the TFro3 thread on urbanhydrogardening.com (steeper 45 degree holders after leaks)
- Vinidex DWV data sheet and the Iplex stormwater page for pipe sizes; stored copies of two Bunnings pages for prices
- Could not open: Printables 603416 (gone) and two Thingiverse pipe towers
