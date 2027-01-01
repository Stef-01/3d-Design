# ADHDme badges, live brand, custard and lilac (v6, Dec 28 2026)

Nothing here has been printed. Every hour and gram is a real Bambu Studio 2.9.2.65 slice for the A2L.

## Brief
| | |
|---|---|
| Printer | Bambu Lab A2L Combo, AMS Lite (4 slots), 0.4 mm nozzle, textured PEI |
| Use and load | Badges glued to hook-and-loop backing for jackets and displays; one big badge on a Doberman's vest. Only light knocks, plus bending round a dog's ribs |
| Size | 88 mm round, 100 x 34 capsule, 44 mm butterfly, 76 mm tagline round, 78 x 24 pill, 120 mm round; dog badge 220 x 150 (vest panel size not known yet) |
| Form | Not square (Stefan, Dec 23). Rounds, capsule, pill, butterfly; dog badge a squircle (Stefan, Dec 28: "Make it a squircle too instead", "For the badge on dog") |
| Colours | Stefan, Dec 28: "Make Adhdme ones all custard and lilac patches/dispalys". Plum letters and rim, purple butterfly, face custard or lilac |
| Filament | PLA. Closest filaments by measured colour (Jan 1 2027, see `pictures/closest_filaments_jan1.png`): custard Siddament Matte Pastel Yellow (maker FFFFBA, deltaE 5.4, no measured swatch, out of stock), lilac Siddament Matte Pastel Purple (measured CAA7DD, 7.8, in stock), with a custard outline round the butterfly; plum Bambu PLA Basic Indigo Purple (maker 482960, 8.3, no measured swatch), purple Siddament Matte Purple (measured 6A50A3, 6.5, out of stock). Bambu Lilac Purple and Bambu Basic Purple measure much further off than their maker colours (15.7 and 17.2). No filament matches any of the four under 5, so every colour will look a little different from the site |
| Reference | adhdme.au opened Dec 28 in the cloud browser (src/live_site_2026-12-28.jpg); logo.svg and colours from the site's brand pack in the repo |

## Files
- `promo_pack/ADHDme_PROMO_PACK_custard_lilac_A2L.3mf`: the print file. Plate 1 test piece (print first), plate 2 the pack, plate 3 the two dog badges.
- `promo_pack/dog_badge.scad`: OpenSCAD file with sliders for the dog badge size (width, height, curve, thickness). Matches the print file's dog badge within 0.3% in raised area.
- `promo_pack/SKILLS.md`: the badge route from the checklist and what each skill showed.
- `pictures/`: closest filaments beside each brand colour (closest_filaments_jan1.png), spool comparison, set in both colours, dog badges on a Doberman, squircle curves, the pack plates.
- `src/`: brand.py (logo from logo.svg), family.py (every badge), pack.py (nesting and the project file), pictures.py, plate_pic.py, build_badges.py (single badges).

## Numbers (Bambu Studio)
| Plate | Pieces | Hours | Grams | Colour waste |
|---|---|---|---|---|
| 1 Test piece | 2 colour swatches, smallest lettering in custard and lilac, dog-badge strip | 1.0 | 28 | about 4 g |
| 2 Promo pack | 17 badges, 9 custard and 8 lilac | 2.9 | 113 | 3.6 g |
| 3 Dog badges | 2 dog squircles + 2 rounds, 1 capsule, 1 butterfly | 2.7 | 115 | 4.3 g |

Colour waste is paid per layer, not per badge: one round alone wastes 1.0 g, a custard and a lilac round together 3.6 g, the full plate of 17 also 3.6 g.

## Decisions and what was tried
- Nesting: true-shape, 4.5 mm gaps, 120 orders tried; 70% of the free bed against 48% for rows of boxes.
- Plum body under a thin face layer saved only 0.4 g a plate and risks the plum showing through the pale top, so the body stays in the face colour.
- Face down on the plate: +6 min, +3.5 g and twice the colour waste per round, and the letters are no longer raised. Face up kept.
- Stacked copies would repeat the colour changes on every layer of copies, so no saving. Left out.
- The gap between the butterfly and the "e" on the capsule is 0.95 mm in the sliced file.
- Likeness of the printed logo against the live logo.svg: 96% (print3d).

## Assumptions
- Dog vest panel: not known; 220 x 150 mm assumed. Change it in dog_badge.scad or family.dog_squircle.
- Vests usually carry the loop side; the badge gets the hook side. I found no source that states this.
- PLA softens at about 55 to 60 C, so not for a hot car dashboard.

## Older files
`../v5_live_logo/` holds the Dec 23 badges with the old logo. Don't print them.
