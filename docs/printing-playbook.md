# Print playbook

Working rules for parts made on the Bambu Lab A2L. They are drawn from Alexandre Chappel's [Everything I know about 3D Printing](https://www.youtube.com/watch?v=gPW_mitgosw), checked against the printer's [specifications](https://bambulab.com/en/a2l/specs) and [FAQ](https://wiki.bambulab.com/en/a2l/manual/a2l-faq), and applied to the projects here. [PRINT_RULES.md](../skills/3d-design/PRINT_RULES.md) goes further on speed, watertight walls and multicolour parts, with numbers from real slices. Each number links to that moment in the video.

**Checked** marks a rule that `tools/print_check.py` tests. **Shape** marks one with ready geometry in `tools/fdm_shapes.py`.

## Where this repo differs from the video

| Tip | The video | Here |
|---|---|---|
| [#60](https://youtu.be/gPW_mitgosw?t=1736) | The captions say a 2 mm gap for a snug moving fit | Read as 0.2 mm. The captions appear to have dropped "0." and 2 mm would rattle. Measure with the fit coupon. |
| [#29](https://youtu.be/gPW_mitgosw?t=785) | PETG supports PLA, and the reverse | Not on the A2L. It has one nozzle, and the video itself limits this to multi-nozzle printers. Use a support filament made for the material. |
| [#7](https://youtu.be/gPW_mitgosw?t=234) | PETG is a bit more brittle than PLA | Treat PETG as the one that bends before it breaks. Published tests mostly show more stretch than PLA, with mixed impact results. PLA is stiffer. |
| [#6](https://youtu.be/gPW_mitgosw?t=214) | PLA is strong enough | True for bins, jigs and boxes. Use PETG for anything warm or under constant load, because PLA slowly creeps. The laptop dock stays PETG. |
| [#4](https://youtu.be/gPW_mitgosw?t=180) | Glue stick before every print | Textured PEI usually needs none. With PETG, a thin coat helps the part release. |
| [#8](https://youtu.be/gPW_mitgosw?t=253) | Dry filament on the heated bed | Fine for PETG. The A2L bed stops at 80 °C, too cool for ABS, which this open printer does not suit anyway. |
| [#57](https://youtu.be/gPW_mitgosw?t=1621) | 60-degree roof on teardrop holes | 45 degrees until an overhang test on this printer supports more. |
| [#30](https://youtu.be/gPW_mitgosw?t=819) | 0.75 mm lines from a 0.4 mm nozzle | Match the line to the wall first. Gridfinity walls are 0.95 mm, so 0.475 mm gives exactly two lines. Go wider only after a test print. |

## Before modelling

- **Look for an existing model first** ([#2](https://youtu.be/gPW_mitgosw?t=99)). Check its licence before publishing a remix.
- **Ask whether the print is the product or a tool for making it** ([#40](https://youtu.be/gPW_mitgosw?t=1094)). Moulds, router templates and drilling guides count.
- **Choose the print orientation first** ([#52](https://youtu.be/gPW_mitgosw?t=1409)). Layers pull apart more easily than they snap across, so run them along the load, never across a thin neck.
- **Plan for no supports** ([#55](https://youtu.be/gPW_mitgosw?t=1537)). Pick the bed face, keep overhangs within 45 degrees, and try turning the part before adding support. **Checked**
- **Keep parts blocky** ([#54](https://youtu.be/gPW_mitgosw?t=1475)). Ribs and pockets borrowed from injection moulding add slow walls and remove infill. In the video's comparison the plain block used the same material, printed faster and was stiffer.
- **Use PLA by default** ([#6](https://youtu.be/gPW_mitgosw?t=214)) and **PETG for heat, sun or sustained load** ([#7](https://youtu.be/gPW_mitgosw?t=234)). Anything fancier costs more and is harder to print ([#9](https://youtu.be/gPW_mitgosw?t=278)). Fibre-filled filament needs a hardened nozzle.
- **Use parametric CAD for functional parts** ([#39](https://youtu.be/gPW_mitgosw?t=1045)). Here that means Python with manifold3d, or OpenSCAD for Gridfinity.
- FDM is the right first printer ([#1](https://youtu.be/gPW_mitgosw?t=38)), which is settled here.

## Modelling

**Edges**
- Chamfer bottom edges. Never fillet them, because a fillet starts as a near-flat overhang ([#41](https://youtu.be/gPW_mitgosw?t=1130)). **Checked** **Shape**
- For a rounded look at the bottom, chamfer first and then fillet the chamfer's upper edge ([#42](https://youtu.be/gPW_mitgosw?t=1165)).
- Give visible parts small fillets on vertical edges and small chamfers top and bottom ([#43](https://youtu.be/gPW_mitgosw?t=1177)). Apply the fillets first so the chamfers flow around them ([#44](https://youtu.be/gPW_mitgosw?t=1194)). **Shape**

**Holes**
- Large side holes get a teardrop roof ([#57](https://youtu.be/gPW_mitgosw?t=1621)). Round is acceptable up to about 6 mm. **Checked** **Shape**
- A bolt hole above a nut pocket needs two one-layer bridging steps, so its first ring lands on plastic ([#58](https://youtu.be/gPW_mitgosw?t=1657)). The step must equal the layer height. **Checked** **Shape**
- Turn side nut pockets so two flats are vertical ([bonus](https://youtu.be/gPW_mitgosw?t=1698)). **Shape**
- Side holes print small. For a precise hole, model it 0.5 mm under and ream it ([#61](https://youtu.be/gPW_mitgosw?t=1800)).

**Joining parts**
- Use bought nuts and bolts before inventing a printed mechanism ([#47](https://youtu.be/gPW_mitgosw?t=1259)).
- Slide a square nut in from the side when the back is out of reach ([#48](https://youtu.be/gPW_mitgosw?t=1274)).
- Heat-set inserts suit hidden threads ([#50](https://youtu.be/gPW_mitgosw?t=1323)). Through-bolts and nuts are simpler.
- Keep tested hole sizes for standard hardware and reuse them ([#49](https://youtu.be/gPW_mitgosw?t=1291)).
- Align large glued parts with wooden dowels ([#45](https://youtu.be/gPW_mitgosw?t=1209)).

**Moving parts**
- Start at a 0.2 mm gap per side for a snug sliding fit. Sides need more than tops and bottoms ([#60](https://youtu.be/gPW_mitgosw?t=1736)).
- Thin printed sections can act as springs, clips and latches ([#59](https://youtu.be/gPW_mitgosw?t=1708)).
- Interlocked parts can print already assembled ([#62](https://youtu.be/gPW_mitgosw?t=1814)).

**Large or awkward parts**
- Print only the section that changed when testing a fit ([#46](https://youtu.be/gPW_mitgosw?t=1241)). The dock's plug gauge does this.
- Model breakaway supports for large thin shapes that sit badly on the bed ([#53](https://youtu.be/gPW_mitgosw?t=1452)).

**Text**
- For the crispest small text, print the surroundings first and let the letters be the gap, face down on the bed ([#63](https://youtu.be/gPW_mitgosw?t=1841)). Split the model before assigning colours.
- Labels can be printed too. The creator offers a free generator ([#51](https://youtu.be/gPW_mitgosw?t=1348)).

## Slicing

- Use the slicer the printer's maker recommends ([#10](https://youtu.be/gPW_mitgosw?t=316)), here Bambu Studio, with advanced settings on so imported profiles apply fully ([#18](https://youtu.be/gPW_mitgosw?t=479)).
- Select the profile for the actual spool ([#11](https://youtu.be/gPW_mitgosw?t=326)). Filament from the printer's own brand comes with tuned profiles ([#12](https://youtu.be/gPW_mitgosw?t=344)).
- **Layer height** ([#13](https://youtu.be/gPW_mitgosw?t=362)). Coarse layers cost little on vertical walls and show on curves. Adaptive layers give most of the quality for little extra time ([#14](https://youtu.be/gPW_mitgosw?t=407)).
- **Strength**. Add walls before infill ([#16](https://youtu.be/gPW_mitgosw?t=448)). Use 5% infill for decoration and 15 to 20% for working parts ([#15](https://youtu.be/gPW_mitgosw?t=444)). Use modifiers to thicken only around bolts ([#22](https://youtu.be/gPW_mitgosw?t=538)).
- **Line width** ([#30](https://youtu.be/gPW_mitgosw?t=819)). Make the wall a whole number of lines.
- **Nozzle** ([#17](https://youtu.be/gPW_mitgosw?t=457)). A 0.6 or 0.8 mm nozzle matters less on a fast printer like this one.
- **Supports** ([#23](https://youtu.be/gPW_mitgosw?t=553)). Use tree supports, except under a flat face directly above the bed, where normal supports set to snug work better. Paint them on by hand when only a few spots need them ([#25](https://youtu.be/gPW_mitgosw?t=593)).
- **Bridges** ([#24](https://youtu.be/gPW_mitgosw?t=575)). Short gaps need no support. PLA bridges best, so test PETG separately. **Checked**
- **Splitting**. Separate multi-part files into objects ([#19](https://youtu.be/gPW_mitgosw?t=505)). Cut parts that exceed the bed ([#20](https://youtu.be/gPW_mitgosw?t=517)) and add connectors to the cut faces ([#21](https://youtu.be/gPW_mitgosw?t=529)). **Checked**
- **Colour**. Text can be added in the slicer ([#26](https://youtu.be/gPW_mitgosw?t=603)). Put it on the top face only, because side text swaps filament on every layer. In the video's example that was 68 extra minutes against 12 ([#27](https://youtu.be/gPW_mitgosw?t=609)). One colour change can be a manual pause ([#28](https://youtu.be/gPW_mitgosw?t=761)).

## Printing

- Wash the plate with dish soap and water, then keep fingers off it ([#3](https://youtu.be/gPW_mitgosw?t=160)).
- Dry PETG and TPU before printing and store them dry ([#8](https://youtu.be/gPW_mitgosw?t=253)).
- Keep the room at 20 to 25 °C ([#34](https://youtu.be/gPW_mitgosw?t=915)). Bambu specifies 15 to 30 °C. An open frame feels every draught.
- Small footprint: add a brim ([#31](https://youtu.be/gPW_mitgosw?t=884)). Large flat part lifting at the corners: add brim ears ([#32](https://youtu.be/gPW_mitgosw?t=895)). **Checked**
- Clean brims off with a deburring tool ([#33](https://youtu.be/gPW_mitgosw?t=905)).
- Before relying on a limit, print a test for it in the same filament ([#56](https://youtu.be/gPW_mitgosw?t=1572)).

## When a print fails

Check adhesion before anything else ([#5](https://youtu.be/gPW_mitgosw?t=197)). Then:

1. **Spaghetti** ([#36](https://youtu.be/gPW_mitgosw?t=948)). Find the height where it failed. At the bottom, it did not stick. At an overhang, it needed support. At a random height, a corner lifted or the part shook loose, which is also adhesion.
2. **Gaps or thin walls** ([#37](https://youtu.be/gPW_mitgosw?t=1003)). If the speed is reasonable, suspect a clogged nozzle. Swap it, or clean it with a cold pull.
3. **Anything else** ([#35](https://youtu.be/gPW_mitgosw?t=928)). Print a Benchy. If it shows the same fault, the printer is at fault. If it is clean, look at the settings.
4. **Still not good enough** ([#38](https://youtu.be/gPW_mitgosw?t=1030)). Calibrate the filament and profile.

## Measured on this printer

Make the coupon with `tools/py tools/fit_coupon.py`, print it in the real filament and profile, and replace the blanks. Use these numbers instead of the video's once they exist.

| Filament | Snug sliding gap per side | Loose gap per side | 8 mm round side hole | Bridged nut pocket | Date |
|---|---|---|---|---|---|
| PETG | not printed | not printed | not printed | not printed | |
| PLA | not printed | not printed | not printed | not printed | |
