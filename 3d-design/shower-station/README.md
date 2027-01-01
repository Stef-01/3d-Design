# Shower station: the smooth ledge

One smooth, plain ledge for the shower, with no ribs, so it wipes clean. It seats shampoo and conditioner (big Kmart dispensers), body wash (Medicube Red Acne Body Wash 400 g, own bottle) and face cleanser (100 ml Kmart OXX pump bottle), in that order from left to right. Two pegs underneath hold the hair scrubber and the body scrubber. A post at the right holds an exfoliating mitt open, cuff down, so it drips and dries.

**If you already started the ribbed plate 1, let it finish.** These parts are the same in both files: the three rings, the pin hole slice, the glue test piece, the 3 pins and the 11 feet. The post socket fits the same post. From the new plate 1 you then only need the smooth **Mitt post** and, to prove the new seats, **Shampoo seat front** and **Cleanser seat**. Delete the rest before slicing. Don't print the ribbed plate 2.

**State:** drawn and checked on the computer. Nothing is printed, so nothing here is proven yet. Print plate 1 of `print_files/Shower_station_smooth_A2L.3mf` first.

## Brief
- **Printer:** Bambu Lab A2L Combo, 0.4 mm nozzle, bed 330 x 320 x 325 mm.
- **Use and load:** in the shower, 2.9 kg with everything full and wet; a firm 6 kg press on a pump; 10 kg tugs on a peg.
- **Size:** 54 cm wide, 9 cm deep, 35 cm from the bottom edge to the top of the mitt post. The scrubbers hang below that. Leave room above the pumps to lift the bottles out.
- **Form:** one smooth, plain body with a flat front, soft edges, smooth seats and wide drains. Stefan asked for no ribs on 29 December 2026, for the easiest cleaning. The names stand out 0.7 mm.
- **Colours and filament:** Bambu PETG Basic, white, with the names in dark brown (#4F2C1D, a stand-in until the real spool is chosen).
- **Reference:** Stefan's messages of 28 December 2026, the ribbed pen holder file he sent, and the product pages under Sizes.

## Print
**One file has everything: `print_files/Shower_station_smooth_A2L.3mf`.** Open it in Bambu Studio, load white PETG as filament 1 and dark brown as filament 2, and print the plates in order.

| Plate | What's on it | Time | Weight | Colour changes |
|---|---|---|---|---|
| 1 Fit test - print first | Three bottle rings, real slices of the shampoo seat front, the cleanser seat, the post socket and a pin hole, a glue test piece. Also the mitt post, 3 pins and 11 feet, which are the real parts | 6.0 h | 197 g | 0 |
| 2 The ledge | Left and right halves, names in brown | 17.8 h | 600 g | 1 |

About 23.8 hours and 797 g in all. Bambu Studio gives no warning on either plate and no supports are needed. The hours come from the slicer, not from the real printer.

- **Why two plates:** the fit test has to be tried first, and the two halves fill the second bed.
- **Why it prints lying on its back:** no supports and one colour change. Upright, it needs supports under the whole length and dozens of colour changes, because the names would be spread over about 35 layers.
- **Keep the settings in the file.** Layers are 0.24 mm with 3 walls, and finer, 0.12 to 0.16 mm, where the surface slopes gently, so you feel fewer steps. The mitt post is 0.16 mm. Use a clean plate and dry PETG.
- **Snap out the thin H-shaped props** in the shampoo, conditioner and body wash seats after printing. They stand on a foot one line wide and only hold up the front wall while it prints. Pull them with pliers and scrape off any stub. They also block the drains until they're out.
- With the props, the front walls are printed across gaps of about 23 mm, apart from a 2 mm strip along each seat floor. They can still sag a little. If a bottle feels tight, scrape the front wall inside the seat.

### What the fit test tells you
1. **Rings:** the bottles should drop through with a little play. If one jams, measure its widest point and change its size in `flow/src/` before plate 2.
2. **Shampoo seat front:** this is the hardest spot to print. The props snap out cleanly, and the inside of the front wall is flat, with no loose strands.
3. **Cleanser seat:** the bottle stands level, and water poured in runs out of the bottom.
4. **Post socket:** the mitt post slides all the way in by hand.
5. **Pin hole:** a pin pushes in firmly without a hammer.
6. **Glue piece:** see below.

**Don't print plate 2 until these pass.**

## Put it together
1. Dry fit the two halves with the 3 pins. The joint sits between conditioner and body wash. The outer edges close up tight, and a hidden groove 3 mm inside the joint takes the sealant.
2. Take them apart. Fill the hidden groove in the right half with white sealant, put a little on the pins, push the halves together on a flat table, back down, and wipe what comes out flush with a wet finger, so there's no groove left to hold soap.
3. Put sealant in the post socket and push the mitt post down until it stops. Leave the small drain at the bottom clear, and wipe the seam round the post flush too.
4. Leave it flat for 2 days.

## Put it up
Pick a spot out of the direct spray. Glue only to sound, glazed tile or glass. Not to paint, plaster or old silicone.

**Glue:** a flexible polyurethane sealant and adhesive for wet areas, Sikaflex 11 FC type. The maker lists good grip on ceramic tile and glass, and glazed tile needs a light rub with abrasive first. The maker does not list PETG, so do this test first.

**Glue test, before plate 2 goes up:** push two of the spare feet into the glue test piece, put a bead in each channel, press it onto a spare tile and leave it a week. Then hang a full 2 litre bottle (2.1 kg) from it for a week, and wet it daily. If it slips or peels, don't glue the ledge up.

1. Push the 9 feet into the 9 round holes in the back. They hold it 1.5 mm off the tiles, so the glue can set and water can run out behind.
2. Rub the tile and the channels with fine abrasive, wipe both with isopropyl alcohol and let them dry.
3. Put one upright bead in each of the 22 channels, about 5 mm proud. Upright beads don't trap water.
4. Press it on until the feet touch. Check it's level, using the band with the names. Tape it for a day.
5. **Wait 7 days before you put anything on it, and keep it dry for the first 2.**
6. After the 7 days, run a thin bead of mould-resistant bathroom silicone along the top edge and both ends, where the ledge meets the tile. Leave the bottom open. Soap then can't get in behind it, and any water that does can run out.

**Screws are the stronger choice.** There are 4 holes in the back for 4 mm stainless countersunk screws. They stop 1.6 mm short of the seats, so the seats have no open holes. To use them, drill through from the back with a 4.5 mm bit, then open the last bit from the front with a 10 mm bit. In a shower, a hole can go through the waterproof layer behind the tile. In a rental, or if you don't know what's behind the wall, have a tiler or builder do it and seal each hole. Leave the feet out with screws.

**If the glue lets go, the whole ledge falls, 2.9 kg with full bottles.** Don't hang it over a baby bath or where someone sits. Every few months, pull gently at the top edge. If it moves or a bead has lifted, take everything off and redo it.

**To take it down:** saw through the beads with fishing line or thin wire, then scrape off the rest.

## Use and clean
- Every bottle lifts straight up. Nothing sits over a pump.
- Pull the mitt over the post, opening down.
- **Weekly:** lift the bottles out, rinse with the shower head, and wipe the front, the top and the seats with a soft cloth and dish soap or mild bathroom cleaner. A bottle brush goes straight through the drains. Don't use scouring pads, acetone or strong solvents, because they roughen or cloud PETG and rough plastic holds soap.
- Printed plastic is never as slick as glazed tile. You'll still feel very fine layer lines.

## Sizes and where they come from
- Kmart dispensers and OXX bottle: product pages, as used in the skincare station. Not measured by hand.
- Medicube 400 g: 69 mm across and 185 mm tall with pump, from one shop's listing.
- Mitt 21.5 x 14.5 cm (Kmart OXX). Scalp brush 9 x 9 x 8 cm with an arched handle. Body scrubber about 12.5 x 11.5 cm with a hand slot. Shop sizes, not Stefan's own.

## What was checked, and the limits
| Check | Result |
|---|---|
| Names | Each centred on its bottle to 0.0 mm, same 8.4 mm capitals, one level line |
| Bottles | All four sit without touching the walls and lift straight up. 22 to 29 mm between bottles, nothing over a pump |
| Scrubbers | Come off after a lift of 2 to 4 mm |
| Standing water | None: 0.00 ml in every part |
| Hair scrubber peg, 10 kg down | 2.0 times stronger than needed, using about half of the filament maker's strength |
| Body scrubber peg, 10 kg down | 2.3 times |
| Front of the shampoo and body wash seats, 10 kg pull | 7.3 and 8.5 times |
| Mitt post, 3 kg pulled forward at the top | 2.2 times, bends 11 mm |
| Mitt post socket, same pull | 3.2 times |
| Glue at rest, full and wet | 4.0 kPa. Limit for years of load is 7 (a trade rule for silicone) |
| Glue, 6 kg press on a pump | 19 kPa. Limit for a short pull is 138 |
| Glue, 20 kg grab on the front | 54 kPa, or 109 with half the beads failed. Same limit |
| Each half on its own glue | Passes at rest, at 4.6 kPa. The worst grab, 20 kg on the right half alone, gets to 133 of 138, so do seal the joint |

- **Warm water:** Australian showers are kept to 50 C or less. PETG goes soft at about 68 C. Don't use boiling water or a dishwasher.
- **Three checks still fail:** a wall check, an overhang check and a slicer-readiness check mark the front walls of the seats as too wide to print across air, because they don't count the snap-out props. Bambu Studio and OrcaSlicer both slice it, and Bambu Studio gives no warning. The shampoo seat slice on plate 1 settles it.
- **Not checked:** real glue on real PETG, years of shampoo on PETG, the real bottles, a print of any part.

## Files
- `print_files/Shower_station_smooth_A2L.3mf`: the only file to print.
- `flow/pictures/`: front, angled and plate pictures.
- `checks/`: every result above, and the two skills checklists (`holder_route/SKILLS.md`, `water_route/SKILLS.md`).
- `flow/src/ledge.py` holds every size. `python flow/src/ledge_file.py print_files/Shower_station_smooth_A2L.3mf plates.png` (with H=0.8) writes the print file again. It needs `stl/glue_test_piece.stl`.
- `earlier/`: the first shape. Don't print it.
