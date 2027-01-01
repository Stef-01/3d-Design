# ADHDme jacket patch (Bambu Lab X2D)

Source logo: the site header logo from github.com/Stef-01/revamped-adhd.me (`assets/logo.png`, vector copy `emails/care-network-weekly/assets/logo/adhdme-logo.svg`). Used as-is, not redrawn.

## Files
- `ADHDme_patch_X2D_6colour.3mf` - full brand colours. One object, six named parts, already set to filament slots 1-6.
- `ADHDme_patch_X2D_4colour.3mf` - fits one AMS: overlap prints black, "me" prints magenta.
- `stl/` - one STL per colour part, if you'd rather build the object yourself.
- `preview_patch.png`, `preview_closeup.png` - colour renders.
- `src/` - build, render and 3MF scripts, the logo, and `report.json` (printability numbers).

## Size and build
- 96 x 28 mm pill, 2.0 mm thick: 1.2 mm white backing (top edge 0.4 mm chamfer) + 0.8 mm raised logo.
- Logo 82 x 15.5 mm, at least 6.1 mm from the edge.
- Prints face up. The back is the first layer, dead flat, for gluing.
- 0.2 mm layers: 6 white layers, then 4 colour layers. ~4.4 g PLA.

## Filament slots (6-colour file)
| Slot | Part | Brand hex | Closest Bambu PLA (Bambu Studio colour table) |
|---|---|---|---|
| 1 | Base | #FFFFFF | PLA Basic Jade White / PLA Matte Ivory White |
| 2 | Teal circle | #0088B0 | PLA Matte Marine Blue (#0078BF) or PLA Basic Cyan |
| 3 | Magenta circle | #D6006D | PLA Basic Magenta (#EC008C) |
| 4 | Overlap | #471450 | PLA Basic Indigo Purple (#482960) |
| 5 | ADHD | #1C1C1C | PLA Basic Black |
| 6 | me | #9C2356 | PLA Matte Plum (#950051) |

X2D feeds: one AMS 2 Pro (4) + the two external spools (one per nozzle) = 6, or two AMS units.

## Printing
1. Set up 6 filaments in Bambu Studio first (sync the AMS), then open the 3MF. Parts keep their slot. If a part shows slot 1 because fewer filaments were set up, reassign it in the object list; part names say the colour.
2. Printer X2D 0.4, process 0.20mm Standard @BBL X2D, textured or smooth PEI. Keep the prime tower on.
3. Optional: ironing on the top surface for a smoother logo face.

## Attaching
Glue the flat back to the hook side of sew-on Velcro (not the self-adhesive kind) with a flexible contact adhesive such as E6000. Scuff the back lightly with 240-grit first. Sew the loop side onto the jacket.

## Checks run here
- Parts watertight, no overlap between colour bodies, union watertight.
- At a 0.42 mm line width, at most 0.31% of any colour region is unreachable (the thin tips of the overlap lens); white gaps 0.01%.
- PrusaSlicer 2.7 slice of the merged patch (X2D-sized generic profile, 0.2 mm): 10 layers, 4.41 g, ~10 min single-colour. Each colour part sliced on its own into 4 layers with extrusions.
- Not run: Bambu Studio itself (can't be installed on this cloud machine), so colour-change time and purge weight come from Bambu Studio when you slice.
