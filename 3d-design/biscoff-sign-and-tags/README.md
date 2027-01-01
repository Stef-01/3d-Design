# Biscoff sign and collar tags, v2 (red, white and pink), for the Bambu Lab A2L Combo

One plate holds the sign, both tags and two small stand feet. Nothing has been printed yet: every number below is calculated. The first version (black, cream, brown) is in `v1_black_cream_brown/`.

| | Size | Notes |
|---|---|---|
| Sign | 444 x 171 x 6.2 mm | Red bone-shaped board, white name 341 mm wide, two halves that lock from behind |
| Bone tag (Milo shape) | 43 x 82 x 4.2 mm, 11 g | Same design as the sign, on both sides |
| Paw tag (Luna style) | 57 x 64 x 5.4 mm, 13 g | Raised pads and name on the front, phone number on the back |
| Whole plate | about 6 h 32 min, 212 g | 10.8 g of that is purge, 27 colour changes on 24 layers |

Time, grams and purge are PrusaSlicer estimates with Bambu's A2L numbers. Bambu Studio has the final figure.

**What limits the sign:** the two halves stand side by side and fill the 330 mm width of the bed. The first version was 554 x 153 mm, so the bone shape costs about 20% of the width and adds 18 mm of height.

## What matches the pictures and what doesn't
- Taken straight from your Biscoff picture: the puppy's face and the paw over the i (`src/trace.py`), and the red and white scheme.
- Changed on purpose: the lettering, the board shape and the Lotus badge. In red and white, the original lettering is the biscuit company's logo, so the name is in a flowing script instead.
- Paw tag: Luna's proportions, raised white pads, white name on a raised pink edge, ring on top. Bambu's nearest PETG pink (Hot Pink) is a little more purple than the photo.
- Bone tag: Milo's shape and raised letters. The hole moved from one knob to the centre line, because in one knob the tag would hang about 17 degrees off straight.

## Print
1. Load Bambu PETG Basic: slot 1 Red, slot 2 White, slot 3 Hot Pink. The files pin each part to those slots.
2. Print `print_files/0_test_piece.3mf` first (about 46 min, 17 g, pink and white only). It has the ring loop with a strip of lettering, the bone's puppy face, and the sign joint.
3. Then `1_full_plate.3mf`, on a clean textured PEI plate. `2_bone_tag_only.3mf` (29 min, 12 g) and `3_paw_tag_only.3mf` (35 min, 12 g) reprint one tag.
4. Sign: lay both halves face down and press the right half's four keys into the left half from behind, with a little superglue or epoxy. A thin straight seam shows on the front between the c and the o.
5. Hang it by the two holes in the upper knobs, 380 mm apart (screws up to 4 mm, or a cord), or push the feet onto the two lower knobs and stand it up.

## How the tags hang centred and read from both sides
- A tag on one ring turns until its weight is straight below the ring, so both holes sit on the centre line. Calculated sideways tilt: 0.0 degrees for the bone, 0.2 for the paw. The raised fronts tip them forward by 0.6 degrees at most.
- The weight sits 31 to 33 mm below the ring, so the tag swings back after a knock.
- The back is flush, set 0.6 mm (three layers) into the face on the bed. The front stands 0.8 mm proud on the bone and up to 2 mm on the paw. Both sides are the right way up when the tag flips.
- Linked rings sit at right angles to each other. If the collar's ring lies flat on the chest, use one split ring. If it stands out edge-on, as in the Luna picture, clip the tag straight on or use two.
- A 13 g tag is too light to stop the collar itself sliding round the neck.

## Material
- PLA softens at about 54 to 60 C, so a hot car can bend it. One maker's PETG data sheet gives about 75 C.
- One maker wore five materials on a Labrador, one tag of each: PLA cracked at a corner after 47 days, PLA+ cracked at the hole after 78, PETG and TPU passed 90. It is a small test, not proof.
- Raised letters scuff before flush ones. The number is on the flush side.
- PETG is not a chew toy. If it cracks, take it off. Keep the microchip and a metal tag as the backup.

## What was checked
- Pre-print checklist on all four print files: the six automatic lines pass. Lines 7 (looks right) and 8 (test piece printed) are yours.
- Loads used: 5 N on the full plate and the test piece, 10 N on the tags, pushing sideways. The first try of the ring loop and the sign joint missed the 2x target, so both were made bigger.
- Pull on the ring hole, stress simulation at 100 N (about 10 kg): 12 MPa in the paw and 9 MPa in the bone, against 35 MPa assumed for PETG. That puts the calculated breaking pull near 300 N. The 35 MPa is our own cautious guess.
- Joint: halves do not touch when closed, slide in freely from behind, and catch after 0.22 mm of pull.
- Smallest details: under 1% of every coloured area is thinner than one nozzle line. The puppy's eyes and brows on the bone tag were thickened to print, and are still the likeliest thing to come out soft.
- REA (Reverse Engineer Anything) listed what is inside the full plate file. It inspects files, not pictures, so it had no part in the colours or the shapes.

## Changing it
`python src/build.py --phone "xxxx xxx xxx" --out FOLDER` rebuilds everything. The number is not stored in the code. Checks: `src/checks.py`, `src/balance.py` (needs gmsh and scikit-fem). Script: Pacifico. Digits: M PLUS Rounded 1c. Both are free fonts under the SIL Open Font License.

## Sources
- Tag materials and the 90-day Labrador wear test: https://tagback.org/blog/best-filament-pet-tag
- Hole size, material around it, tag sizes for large dogs: https://www.namestl.com/pet-tag-generator
- Text on both faces, 1.5 to 4 mm thickness range: https://makerworld.com/en/models/1532680-customizable-pet-tag-generator-parametric-model
- Setting text flush into a face-down print: https://forum.bambulab.com/t/make-flush-prints/236241
- Pendants that flip, low weight, balance: https://www.ganoksin.com/article/design-considerations-pendants/ and https://orchid.ganoksin.com/t/something-to-stop-pendant-from-flipping-over/45225
- The hanging and ring-angle rules are plain mechanics checked against the three pictures, not a quoted source.
