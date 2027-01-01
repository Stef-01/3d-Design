# Sculptural grow tower, for the Bambu Lab A2L Combo

White, fluted and twisting like the tower in your pictures. It is about 1.8 times the size I estimate for that one from your slicer screenshot, if its plate is 256 mm. **Nothing here has been printed or filled with water.** Every number is a calculation, a simulation or a slicer estimate, and says which.

![The name on the tank, seen by a standing person, with full-grown lettuce](renders/6_name_in_view.png)

**Newest version, 26 Dec 2026:** THOTTUNKAL ENGINEERING stands out of the tank's front, and every plate was tuned with real Bambu Studio slices: 91 h instead of 147 h, and no support warnings on any plate (v5). Older files are in `earlier_versions/`.

**To print it:** open `Sculptural_Tower_A2L_v5.3mf` in Bambu Studio, load white PETG, and print plates 1 to 9 in order. Plate 1 is the test piece. **To buy for it:** see `SHOPPING_LIST.md`.

![Your picture on the left, this design on the right](renders/1_side_by_side.png)

## The name on the tank
- **Font:** Barlow Condensed (free licence, in `src/fonts/`), inspired by Californian road signs and number plates. THOTTUNKAL is 34 mm tall, ENGINEERING 24 mm, both 236 mm wide.
- **Raised 2.5 mm**, centred on the front wall. The front is the side opposite the cable notch.
- **Why there:** full-grown leaves stop more than 100 mm above the letters. I traced 700 points on the letters to a person's eyes, seated and standing, 1 and 2 m away, tower on a table or on the floor, front-on and 35 degrees to the side, for all six crops and for plants a quarter bigger. All 192 views saw the whole name. Leaves that droop 100 mm lower still leave it clear. At 150 mm lower, 81 to 100% shows (tried with lettuce, strawberry and kale). Plant sizes come from my simulation, not from grown plants.
- **No supports:** every underside slopes back to the wall at 45 degrees.
- **Leaks:** in the sliced file two wide wall lines run straight behind every letter and two more wrap round it, so the letters don't open a gap.
- **White on white:** it reads by shadow. In black it costs 5.7 h and 89 g more on the tank (228 colour changes). To do that, click the part called THOTTUNKAL ENGINEERING in Bambu Studio and give it slot 2. Paint on a small roller over the raised faces costs no print time.
- **On the bed** the tank is turned so that the name faces sideways (X). The bed is heavy and moves in Y, and its shaking shows most on the front and back.

![Close up, with strawberries](renders/7_name_close.png)

## See it work
The interactive 3D simulation is an artifact in Claude called "Grow tower simulation" (source in `simulation/`): the water loop, seed to harvest, pump power, and four ways to break it. The numbers come from `src/sim_system.py`; `checks/parity.txt` shows the page and the script agree (51 of 51). The second version (24 Dec) adds a 20-step guided tour, the insides of four pump types, four filters and six crops; `checks/crops.txt` compares those sums with `src/sim_crops.py` and the published weights (90 of 90). The first version is in `simulation_v1/`.

The page also has a diary, under My tower (24 Dec): enter a planting day and it lists each day's jobs, takes pH, food strength, water temperature and plant weights, and says whether the plants are ahead of or behind the simulation. Entries are saved with the page and only its owner can read them. `checks/diary.txt` runs it through made-up seasons (98 of 98). How often to test, rinse and weigh is my own schedule.

Filters, from the simulation: a sponge over the pump barely slows a 20 W pump (about 810 L/h clean). An inline disc filter gives about 740 L/h clean and clogs in about 2 weeks. A canister filter cuts it to about 540 L/h, so about 9 of 48 shower holes stay dry. How fast each clogs is my guess.

What it changed:
- **Pump:** 20 W is enough. Lifting the water takes about 2 W. My 48-hole shower sets the rest, at about 650 L/h.
- **Shower:** 36 holes would suit a 20 W pump better (17 mm deep instead of 10). In the water runs, 48, 36, 24 and 12 holes wetted the plants equally well. Stefan chose to keep 48 holes (24 Dec), so it wasn't drawn. Keep the filter rinsed: a 20 W pump gives about 820 L/h against the 650 the holes need.
- **Timer:** 45 minutes off is too long for half-grown plants at 35 C (about 39 minutes by a rough estimate). Use 15 on, 15 off on hot days.
- **Heat:** on a 21 to 29 C day the tank peaks at 34.8 C with 40 W non-stop, 29.1 C with 20 W on 15 on, 45 off, 28.3 C with no pump.

## Sizes
| | **Recommended: 4 levels** | 2 levels, like your picture |
|---|---|---|
| Plants | 12 | 6 |
| Height | 1,043 mm | 723 mm |
| Footprint, pockets included | 308 x 308 mm tank, pockets reach 159 mm from the centre | the same |
| Column | 186 mm wide | the same |
| Tank | 17 L to the full line, 11 L at the low line | the same |
| Print runs | 8 | 6 |
| Print time (Bambu Studio) | 91 h | 70 h |
| White PETG (Bambu Studio) | 3.62 kg | 2.93 kg |
| Full weight with leafy plants (calculation) | 25 kg | 22 kg |

The parts are identical, so you can build two levels, use it, and add two more later. The extra levels cost 21 h and double the plants. That is why I recommend four.

**What set each limit**
- **Tank footprint: the bed.** 308 mm plus a brim is what fits on 330 x 320 mm in one piece.
- **Column width: your picture.** The bed has room for about 200 mm, but then the column looks fat on the tank. At 186 mm it keeps close to the proportions in the photo.
- **Height: tipping, not the printer.** My limit was that it still stands when leaned 20 degrees with heavy plants and an almost empty tank. Four levels fall over at 21 degrees, five at 18. The pump and the joints could carry more.
- **Segment height, 160 mm:** follows from the pocket size. The bed's 325 mm would allow more, but tall ribbed prints shake on a moving bed.

## Second look: what I found wrong and fixed
| Weak point in the first version | What would have happened | Now |
|---|---|---|
| Soft 13 mm irrigation pipe comes off a coil, so it stays bent | It leans into the roots and pushes the shower off centre | Straight 15 mm PVC pressure pipe, glued to one threaded socket |
| The small cap over the pipe was loose and weighed about 14 g | A strong jet pushes up with roughly 100 g of force, so the cap would pop off and water would hit the lid | Six legs click under a bead on the shower |
| Shower was 16 mm deep with 3.5 mm holes | A stronger pump would spill over its rim all the time, and small holes block sooner | 34 mm deep, 4.8 mm holes. 24 mm of water with the strong pump wide open |
| Low line was set for a 105 mm pump | The stronger pump is 120 mm tall and would have stood out of the water | Low line at 125 mm, tank 14 mm taller, 6 L between the lines instead of 5 |
| Rim corners inside the tank overhung at 49 degrees | Rough or drooping layers just under the lid | 46 degrees |
| Eight separate files | Easy to miss one or print the wrong count | One project with nine plates |

Looked at and left alone:
- **The crown grows nothing** and takes about 11 h. A fifth plant level in its place, or a shorter crown, would be more useful. But the plain top is a big part of the look in your pictures, and five levels fail my tipping limit.
- **Water lasts 2 to 3 days in hot weather** with 12 full plants (my estimate, at 2 to 3 L a day). Look in the tank every second day in summer.
- **The pump can only come out if the column comes off.** The refill hatch is too small for it. The pipe itself unscrews from the top.
- **The manual asks for 150 mm of water over the pump.** This tank can't give that. At the low line it is only just covered, so keep it topped up.

## What I kept from the pictures, and what I changed
Kept: 72 fine ribs that start upright, sweep over and end upright; three round pockets a level at 45 degrees, turned 60 degrees from level to level; baskets with a broad flat rim; a shower disc with holes round its edge; the twist lock; the plain flat cap; the textured square tank; the diagonal refill corner and the cable notch at the back. All white.

| Changed | Why |
|---|---|
| Ribs line up across every joint, and the seam follows their teeth | Your pictures show a dark line and small gaps at each seam |
| Column narrows by 5 mm at each joint | The seam falls in a natural shadow, so small gaps do not catch the eye |
| Ribs part around the pockets and fade into them | In the pictures they are cut off, with blobs where they stop |
| Joint is a 45 degree cone that slopes inwards, with a soft tube seal under it | Brown staining along the seams suggests water creeping out. Here it has to run uphill to leave |
| One straight PVC pipe up the middle, no printed tube and no cross arms | Fewer joints, and nothing for roots to wrap around |
| Shower lifts out from the top. If its holes block, water spills over its rim, still inside | Cleaning without moving a plant, and no flood |
| Lid screwed to the tank at three corners | So that a knock has to tip the whole water-filled tank, not just the column |
| Walls are a whole number of print lines everywhere | Closed walls, and about 30% less print time than my first version |
| Baskets have pointed windows, wider slots and three fins | They print standing up without supports and sit square in the pocket |

![Cutaway](renders/2_cutaway.png)

## Print this first
Plate 1 of the project, about 4 h 10 min, 161 g. It is one full joint (ribs shaved off), a real slice of a pocket at its real lean, one basket rim, the sleeve that the pipe slides through, and the first letters of ENGINEERING on a strip of tank wall.

1. Lay a ring of 4/6 mm silicone tube in the groove, drop the upper ring in, turn it clockwise about 20 degrees until it clicks. It should close by hand with no visible gap.
2. Stand the joint on a plate, tape cling film under it, pour water down the inside wall and look for drips outside for 10 minutes.
3. Look under the pocket's lower edge and at the shelf above it. Those are the steepest spots on the tower. Then hold a torch inside. Its wall is the same thickness as the column. If it glows brightly, read "Light and algae" below before printing the rest.
4. The basket rim should drop in flush.
5. Read the letters from 2 m away. Their edges should be crisp, with no drooping under them.
6. The 15 mm PVC pipe should slide through the sleeve by hand. I had its outside size (21.4 mm) from one page only.

If the lock is too tight or loose, change `gap` in `src/parts.py` (now 0.1 mm) and run the test again.

## Then print these
White PETG (Bambu PETG HF preset), textured plate, no supports, one colour, so no purge waste. Dry the filament for 6 to 8 h at 60 to 65 C first. Every setting is stored in the file. I opened and sliced it in Bambu Studio 2.9.2.65 on my own cloud computer. v4 showed the same times on Stefan's Mac; v5 hasn't been opened there yet.

| Plate in the project | Hours, 24 Dec | Hours, v4 | **Hours now, v5** | Grams, v4 | **Grams now** |
|---|---|---|---|---|---|
| 1 Test piece | 4.5 | 4.6 | **4.2** | 172 | **161** |
| 2 Tank, with the name | 30.6 | 23.5 | **19.8** | 1,246 | **1,172** |
| 3 Lid, hatch and shower | 8.9 | 7.8 | **7.7** | 402 | **402** |
| 4 to 7 Plant levels, one each | 19.0 | 13.4 | **10.6** | 375 | **345** |
| 8 Crown and caps | 20.8 | 16.4 | **12.1** | 440 | **423** |
| 9 Baskets, 12 | 10.3 | 9.0 | **8.9** | 244 | **244** |
| **Total without the test piece** | **147** | **110** | **91** | **3,833** | **3,621** |

All from Bambu Studio. My old README said 130 h and 4,346 g, because it came from PrusaSlicer. For v4, OrcaSlicer gave 21.6 h for the tank and 12.5 h for a plant level (Bambu Studio: 23.5 and 13.4). I didn't run it again for v5.

**What changed, and why**
- **Plant levels and crown (v5):** the wall's middle line used to break at nearly every rib, so the nozzle stopped, pulled back and started again about 46,000 times a level. It is now two thinner lines (0.45 mm) that run on unbroken, with 0.55 mm lines outside. That is about 17,000 stops. Layers are 0.28 mm instead of 0.24, so look at the ribs and the undersides of the pocket on the test piece. The wall is still 1.68 mm and closed.
- **Tank (v5):** the 2.52 mm wall is four wide lines instead of six thin ones, still with no gap. The floor is 2.44 mm (9 solid layers) instead of 3.1 mm, so fill the tank where it will stand and never lift it full. The stipple is coarser again. The four thick corners are 15% filled.
- **Baskets:** three small fins used to start in mid air. They now grow out of the wall, and that warning is gone.
- **Lid, caps, shower:** 0.28 mm layers and one top layer fewer.
- **Speeds, temperatures and cooling:** Bambu's own A2L numbers. Most walls already run at the filament's limit of 18 mm3/s, so higher speeds would change nothing.
- **A fault in the old file:** it named the wrong printer (A1) in one hidden line. Bambu Studio's command line refused it. Fixed.

**The support warning is gone (26 Dec, evening).** Bambu Studio warned "floating cantilever" on the plant levels and the pocket on the test piece, and I had wrongly told Stefan to ignore it. Beside each pocket the wall swells outwards, so the shelf inside the socket started as a hair-thin ring hanging up to 7.7 mm from the wall. The shelf now grows out of the wall, and the opening behind each pocket ends in a slight point instead of a flat span. The supports stay off. `src/tests_support_warning.py` asks Bambu Studio's own question and says where the trouble is. The four plant levels are now stored as separate parts, because plates 5 to 7 were missing from Stefan's time list.

All tries are in `checks/tuning.md`, the comparison in `checks/before_after.md`, and the general rules in `skills/3d-design/PRINT_RULES.md`.

For the 2-level version, skip plates 6 and 7. The same plates are also in `print_files/` one by one, with two extras: `6_blanks_and_light_collars` (about 3.4 h, 163 g, not sliced again), for pockets you leave empty, and the lamp cap below.

`7_optional_cap_for_ring_light` (about 4 h, 194 g, not sliced again) replaces the flat cap. It takes a lamp pole up to 16 mm, with sleeves for 8, 10 and 12 mm. Measure your pole first, because I did not have a lamp to go by.

The tank uses Bambu Studio's fuzzy skin on the outside for the stippled look in your picture.

## Parts to buy
Everything with prices and shops is in `SHOPPING_LIST.md`. Nothing has been ordered. It starts with a budget version: a $22.99 12 V pump kit in place of the $210 pump, about $85 in all.

## Putting it together
1. Slide three M5 nuts into the slots under the tank's corners. Glue the PVC pipe into the socket that fits the pump, let it cure as the tin says, and screw it onto the pump hand-tight with thread tape. Stand the pump so that its outlet, not its body, is in the middle of the tank.
2. Bring the cable out through the notch in the lid's back edge. Screw the lid down. The loose corner is the refill hatch.
3. Drop the first segment in and turn it clockwise until it clicks. It only locks with its pockets clear of the hatch.
4. Lay a tube ring in the groove, add the next segment, turn. Repeat. Crown last.
5. Lower the shower over the pipe and mark the pipe level with the top of the shower's centre tube (about 770 mm from the socket with a Reefe pump, about 830 mm with the shorter budget kit). Lift it out, cut, and put it back.
6. Push the small cap down over the centre tube until its legs click, then close the top.
7. Fix the wall anchor: a strap round the column under the crown, screwed to a stud or a proper wall plug.
8. Fill to the double line through the hatch. Run plain water for 24 hours on a tray before any plants go in. Put a blank in every pocket you are not using.

**Water and mains power:** keep the transformer and timer off the ground and away from the tower. Let the cable hang in a loop lower than the socket, so that drips fall off it. Unplug it before you put a hand in the tank.
**Weight:** 25 kg at just over a metre tall belongs on the floor, against a wall, with the strap on. A push of about 26 N at the top, which is a light shove, tips it when the water is low. Do not lift it full.
**Mosquitoes:** pack a bit of filter foam into the cable notch and keep blanks in empty pockets, because it is standing water with holes in the lid.

## Light and algae
White plastic lets some light in, and I can't calculate how much. The torch test tells you. If it glows, line the tank with black pond liner, which also backs up its walls against leaks. A black layer inside every wall would cost more purge and time than the tower itself, so I did not design that in.

## What was checked
| Question | Result | How |
|---|---|---|
| Does every plant get water? | Yes. Unevenness 0.09 to 0.10 standing straight, 0.11 to 0.13 leaning 2 degrees, 0.35 to 0.41 leaning 4. Driest plant at 4 degrees gets 37% of the average | Simulation, 500 water drops a case, equal flow from every hole assumed |
| Does water reach a seam from inside? | No drop left the column in 12 runs | Same simulation. It assumes the joints close |
| Can the pump lift it? | RP2400LV about 1,250 L/h at four levels, water 24 mm deep in the 34 mm shower. RP1500LV about 830 L/h, 11 mm. Reefe RP2400 mains version ($162) the same as the RP2400LV. Budget 12 V kit about 860 L/h, 11 mm, from the seller's two numbers only | Calculation from the maker's flow table |
| Do the joints fit? | Lock closes with no overlap, holds when pulled up, and the click bump has to flex 0.35 mm | Fit check on the real solids |
| Joint strength | 25 N push at the top pulls about 175 N on one lug, near 1 MPa | Calculation |
| Tank lid under the full column | 5.8 MPa, bends 0.7 mm | Stress simulation, heavy plants plus the 25 N push |
| Tank full of water | 1.7 MPa, bulges 1.3 mm at first and probably more over months | Stress simulation |
| Tank corners at 15% fill, with the lid screwed down | A light shove at the top pulls about 110 N on one screw, near 3.5 MPa in the plastic round its hole | Hand calculation, 26 Dec. The two stress simulations above assume solid plastic |
| Does the jet cap stay on? | About 1.1 N pushes it up, and its legs take several newtons to open | Hand calculation |
| Tipping, 4 levels | Falls at 32 to 35 degrees with leafy plants and the tank between its lines; 21 degrees in the worst case. A 26 N push at the very top tips it at the low line | Calculation |

PETG takes roughly 19 MPa across its layers in the checker's cautious figure.

## Pre-print checklist
`check_design.py` on the final files, PETG, no supports.

| Plate | 1 Fits | 2 Mesh | 3 Overhangs | 4 Strength | 5 Stays up | 6 Colour/time | 7 Looks | 8 Test piece |
|---|---|---|---|---|---|---|---|---|
| 0_test_piece (10 N) | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 1_tank | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 2_tank_lid_hatch_shower | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 3_segment | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 4_crown_and_cap | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 5_baskets_x12 | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 6_blanks_and_light_collars | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |
| 7_optional_cap_for_ring_light | PASS | PASS | PASS | PASS | PASS | PASS | NOT RUN | NOT RUN |

Run again on 26 Dec, and plates 0, 1, 3, 4 and 5 once more for v5. Lines 7 and 8 are for your eyes and a real print. PrusaSlicer also printed a "collapsing overhang" note for the tank and the lid plate. I looked for the cause: no face hangs flatter than 46 degrees, apart from 8 mm bridges over the nut slots. Look at both previews before you start. The strength line is a simple bar sum with a sideways push of 5 to 50 N; the stress simulations above are the better guide.

## Not proven until it is printed
- That the seal and the lock keep the seams dry for weeks
- That the tank's walls hold water without weeping
- How crisp the raised letters come out, and how well white on white reads in your room
- That the wider lines look as fine on the ribs as the old ones
- How evenly water runs over real, grown roots
- How the white holds up in the sun

## Design skill
I read the impeccable skill's main guide and followed its rule for refining: keep the original's identity and change only what has a reason. Its scripts check web pages, so they did not run on this.

## Credit
The design follows a tower that someone on social media is experimenting with. Stefan sent 12 pictures of it; the maker's name was not in them. No files of theirs were used. Everything was modelled from the pictures with its own ribs, joints and sizes. For personal use. If you find the maker's name, add it here.

## Changing it
`src/skin.py` draws the ribbed surface, `src/parts.py` every part, `src/plates.py` the print files, `src/render.py` the pictures, `src/lettering.py` the raised name, `src/tests_*.py` the checks. All sizes are at the top of `skin.py` and `parts.py`. The water model is the one from the pipe tower. `src/check_project.py` reads the project file back.

## Pages I read
- Print settings and tricks: listed with links in `skills/3d-design/PRINT_RULES.md`
- Pump sizes, flow table and price: https://asctanks.com.au/product/reefe-rp2400lv-circulation-pump and https://aquagardening.com.au/reefe-pond-pump-low-voltage-rp-series
- Pump manual (warranty, depth, temperature): https://asctanks.com.au/wp-content/uploads/2013/02/9093-InstructionManual.pdf
- PVC pipe outside size: https://hydrocomposites.com/wp-content/uploads/2020/09/Hydro-Composites-Hydro-Composites-PVC-Pipe-Outside-Diameter-Sizes.pdf
- How Bambu Studio lays out and reads plates: PartPlate.cpp and bbs_3mf.cpp in https://github.com/bambulab/BambuStudio
- Shops: see `SHOPPING_LIST.md`
