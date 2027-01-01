# Audit of every 3D design, Dec 28 2026

Stefan's ask: "Audit everything and make a checklist of skills and processes to run by reflecting and learning on the processes and repos and gaps from designing everything".

The checklist that came out of it: `/mnt/project-files/skills/3d-design/CHECKLIST.md`. Later the same day Stefan found it too generic, and it was rebuilt around the skills themselves. "Step N" below is the first version's numbering: 1 brief, 2 find, 3 picture, 4 match-colour, 5 PRINT_RULES.md, 6 fit, 7 look and likeness, 8 check-design, 9 the report, 10 test-piece, 11 printlog and tracker. The verdicts on unused skills below were made without running them; `../skill-runs-2026-12-28/` has the runs.

## Main lessons
1. **Stefan was the main check.** He caught 18 of 34 problems. Scripts caught 10, a second look at the work 3, luck 3.
2. **Most of his catches came before any 3D work was needed.** 14 of the 18 were about the printer, the size, the look, the reference or the colours. A few questions and flat pictures would have settled them.
3. **Warnings were explained away.** One support warning on the grow tower was called harmless and was real. Now any warning is a fail, and six more files, in three designs, turned out to have one.
4. **Nothing has been printed.** The tracker's print log is empty. Every fit, strength and time is a calculation.

## Every problem found
| # | Design | Problem | Cause | Caught by | What catches it now |
|---|---|---|---|---|---|
| 1 | All | Five designs were drawn for the wrong printer | The printer was never confirmed. Every design started on the X2D, then moved to the A2L | Stefan | Step 1 |
| 2 | Tracker | The tracker was planned in Airtable | A tool was assumed instead of asked | Stefan | Step 1, and his standing rule |
| 3 | Doberman | The nose looked wrong after an update | The shape had not changed. The new picture was taken from another angle | Stefan | Step 7: same angle every time |
| 4 | Doberman | It did not match his reference dog | Built from a general idea of the breed before the reference was asked for | Stefan | Steps 1 and 7 |
| 5 | Doberman | Lettering style redone | The lettering was not agreed before it was modelled | Stefan | Step 3 |
| 6 | ADHDme patch | Wrong version of the logo and colour (v1) | The site was not looked at | Stefan | Step 1 |
| 7 | ADHDme patch | Old logo used again (v2 to v4) | A picture in the code folder was used, not the live site | Stefan | Step 1: open the live source on the day |
| 8 | ADHDme patch | A square tile that did not look like a patch | No real patches were looked at first | Stefan | Steps 2 and 3 |
| 9 | AirPods jet | It did not read as the plane | Too few of the plane's own features kept | Stefan | Steps 3 and 7 |
| 10 | AirPods jet | The part round the ear was bulky | The first working shape was kept | Stefan | Step 3 |
| 11 | All | Nothing had been checked for strength | No check existed. Once run, the AirPods clips failed (106 MPa against about 25) and the planter's joints tipped | Stefan | Step 8, line 4 |
| 12 | Pipe tower | A 112 hour all-printed tower | Designed from nothing when proven pipe towers exist | Stefan | Step 2 |
| 13 | Biscoff sign | Colours guessed and the dog's face redrawn | His picture was used as a hint, not as the thing to copy | Stefan | Steps 4 and 7 |
| 14 | Grow tower | His files were called paid files | An assumption written as a fact | Stefan | Step 1 |
| 15 | Grow tower | The pump was twice as strong as needed (40 W, then 20 W) | The sum was not worked back from the height and flow | Stefan | Step 1: write the sum down |
| 16 | Grow tower | A support warning was called harmless | The slicer was not believed. A shelf really hung 7.7 mm in the air | Stefan | Step 8, line 3 now fails on any warning |
| 17 | Grow tower | His Mac showed other hours, and plates 5 to 7 were missing | The big file was never opened the way he opens it. Cause of the missing plates still unknown | Stefan | Step 8: every plate checked, empty ones stop it |
| 18 | Mary and Jesus | Statue or wall picture, height and full length settled after the work began | Not asked at the start | Stefan | Step 1 |
| 19 | ADHDme patch | Logo sat off the middle by up to 1.5 mm | Judged by eye | Review | Step 8, line 10 |
| 20 | Mary and Jesus | Jesus looked too old, hair like rope, hands not holding him, a foot not joined | Looked at by the one who made it | Review | Step 7: someone who has not seen it says what they see |
| 21 | Mary and Jesus | The first report said one line failed. Four plates had, and some parts clashed | The report was written from memory | Review | Step 9: totals copied from the check |
| 22 | Mary and Jesus | A hollow neck that would have snapped (0.2x, now 4x) | A hollow head was joined on without looking inside. Found after the review asked again | Check | Step 8, line 4 now says when a neck is hollow |
| 23 | Doberman | Colour files had no filament slot | Saved by a tool that drops them | Check | Step 8, line 6 |
| 24 | Pipe tower | A pocket roof too flat to print | Not tested against the 45 degree rule while drawing | Check | Steps 5 and 8 |
| 25 | Biscoff, Doberman | The files still name the Bambu A1 inside | The template came from a repo made for the A1 | Check | Step 8, line 9 |
| 26 | ADHDme patch | Letter gap of 0.78 mm on the 80 mm badge | Shrunk without measuring again | Check | Step 5 |
| 27 | All | Printing times up to 37% short or 41% long | They came from another slicer | Check | Step 8 slices in Bambu Studio |
| 28 | Grow tower | Basket fins started in mid air | Fins drawn from a flat ring | Check | Step 8, line 3 |
| 29 | Mary and Jesus | Gown and scarf caught on the way in | Fit was only tested with the parts in place | Check | Step 6 |
| 30 | Jet planter | Plate 2 lost its print order: 62 colour swaps in place of 1 | Shape-only files drop that setting | Check | Step 8, line 6 |
| 31 | Biscoff sign | The roof of the joint pocket is flat and open on one side, 9 mm from support | Passed on Dec 26 because the old check only noted this warning | Check | Step 8, line 3 (found today) |
| 32 | Doberman, Mary and Jesus | The strength check failed parts that are fine where they are really held | It could only hold a part at one end | Luck | Step 8, line 4: say where it is held |
| 33 | Several | Some designs cannot be rebuilt: their scripts read files in a folder that is wiped | Sources left in scratch space | Luck | Step 9, listed by the check |
| 34 | Several | The tracker shows old hours | Copied once and never updated | Luck | Step 9 |

"Review" means a second session read the work before Stefan saw it. "Luck" means nobody was looking for it. The list was sorted by hand from the messages, notes and reports since Dec 20, so a different reader could split a few of them differently.

## Today's checks on the latest files
40 plates, 27 with no failed line. Lines 7 (looks right) and 8 (test piece printed) are not run anywhere: they need a person and a printer.

| Design | Plate | Failed lines | Time | Weight |
|---|---|---|---|---|
| ADHDme badges (Dec 23 files) | ADHDme_capsule_patch_A2L | none | 0.4 h | 7 g |
| ADHDme badges (Dec 23 files) | ADHDme_round_patch_A2L | none | 0.4 h | 11 g |
| ADHDme badges (Dec 23 files) | ADHDme_set_3round_3capsule_A2L | none | 1.2 h | 46 g |
| Biscoff sign and tags | 0_test_piece | 3: Bambu Studio warns: floating cantilever on test: sign joint a. Look 2.70 mm up at x 186, y 178; bridges 17 mm at 2.6 mm up<br>9: the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | 1.0 h | 18 g |
| Biscoff sign and tags | 1_full_plate | 3: Bambu Studio warns: floating cantilever on sign, left half. Look 2.70 mm up at x 105, y 231; bridges 17 mm at 2.6 mm up<br>9: the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | 6.1 h | 198 g |
| Biscoff sign and tags | 2_bone_tag_only | 9: the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | 0.6 h | 13 g |
| Biscoff sign and tags | 3_paw_tag_only | 9: the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | 0.8 h | 16 g |
| Doberman hanger | Doberman_Biscoff_A2L_92pct_onecolour | 3: Bambu Studio warns: an overhang that its supports cannot reach. Look 1.30 mm up at x 290, y 29; 102.2 cm2 of steep overhang, sliced with supports<br>9: the file names another printer: print_compatible_printers = Bambu Lab A1 0.4 nozzle. Build it again from the A2L template | 11.7 h | 193 g |
| AirPods jet | AirPodsMax_v4_A2L_fit_test_one_strap | none | 0.2 h | 2 g |
| AirPods jet | AirPodsMax_v4_A2L_plate1_paint_version_jets_and_straps_1colour | none | 1.5 h | 38 g |
| AirPods jet | AirPodsMax_v4_A2L_plate3_nopaint_straps_black | none | 0.3 h | 4 g |
| AirPods jet, two colours | AirPodsMax_v4_A2L_plate2_nopaint_jets_silver_dark_canopy_2colour | none | 1.8 h | 42 g |
| Jet planter | JetRain_v2_A2L_plate1_planter_and_tray | none | 7.4 h | 259 g |
| Jet planter | JetRain_v2_A2L_plate2_jet_and_canopy_by_object | none | 2.2 h | 65 g |
| Jet planter | JetRain_v2_A2L_test_kit | none | 1.8 h | 51 g |
| Pipe tower | fit_test_PETG_print_1x | 3: Bambu Studio warns: floating regions on pocket 1. Look 28.90 mm up at x 64, y 44 | 2.6 h | 64 g |
| Pipe tower | optional_net_cups_print_1x | none | 11.1 h | 285 g |
| Pipe tower | plate01_pockets_print_2x | 3: Bambu Studio warns: floating regions on pocket 1. Look 28.90 mm up at x 21, y 44 | 13.0 h | 282 g |
| Pipe tower | plate02_shower_lid_foot_collar_print_1x | none | 6.5 h | 258 g |
| Pipe tower | plate03_drill_guide_print_1x | 3: Bambu Studio warns: floating cantilever on drill_guide 1. Look 97.30 mm up at x 104, y 160 | 2.3 h | 74 g |
| Mary and Jesus | 0_face_test | 4: 10 N along z: weakest 1 mm in, 12.2 MPa, 1.1x margin (assumed knock at the top: give the real load with --load), needs 2x | 2.9 h | 38 g |
| Mary and Jesus | 1_faces | 4: 10 N along z: weakest 3 mm in, 134.8 MPa, 0.1x margin (assumed knock at the top: give the real load with --load), needs 2x<br>6: 6 h 22 min, 88 g, 320 layers, 4 colours, 138 changes on 113 layers, 55.3 g wasted on colour changes. One colour: 2 h 44 min, 33 g. waste is over half the weight of the part: print several at once or cut the colour layers | 6.4 h | 88 g |
| Mary and Jesus | 2_hands_feet | 4: 10 N along z: weakest 1 mm in, 143.5 MPa, 0.1x margin (assumed knock at the top: give the real load with --load), needs 2x | 1.5 h | 15 g |
| Mary and Jesus | 3_jesus_hair | none | 1.4 h | 13 g |
| Mary and Jesus | 4_gown | none | 3.6 h | 59 g |
| Mary and Jesus | 5_scarf | 4: 10 N along z: weakest 7 mm in, 365.4 MPa, 0.0x margin (assumed knock at the top: give the real load with --load), needs 2x | 5.1 h | 78 g |
| Mary and Jesus | 6_cloak_lower | none | 13.8 h | 376 g |
| Mary and Jesus | 7_cloak_upper | none | 6.0 h | 149 g |
| Mary and Jesus | 8_dress_lower | none | 5.1 h | 165 g |
| Mary and Jesus | 9_dress_upper | none | 6.9 h | 168 g |
| Mary and Jesus | 10_base_pins | 4: 10 N along z: weakest 3 mm in, 114.5 MPa, 0.1x margin. Only 14 mm2 of plastic joins it there and 86% of that outline is empty: a hollow or crescent neck, so look inside (assumed knock at the top: give the real load with --load), n | 3.9 h | 174 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate1 | none | 4.3 h | 160 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate2 | none | 20.0 h | 1172 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate3 | none | 7.8 h | 402 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate4 | none | 10.7 h | 345 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate5 | none | 10.7 h | 345 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate6 | none | 10.7 h | 345 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate7 | none | 10.7 h | 345 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate8 | none | 12.3 h | 423 g |
| Grow tower | Sculptural_Tower_A2L_v5_plate9 | none | 9.0 h | 244 g |

### How to read the fails
- **Statue, line 4.** That line assumes a 10 N knock at the top. The face test passes at the 3 N used for it before (3.8x). Held by their pegs, the hands, feet and head pass; only the scarf's hanging tip stays under 2x (1.5x). Those sums are the statue's own, in its `checklist_reports/strength_where_held.txt`. They were not repeated today.
- **Doberman hook, held at its root and pulled where it hangs:** 2.4x at 2 kg, 0.96x at 5 kg. So 2 kg is fine, and 5 kg is past the limit we use for PLA. The dog's README says 5 kg is all right for a short time; by this sum there is no margin left.
- **Doberman, line 3.** Bambu Studio says one overhang can't be reached by its supports. A look through the printed lines on Dec 26 found nothing wide hanging in the air, so it may be small, but it still has to be found and fixed.
- **Not checked:** soft TPU parts (the pipe tower's seals), because the checker only knows PLA and PETG. The grow tower was checked from its one project file, not the eight separate files. The older X2D files were left out. The two new bathroom stations started today and have no files yet.

## Faults to pass to each design
| Design | What to fix |
|---|---|
| **Pipe tower** | The pocket has two small patches that start in mid air at 28.9 mm (3.3 mm2 each), and two overhangs at 64.5 mm reaching 7.5 mm. It is on the pipe fit test, the piece to print first. The drill guide has a thin overhang at 97.3 mm reaching 7.6 mm. Its tracker entries say all lines pass and give PrusaSlicer hours |
| **Biscoff sign** | The joint's pocket has a flat roof 18 x 24 mm, open on one side, up to 9 mm from support, at 2.7 mm up. It is on the test piece and the full plate. All four files still name the Bambu A1 (waiting on Stefan's yes) |
| **Doberman** | One overhang its supports can't reach. The file still names the Bambu A1 (waiting on Stefan's yes). Correct the 5 kg line. Real slice 11 h 40 and 193 g, but the tracker says 7 h 19 and 143 g |
| **Doberman, Mary and Jesus** | Some build scripts read files that are not in the design's folder and that no script there plainly makes. Save them, or the design can't be changed later |
| **ADHDme badges** | The Dec 23 files pass, but the live logo has changed since. That redesign is already under way |
| **Badges, Biscoff** | The tracker still shows PrusaSlicer hours. The table above has the real ones |
| **AirPods jet, planter** | Tracker updated Dec 28. Their files hold shapes only, so the table above used Bambu's plain 0.20 mm preset with 2 walls. Sliced as they are meant to print: planter plate 1 with 3 walls 7 h 57 and 305 g, test kit 1 h 57 and 58 g, painted jets at 0.12 mm 2 h 28 and 33 g. Saving the wall count and layer height in the files would stop them being printed wrong |

## Which skills and repos were really used
| | What | Where |
|---|---|---|
| Did the work | Python with trimesh, manifold3d and shapely; Blender | every design |
| Did the work | Bambu Studio slices, `check_design.py` | every design since Dec 26 |
| Helped once or twice | `bambu-studio-ai` (project template), `blender-skills` and `mesh-repair` (Doberman), `text-to-cad` (to check our strength sums) | |
| Only tried on a sample clip | `parametric-3d-printing`, `print3d`, `print3d-kit` | |
| Tried, in no design | BumpMesh, Kromacut | |
| Never used | `build123d-mcp`, `gridfinity`, both `openscad` skills, `3d-printing-bambu`, `orcaslicer-mcp` | |
| Listed a file's contents, nothing more | Reverse Engineer Anything | Biscoff |
| **Not run** | GPTHero (waiting on Stefan's yes) and impeccable's checker program. A safety check stopped both. impeccable's written advice was read and followed by hand | |

**3D Builds page:** judged from its own description, not tried. It lets Stefan turn a part round, load it where it is held and change sizes. It suits brackets, clips and adapters, not figures or textures, and it does not know A2L colours, waste or time. Try it once on the next such part.

## New automatic checks, each proven on a broken example
1. Any Bambu Studio warning fails, with the place to look.
2. Every plate of a big project can be checked, and an empty plate stops it.
3. A part can be held and pushed where it really is.
4. A hollow neck or closed hollow is named.
5. A colour thinner than one print line is caught even on a solid base.
6. Off-centre logos are measured.
7. Tools for fit while sliding in, for the nearest Bambu filament to a colour, and for sources nobody saved. The last one has no broken example in the self test.

`selftest.txt` holds the run: "checker proven". While testing, the self test caught a fault in the new held-and-pushed check, which is fixed.
