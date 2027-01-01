# Mary and smiling baby Jesus, 45 cm statue

![The statue](pictures/print_ready/1_whole_statue.png)

Modelled from Stefan's picture, with two changes he asked for: Jesus is awake, looking at Mary and smiling, and Mary looks at him with love and worry together. 450 mm tall, base 223 x 186 mm. For the Bambu Lab A2L Combo, 0.4 mm nozzle, PLA.

**Nothing has been printed yet.** The sizes, fits, times and grams below come from the model and from real Bambu Studio 2.9.2 slices on Claude's cloud computer.

## Print in this order
Print the face test first. It is the real size, so it shows whether both faces read the way you want before the 54 hours of the statue itself. It is one colour, so the brows stand out and the pupils are cut in to show where they look.

| File in print_files/ | What | Bambu PLA colour | Time | Weight | Colour changes | Bambu Studio warning |
|---|---|---|---|---|---|---|
| 0_face_test | Both faces in their true places, plus the pin fit | Matte Latte Brown (any PLA works) | 2 h 51 | 38 g | 0 | none |
| 1_faces | Mary's face and Jesus's face, 4 colours | Matte Latte Brown, Matte Dark Chocolate, Matte Ivory White, Brown | 6 h 23 | 88 g | 138 | none |
| 2_hands_feet | 3 hands, 2 feet | Matte Latte Brown | 1 h 32 | 15 g | 0 | none |
| 3_jesus_hair | Jesus's curls | Matte Caramel | 1 h 24 | 13 g | 0 | none |
| 4_gown | Jesus's gown | Matte Ivory White | 3 h 37 | 59 g | 0 | none |
| 5_scarf | Mary's headscarf, plain gold | Gold | 5 h 07 | 78 g | 0 | none |
| 6_cloak_lower | Cloak, lower part | Cobalt Blue | 13 h 47 | 376 g | 0 | none |
| 7_cloak_upper | Cloak, upper part | Cobalt Blue | 5 h 59 | 149 g | 0 | none |
| 8_dress_lower | Dress, lower part | Brown | 5 h 08 | 165 g | 0 | none |
| 9_dress_upper | Dress, upper part | Brown | 6 h 51 | 168 g | 0 | none |
| 10_base_pins | Base, 8 pins (5 needed), Mary's hair | Matte Dark Chocolate | 3 h 54 | 174 g | 0 | none |

**Total without the test: about 54 h and 1.28 kg.** The longest single run is 13 h 47. Every file already holds its supports and settings; change nothing but the filament slots.

`5_scarf_leaves.3mf` is the same headscarf with rust leaves like your picture. It takes 22 h 49 and 299 g against 5 h 07 and 78 g, because it swaps colour 692 times.

## Why parts by colour
The statue needs seven colours and the AMS Lite holds four, so it can't be printed as two multicolour blocks. Printing each garment as its own one-colour part has no purge waste. Only the faces swap colours, because eyes, brows and lips are too small to be separate parts. The cloak and the dress are each two parts because the printer stops at 325 mm. Their seams sit at different heights (246 mm and 206 mm above the table) so that the joint is not weak in one place.

## Put it together
![The parts](pictures/print_ready/3_parts.png)

Try everything dry first. Use thin superglue or PLA glue only once it fits.
1. Push 2 pins into the lower cloak and glue the upper cloak on. Do the same with the dress and its 3 pins.
2. Slide the dress into the cloak from the front, then stand both in the pocket of the base.
3. Lower the headscarf from above.
4. Push Mary's hair and then her face into the scarf from the front.
5. Put Jesus together on the table: his right foot up into the gown first, then his left foot (the other way round they catch), then his hand into the sleeve, his head into the collar and his curls onto the back of his head.
6. Slide the whole child in from the front and slightly above, so he sits on Mary's left arm.
7. Mary's right hand goes on from the front. Her left hand goes on last, under his legs.

## Checked
- Every part was slid along its path in the model, in the order above (`checklist_reports/fit_check.txt`). Feet, hands, heads and hair go in without touching. The dress, the scarf and the gown brush the cloth behind them by up to 0.07 mm on the way in, less than a print line, so expect a light rub there. Gaps are 0.1 to 0.3 mm.
- The sliced outer lines of the faces were redrawn from the printer file, in filament colours: both expressions are there ([picture](pictures/print_ready/5_faces_plate_in_print_lines.png)).
- Jesus looks at Mary's eyes: their faces are about 7 mm apart on the print.
- The thinnest finger is about 2 mm.
- `checklist_reports/` holds the nine-line design checklist for every plate: size, closed solid, walls and overhangs, moving bed and saved-for-the-A2L pass on all eleven.
- **Colour waste, line 6, fails on the faces plate:** 55 g of its 88 g is purge, and the colours add about 3 h 40. Making the hair separate parts and Jesus's head solid already cut this from 14.4 h and 181 g. Printing the faces in one colour and painting eyes, brows and lips by hand takes 2 h 44 and 33 g.
- **Strength, line 4, fails on four plates:** faces, hands and feet, scarf, and base with pins. That line pushes each loose piece sideways from its lowest point on the plate, which is not how these are held. So each was also worked out where it is really held (`checklist_reports/strength_where_held.txt`), and 2 times margin is the target:
  - Hands and feet, 300 g sideways at the fingertips or toes, held by their pegs: 2.1 to 3.8 times. Pass.
  - Jesus's head on its neck, 300 g at the top: 4 times. Pass. In the first files the neck was hollow and would have snapped; it is now solid, with a 10 mm peg.
  - The whole statue, glued, 1 kg sideways at the top: far over 2 times. Pass.
  - **The scarf's thin hanging tip, 500 g: 1.5 times. Fail.** Lift the scarf by the top of the head, never by the tip. Once on, the tip lies against the cloak.
  - The cloak, dress and gown pass the line itself, at 1 kg with at least 6 times margin.

## Not checked
- A real print. Fit, colour and how the faces look in plastic are only known after the test.
- The filament colours were matched to the picture by measuring it against Bambu's colour list, except the skin, picked by eye from renders. Check stock before you plan around a colour.

## Where the shapes come from
- Heads: ICT-FaceKit (USC, MIT licence), reshaped to a baby for Jesus. Bodies, hands and feet: MakeHuman (CC0). Hair, faces' expressions, clothes, cuts and base: made here, the clothes by cloth simulation in Blender.
- The picture is a version of Roberto Ferruzzi's painting Madonnina (1897).
- Source is in `src/`. To change Mary's expression, edit the `MARY` line in `src/scene.py` and rebuild only her face and hair.
