# Print rules for the A2L: no supports, less time

Written Dec 26 2026 while tuning the sculptural grow tower (PETG HF, 0.4 mm nozzle). Hours and grams are **real Bambu Studio 2.9.2.65 slices**, not PrusaSlicer guesses. **Nothing here has been printed yet**, so "worked" means "the slicer says so and the toolpaths look right". Change a rule when a print says otherwise.

## Order of work
1. **Reshape the part first.** A support setting is the last resort. Most supports are a shape problem.
2. **Match the wall to whole print lines.** Then pick the layer height. Then the infill.
3. **Slice before and after** and read time *by feature*. Fix the biggest line, not the famous one.
4. Print a small piece of the riskiest shape.

## No supports: shape rules
| Rule | On the tower | Source |
|---|---|---|
| Keep every underside at 45 degrees or steeper | Raised letters: each underside slopes back to the wall at 45 degrees, so the name prints on an upright wall | layerkit rules, and Bambu's own overhang settings |
| Joints as cones, shelves as 45 degree brackets | Every joint, lid ribs, basket lip | same |
| Windows with pointed tops, not flat ones | Baskets, shower cap | same |
| Bridges of 10 mm or less need nothing | 8 mm over the tank's nut slots | same |
| Nothing may start in mid air | Three small fins on the basket did (2.4 mm2 each). Bambu Studio warned "floating regions". I ran the fins into the wall and the warning went away | found with `tests_overhang.py`, tower `src/` |
| Take a support warning seriously and find the spot | "Floating cantilever" on the plant levels: a shelf started as a hair-thin ring hanging 7.7 mm from the wall beside each pocket. I first called it harmless, which was wrong. Letting the shelf grow out of the wall cleared the warning with supports still off, for about 0.2 h a level | `_tools/support_warning.py` repeats Bambu Studio's own test and prints the height and place |
| Know Bambu's two warnings | "Floating regions": a patch with nothing under it. "Floating cantilever": an overhang reaching more than 3 mm from what carries it | Bambu Studio's source, TreeSupport.cpp |
| Let an arch end in a slight point | The flat top of the opening behind each pocket reached 2.9 mm, just under the limit. A 2 mm point took it to almost nothing | same |
| Lay it flat side down, tall and thin along X | The bed moves in Y, so the tank stands with the name facing X, where the light print head does the moving | A2L preset: Y slows from 8 to 1 m/s2 as the print grows |

## Faster: what held up, with numbers
| Trick | Part | Before | After | Verdict |
|---|---|---|---|---|
| **Wide lines** (0.55 outer, 0.65 inner, Arachne) so a 1.68 mm wall is 3 lines instead of 4 | plant level, 0.24 mm layers | 16.4 h | 15.0 h | Replaced on Dec 26, see the next row |
| **Middle lines that never break** (0.55 outer, 0.45 inner, `wall_transition_filter_deviation` 100%, Arachne) with 0.28 mm layers | plant level, 1.68 mm ribbed wall | 13.4 h, 375 g | 10.6 h, 345 g | Keep. The single 0.65 mm middle line broke at nearly every rib: 46,000 stops and restarts, now 17,000. Count `; WIPE_START` in the G-code to spot this |
| **Four wide wall lines instead of six** (0.6 outer, 0.7 inner) | tank, 2.52 mm wall | 22.5 h | 21.3 h | Keep. No gap in the toolpath |
| **Thinner solid floor** (2.44 mm, 9 layers) instead of 3.1 mm | tank | about 1 h, 75 g | | Keep if the tank stands on a table. Part-filling the floor instead gains less, because the layer over the fill prints at bridge speed |
| **0.24 mm layers** instead of 0.20 | plant level | 16.7 h | 15.0 h | Now 0.28 on the tower. It is coarser on the ribs, so judge it on the test piece |
| **No extra solid shells behind slopes** (`ensure_vertical_shell_thickness = partial`) and 10% simple infill | plant level | 15.0 h, 398 g | 13.0 h, 373 g | Keep where the wall is already two wide lines each side |
| **Lightning infill** | plant level | 15.0 h | 11.9 h | Fastest, but turned down for the joints: it leaves the socket hollow. Used in the baskets' rims |
| **Stop filling thick corners solid** (100% to 15% infill, walls still solid) | tank | 27.3 h | 22.7 h | Keep. The biggest win on the tank |
| **Coarser fuzzy skin** (point distance 0.8 to 1.2 mm) | tank | 22.7 h | 21.5 h | Keep. 2 mm apart saves another 1.3 h (21.1 to 19.8 h); with that, no stipple at all saves only 0.7 h more |
| **Grid instead of gyroid** in small pockets of infill | tank | 21.5 h | 20.8 h | Keep |

The tank rows were sliced on a 14 mm shorter tank. They compare with each other, not with the final file.

**Speed limits to know**
- Bambu rates PETG HF at 18 mm3/s on this printer. 1,246 g cannot print in under about 15 h, whatever speed you type in. A wall 0.45 x 0.28 mm hits that limit near 140 mm/s. So "raise the speeds" does nothing here; fewer grams and fewer moves do.
- For shapes with many short curves, the time goes on turning and travelling. There, fewer lines beat faster lines.

## Water-tight walls (tank)
- At least 2 mm of wall and 4 print lines, all touching (Prusa's article). The tank has 2.52 mm and 4 wide lines (0.6 and 0.7 mm) that fill it with no gap. Never let a slicer put thin gap filler in a wall that holds water.
- Floor fully solid: 5 bottom plus 4 top layers at 0.28 mm close 2.44 mm.
- Raised letters go on as a second part inside the same object. In the toolpath, two wide lines run straight behind every letter, and the outer two wrap round it. So letters don't open a path for water.
- Dry the PETG first: 6 to 8 h at about 60 to 65 C. Bubbles from damp filament are leaks.

## Raised letters
- Strokes 3 mm or more, gaps 2 mm or more, 2 to 2.5 mm high. Smooth letters on a stippled wall show up better than letters with the same texture.
- One colour costs nothing. The same name in black: **+5.7 h and +89 g** on the tank (228 colour changes). Rolling paint on the raised faces costs no print time.

## Rules by kind of part (added Dec 28 after the audit of every design)
The numbers above come from one PETG tower. These come from the PLA and small designs. Calculated or sliced, not printed yet.

**PLA or PETG?** PLA for things that stay still indoors: it is stiffer, needs less bed heat and comes in more colours. PETG for water, sun, cars, collars and anything that flexes. PLA goes soft at about 54 to 60 C, so a hot car bends it.

**Figures and statues**
- Split by garment or colour, so each part is one colour. On the 45 cm statue ten of eleven plates waste nothing. The one plate with colours in the same layer (the faces) wastes 55 g of its 88 g.
- Print the face alone, real size, in one colour first. Cut pupils in, so the look shows by shadow.
- Make necks, wrists and pegs solid, and about 10 mm thick where they carry a head. A hollow neck was at 0.2x; solid, it is at 4x.
- Leave 0.1 to 0.3 mm between parts, and run `_tools/fit_check.py` in the order of assembly. Parts that fit in place can still catch on the way in.
- Long thin tips stay weak whatever you do (the scarf's is at 1.5x). Lay them against something, and say where to lift.

**Small pieces with several colours (badges, tags, signs)**
- Keep every colour inside the top two or three layers. The capsule badge needs 5 changes on 2 layers and wastes 1.9 g.
- Fill the plate. Waste is paid per layer, not per badge.
- Lines and gaps 0.8 mm or wider. Measure again after shrinking: letter gaps fell to 0.78 mm on an 80 mm badge, so it became 88 mm.
- Measure the margins, don't eyeball them: `check_design.py ... --centred`.

**Clips, hooks and straps**
- Print them on their side, so they bend along the layers. Across the layers the AirPods clip reached 106 MPa against about 25 allowed. On its side it is at 16.
- About 1.2 mm thick, 14 mm long, with a 0.3 mm bead, came out at 2.8x in PLA and 4.7x in PETG.
- Round the inside corner. In the checker's own test hook, a sharp one raised the stress about 1.7 times over the plain sum.
- Say how it is really held: `--hold` and `--push`. Then print one clip before the rest. It takes about 12 minutes.

## Turned down, and why
| Popular trick | Why not here |
|---|---|
| "Ludicrous" mode, higher speeds | The filament flow limit, see above |
| 0.6 or 0.8 mm nozzle | Faster on plain walls, but it softens the ribs, and Stefan's nozzle is 0.4. Wide lines get part of the gain with no swap |
| Brick layers (BrickLayers script) | Edits the print file after slicing, warns of stringing itself, and isn't made for the A2L |
| Vase mode | One line can't make a joint, a pocket or a wall for water |
| Scarf seams | Bambu's own A2L PETG preset has them off. The ribs and the stipple hide the seam already |
| Tree supports with a different interface filament | Nothing needs supports |
| Arc moves (G2/G3), faster short moves, nearest seam | Each saves 0.1 to 0.2 h on a 10 to 13 h part. Not worth leaving Bambu's preset |
| Classic walls, 4 x 0.465 mm | 12.0 to 14.4 h against 10.6: slivers of gap fill where the ribs bend |
| No infill in the joints | The twist locks pull on that wall |
| Speed test macros and "fast PETG" profiles from strangers | They change temperatures and flow. Test one spool at a time |

## Tools
- **Bambu Studio 2.9.2.65** and **OrcaSlicer 2.5.4** run without a screen: `install-tools.sh --slicers`, then `_tools/bambu_slice.sh FILE.3mf PLATE OUTDIR`. It prints hours, grams, minutes by feature and any warning.
- OrcaSlicer refuses a Bambu Studio project until two values are swapped: `_tools/orca_file.py IN.3mf OUT.3mf`, then `_tools/orca_slice.sh`.
- `_tools/support_warning.py PART.stl LAYER`: where a support warning comes from. It also lists short bridges that Bambu Studio accepts, so the slicer has the last word.
- `_tools/gcode_stats.py`: line length, true line width and speed by feature. `_tools/layer_picture.py`: draws one layer, coloured by feature.
- Read but **not run**, because they are young projects and Stefan hasn't said yes to them: LayerProof (github.com/joeshepard3/LayerProof, GPL-3.0, reads a sliced file and predicts weak layers, mid-air walls and warping) and gcode-insight (github.com/projectbin07-stack/gcode-insight, MIT, time and cost).

## Sources read
- Prusa, watertight prints: https://help.prusa3d.com/article/watertight-prints_112324
- Bambu Lab wiki: https://wiki.bambulab.com/en/knowledge-sharing/volumetric-speed , https://wiki.bambulab.com/en/software/bambu-studio/slow-down-for-overhang , https://wiki.bambulab.com/en/filament-acc/filament/slice-param
- CNC Kitchen, big nozzles and wide lines: https://www.cnckitchen.com/blog/big-nozzles-how-do-they-make-your-3d-prints-stronger
- Also read on Dec 26, addresses not kept: a support-free design page by layerkit, a post by Giantkiller on A1 speed, Printables PETG guide 1447556, a Bambu forum thread on PETG HF, the BrickLayers README on GitHub.
- Bambu Studio 2.9.2.65's own A2L presets, read from the program.
- All slices: `3d-design/sculptural-tower/checks/tuning.md` and `before_after.md`.
