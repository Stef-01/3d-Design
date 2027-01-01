# AirPods Max stealth covers (chrome finish)

> **Print v4 (`v4_strap/`)**: just the jet on a slim strap, no cover, zero supports. v3 (`v3_sleek/`) is the full-cover version with fixed clips; the v1 and v2 clips fail the stress check. **v2 is in `v2_jet_ornament/`:** the jet itself as a raised chrome ornament that breaks past the cup edge. This file covers v1 (flat faceted covers), the fit routine and the chrome steps, which apply to both.

Snap-on covers for the two AirPods Max ear cups, styled on the faceted stealth jet reference and
designed to be painted mirror chrome. "AirPods Pro Max" was read as **AirPods Max** (Apple's over-ear
headphones); the electronics can't be printed, so this is a pair of covers for the real headphones.
The headband canopy is not covered in this version.

## Files

| File | What it is |
|---|---|
| `AirPodsMax_stealth_covers_X2D_plate.3mf` | Left + right covers on one 256 x 256 plate, clips down, ready to open in Bambu Studio |
| `AirPodsMax_fit_gauge_X2D_plate.3mf` | Three nested fit rings (about 15 min, 4 g). **Print this first.** |
| `stl/AirPodsMax_stealth_cover_left.stl`, `..._right.stl` | Covers, 88.4 x 97.4 x 19.5 mm each, one closed body each |
| `stl/AirPodsMax_fit_gauge_rings_x3.stl` | The rings as STL |
| `render_*.png` | Chrome renders on stand-in cups; `clay_render_hero_pair.png` shows the raw form |
| `src/params.json` | Cup size and fit settings. Edit, then run `src/build.py` and `src/print_check.py` |

## Design (what came from the jet)

- **Planform:** an octagonal chine (flat sides, 45 degree corners) rising to a delta-shaped top with a
  centre spine, so every surface is a flat plane. The nose points to the front edge of each cup;
  the right cover is the mirror image, so the pair reads symmetrical on your head.
- **Hero motif:** the ribbed turret disc from the jet's spine, recessed 1 mm, three concentric ribs and a
  hexagonal hub (the jet's hex panels, folded into one place instead of scattered).
- **Canopy:** an angular two-pane recess with a centre frame, 1 mm deep.
- **Intakes:** three slats each side, crossing from the top plane onto the side facets.
- **Panel lines:** two leading-edge seams from the canopy corners to the chine.
- No insignia, roundels or lettering.
- Restraint: one hero element, one secondary, two quiet details. Everything else is clean plane,
  because flat planes are what make chrome look good (each facet reflects a different tone).

Paint-safe detail sizes: no groove narrower than 0.9 mm or shallower than 0.6 mm; slats 1.2 mm wide
x 1 mm deep; gaps between the disc ribs 1.8 mm. Filler primer still softens the seams first, so keep
primer thin over the details (see step 4 below).

## Fit (read before printing the covers)

Apple publishes only the overall size (168.6 W x 83.4 D x 187.3 H mm, 386.2 g for AirPods Max 2) and
no ear-cup drawing, and I couldn't get any maker's measured cup file. So the cup size is a best
estimate held in `src/params.json`:

| Setting | Default | Meaning |
|---|---|---|
| `cup_w` | 83.0 | Cup front-to-back, across the outer face (Apple's 83.4 mm "depth" is this direction) |
| `cup_h` | 92.0 | Cup top-to-bottom (estimate) |
| `cup_r` | 27.0 | Corner radius of the cup outline seen face-on (estimate) |
| `roundover` | 2.0 | How far the cup's rounded outer edge falls in from its side wall |
| `clearance` | 0.30 | Gap per side between cup and pocket |
| `grip` | 0.5 | How far each clip bead presses into the cup side |

**Fit routine (15 minutes, saves a 4-hour misprint):**
1. Measure the aluminium cup with calipers: front-to-back across the face (`cup_w`) and top-to-bottom (`cup_h`), both at the widest point.
2. Print `AirPodsMax_fit_gauge_X2D_plate.3mf` and pop the three rings apart. Notches on the top edge: 1 = 1.75 mm smaller than the pocket, 2 = the pocket as designed, 3 = 1.75 mm larger.
3. Ring 2 should slide over the cup with a small, even gap. If it binds, or ring 1 also fits, or the corners gap, change `cup_w`, `cup_h`, `cup_r` to your caliper numbers.
4. Rebuild: `cd src && /opt/3d/venv/bin/python build.py && /opt/3d/venv/bin/python print_check.py` (rewrites the STLs and 3MFs). Renders: `/opt/3d/blender-venv/bin/python render_chrome.py`.

**How it holds:** two flexing clips (front and back edges, 34 mm wide, 1.6 mm thick, 10 mm deep) with a
rounded bead that grips the cup sides. There is no skirt on the top or bottom edge, so the Digital
Crown, the noise control button and the charging port stay clear. A strip of thin felt or 0.5 mm
silicone tape inside each clip protects the anodised finish and adds grip.

**Things I couldn't check:** the exact positions of the outward-facing noise-cancelling microphones on
the cups. Try Active Noise Cancellation and Transparency with the covers on before you paint. With
covers fitted, the headphones won't go into Apple's Smart Case.

## Printing on the X2D

Settings to set in Bambu Studio (the 3MF keeps your own printer and process presets):

- **Material:** PLA (Basic or Matte, not Silk: silk PLA's sheen fights primer). If a clip cracks, reprint in PETG.
- **Layer height:** 0.12 mm, or turn on variable layer height with smoothing. The top planes are shallow slopes, and stair-stepping is the thing chrome shows most.
- **Walls 3, top layers 5, infill 15% gyroid.**
- **Supports:** on, tree (auto). Every support sits under the pocket ceiling or the lip's underside, which face the cup and are never seen. On the X2D you can put "Support for PLA" in the second nozzle as the support interface for a clean pocket ceiling.
- **Brim:** 5 mm outer brim. The covers stand on their clip tips plus supports.
- **Orientation:** as placed in the 3MF (clips down, faceted face up, so no support ever touches a show surface).

**Slice check (no slicer here):** Bambu Studio and the other slicers can't be installed on this cloud
machine, so I sliced the meshes myself at 0.12 mm and checked every layer. Results (`src/print_check.json`):
watertight, one body per cover, 163 layers, no empty or broken layers, both covers fit the plate
together. The only sub-nozzle-width areas are the last half-millimetre of the spine's peak, which is
normal for any ridge. Estimated 15 g of filament per cover before supports. Open the 3MF in Bambu
Studio for the real time and filament numbers.

## Chrome finishing, step by step

Mirror chrome is a reflection of whatever is under it, so 80% of the work is getting a flawless
gloss black surface. Sources below.

1. **Clean up.** Remove supports and brim. Leave the inside alone except for sharp nubs.
2. **First sanding.** Sand the show faces with 220 then 320 grit on a flat sanding block, so the facet
   edges stay crisp. Don't round the chines. Dry sand, and keep the paper off the ribs and slats.
3. **Filler primer.** Spray 2 to 3 light coats of filler (high-build) primer. Let it dry fully
   (follow the can; about 2 hours between coats worked in Core Electronics' test). Sand between coats
   with 400 grit. Each round fills layer lines; stop when the facets look like smooth flat plates under a
   raking light.
4. **Protect the details.** For the last primer coat, mist only, so the disc ribs, seams and slats keep their
   edges. Clear any primer from the grooves with a toothpick before it dries.
5. **Final sanding.** 600 then 800 grit wet. Wipe with a tack cloth.
6. **Gloss black base.** This is what makes the chrome shine. Use the black your chrome maker specifies:
   Alclad Gloss Black Base under Alclad Chrome, Spaz Stix Ultimate Black Backer under Spaz Stix Mirror
   Chrome (Spaz Stix says other blacks can reduce the shine). 2 to 3 light wet coats, then let it
   cure fully, ideally a few days, because chrome laid over soft black goes dull.
7. **Chrome.** Several very light mist coats from 20 to 25 cm, building it up slowly. Stop as soon as it
   looks even; extra coats make chrome greyer, not brighter. Spaz Stix: recoat within 1 hour or after 24.
8. **Don't touch it.** Chrome paint marks with fingerprints for days. Leave it in a dust-free spot for at
   least 3 days before handling, and handle by the inside edges.
9. **Clear coat: a trade-off.** Most clears dull chrome. If you skip the clear you get the brightest
   mirror, but it wears where your hands touch it. Spaz Stix's own instructions say an outside-painted
   chrome needs a clear coat; their matching Ultimate Clear Coat for Mirror Chrome is the safest pick.
   Test on the fit-gauge ring first.
10. **Re-fit.** Paint adds thickness. Keep paint out of the pocket and off the inside of the clips (mask
    them with tape before step 3), so the fit you tested stays the same.

Test the whole stack on the fit-gauge rings or a spare print before the real covers.

## Sources

- AirPods Max size: [Apple AirPods Max 2 tech specs](https://apple.com/au/airpods-max/specs), [Dimensions.com](https://www.dimensions.com/element/apple-airpods-max-2020)
- Snap-fit printed covers exist: [Adafruit headphone accessories](https://learn.adafruit.com/3d-printed-accessories-for-headphones?view=all), [Printables slide-on cover](https://www.printables.com/model/509113-custom-airpods-max-headphone-cover), [MakerWorld snap-fit cover](https://makerworld.com/models/2062660)
- Chrome cup covers as a product trend: [Cordee Nebula Chrome AirPods Max case](https://www.cordeecases.com/products/nebula-chrome-airpods-max-case) (snap-on resin cup covers, armour-like chrome look), [ColorWare custom AirPods](https://www.macrumors.com/2025/02/11/colorware-blended-custom-airpods/)
- Chrome on 3D prints: [Core Electronics metal finishes guide](https://core-electronics.com.au/guides/3d-printing/metal-finish-3d-prints/), [Spaz Stix basic instructions (PDF)](https://cdn.shopify.com/s/files/1/0879/6966/files/SPAZ_STIX_PAINTS_BASIC_INSTRUCTIONS.pdf), [FineScale: mirror chrome needs a flawless gloss black](https://forum.finescale.com/t/help-with-mirror-chrome-finish/242105), [Model Cars Mag: Spaz Stix tips](https://www.modelcarsmag.com/forums/topic/47079-questions-about-spaz-stix-chrome-paint), [The RPF: chrome on printed parts](https://therpf.com/forums/threads/advice-for-chrome-spray-painting-3d-printed-plastic-parts.249485), [Hackaday: true mirror finish by silvering](https://hackaday.com/2021/12/25/3d-prints-with-a-mirror-finish)
