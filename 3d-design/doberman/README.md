# Doberman hanger: floppy ears + natural tail (Dec 20, 2026)

Source: Doberman.stl (a 420 x 38 x 173 mm leaping-Doberman coat hanger, watertight, normals were inside out).

Changes: cropped ears cut off above the skull and replaced with folded drop ears (2.5 mm thick, fused to the cheeks);
docked tail stub removed and a 92 mm natural tail added (12 mm at the root, 4.6 mm at the tip, gentle rise then level).
Rest of the dog untouched. Every output is one closed, manifold solid.

Bambu Lab X2D plate is 256 x 256 mm, so the 420 mm hanger can't print in one piece at full size.
- Doberman_hanger_onepiece_74pct.*  - one plate, scaled to 74% (310 mm long), laid on its side, rotated diagonally.
- Doberman_hanger_fullsize_plate1_front.3mf / plate2_rear_and_pins.3mf - full 420 mm, split behind the hook at the loin,
  two 4.35 mm pin holes; print the 2 pins (4.0 x 19 mm) and glue with CA or epoxy.
- Doberman_refined_fullsize_unsplit.stl - the edited model at original size and orientation.

Print: lying on its side (layers run along the hanger, so the hook and legs are strong), 0.4 mm nozzle, PLA,
0.20 mm layers, 3 walls, 15% gyroid, tree supports (auto, 45 deg), 5 mm brim.
The 3MF files hold geometry only: in Bambu Studio pick the X2D 0.4 profile and turn on tree supports.

Rough PrusaSlicer 2.7 estimates with an X2D-sized bed (Bambu Studio was not available here; its numbers will differ):
- one piece 74%: 3h18m, 72 g PLA, supports ~10% of material
- full size: front 4h29m / 102 g, rear 2h08m / 48 g, pins 5 min, supports 7-12%

src/ holds the scripts and settings used.

## v2 (Dec 20, 2026): matched to Stefan's reference image
- v2_reference_match/: cropped upright ears and stub tail, as in the image. The side outline was warped to the
  reference (98% outline overlap at the same angle), ears lengthened and slimmed to match, a 0.8 mm muscle and paw
  relief added from the image's shading, plus the ring at the hook base. Width grew from 38 to 46 mm with the bulkier body.
  One piece fits at 78% (326 mm): about 5h07m, 103 g. Full size, two parts: about 9h11m, 192 g.
- v2_floppy_ears_long_tail/: same reshape applied to the floppy-ear and natural-tail edit. One piece at 73% (306 mm):
  about 4h35m, 91 g.
- v2_compare_side_vs_reference.png, v2_views_3d.png: renders.
- The v1 files in this folder (original proportions) are kept unchanged.

## v3 (Dec 20, 2026): final, Stefan's pick
- v3_final_floppy_biscoff/: the reference-matched body with floppy ears and the natural tail rebuilt on the reshaped
  head and rump (fixes the squashed ear), ring at the hook base, and "Biscoff" engraved on the belly underside
  (DejaVu Sans Bold, 6.8 mm letters, 0.8 mm deep, strokes 1.3 to 1.6 mm; at 74%: 5 mm, 0.6 mm, 1.0 to 1.2 mm).
- Lying on its side, the belly is a vertical wall, so the letters print without supports inside them.
- Main file: Doberman_Biscoff_onepiece_74pct.3mf (312 mm), about 4h49m, 95 g. Full size two-part: about 9h34m, 197 g.

## v4 (Dec 20, 2026): classy italic engraving (current main)
- v4_final_biscoff_italic/: same model as v3, with "Biscoff" in Playfair Display Italic (black weight, from Google Fonts,
  OFL licence). Full size 41.6 x 11.7 mm, 0.8 mm deep; at 74%: 31 x 8.7 mm, 0.6 mm deep.
- Hairlines thickened (only the thin parts) to at least 0.56 mm at 74% so the 0.4 mm nozzle prints them; about 9% of the
  letter area was added, so the font keeps its look.
- Alternatives with the same treatment: alt_cormorant (Cormorant Garamond Bold Italic, 26% thickened, smaller),
  alt_greatvibes (Great Vibes script, strokes had to be doubled, smallest and most crowded).
- preview_font_options.png compares the three; preview_final_biscoff_italic.png shows the main file.

## v5 (Dec 22, 2026): sleek and stress-tested (current main)
- v5_sleek_tested/: v4 with light Taubin smoothing (10 passes) for a cleaner finish; the hook keeps its original round section.
- Checks: watertight, one body, 0 self-intersections (MeshLab), mesh-repair check (no defects; its own self-intersection
  test is limited), bambu-studio-ai analyze (build volume, walls, floating parts pass; overhangs and bed contact flagged).
- The Bambu skill's safe X2D area is 225.5 x 246 mm, so the one piece is now 71% (299 mm); v4's 74% was too wide for it.
- Load check (PLA, layers along the rod, 35 MPa short term, 12 MPa left hanging):
  hook full size 2 kg 8.4 MPa pass, 5 kg 20.5 MPa short term only; hook 71% 1 kg 8.3 MPa pass, 2 kg 16.5 MPa short term
  only, 5 kg 40.5 MPa fail; legs, glue joint, pins, ears and tail all pass with wide margins.
- Hook opening: 38.9 mm full size, 27.7 mm at 71% (fits 25 mm rails, not 32 mm).
- Test pieces at 71%: test_hook_71pct (12 min, 5 g), test_lettering_71pct (17 min, 7 g, text on an upright wall as in the
  full print; the slicer resolves the letters on every layer they cross).
- PrusaSlicer 4 walls, 30% infill: one piece 5h19m, 107 g; full size 12h26m, 257 g.

## v6: Bambu Lab A2L Combo (Dec 22)
Folder: a2l_combo/. X2D files in v5_sleek_tested/ are unchanged.
- A2L build area 330 x 320 x 325 mm. Full 420 mm needs about 332 x 321 mm lying down, so full size still needs the v5 two-part split (those parts fit the A2L as they are).
- Largest one piece: 91.5% (384 mm long), rotated 139.5 deg on the plate, with a 5 mm brim and a 40 mm purge tower in the bottom-left corner.
- Load at 91.5% (PLA, hook lever 29.3 mm, neck 8.4 mm): 1 kg 5.0 MPa, 2 kg 10.0 MPa (fine long term), 5 kg 24.5 MPa (short term only). Hook opening about 35.6 mm.
- Three versions, all watertight, one body each colour:
  1. One colour: Doberman_Biscoff_A2L_92pct_onecolour (.stl/.3mf), engraved Biscoff.
  2. Lettering only: black dog, tan Biscoff inlay 0.9 mm deep. Doberman_Biscoff_A2L_92pct_lettering-only (.3mf + black/tan STLs).
  3. Full markings: black body, tan muzzle/cheeks, brow dots, forechest, socks, under-tail, tan Biscoff. Doberman_Biscoff_A2L_92pct_multicolour (.3mf + black/tan STLs).
  In Bambu Studio, open the .3mf and say yes to loading it as one object with several parts, then set part colours.
- Slicer estimates (PrusaSlicer 2.7 with a custom A2L-sized PLA profile, 0.2 mm, 4 walls, 30% gyroid, organic supports; not a Bambu profile; purge volumes assumed 400 mm3 black to tan, 180 mm3 tan to black; filament swap time not counted):
  | version | time | total g | purge tower g | colour swaps |
  |---|---|---|---|---|
  | one colour | 9h54m | 202 | 0 | 0 |
  | lettering only | 10h54m | 214 | 12.5 | 54 |
  | full markings | 13h05m | 253 | 46.5 | 203 |
  Add about a minute per swap for the AMS Lite (assumption), so roughly 12 h for lettering only and 16-17 h for full markings. Bambu Studio's default purge amounts are often higher, so full markings may waste up to about 90 g.
- Colours are assumed (black and tan). PrusaSlicer project files with the colours assigned are included for reference.
- Renders: preview_A2L_multicolour.png, preview_A2L_lettering_only.png, preview_A2L_plate.png.

### v6.1 (Dec 22): colour slots fixed, softer tan edges, checklist run
- Same file names, replaced in place: the three Doberman_Biscoff_A2L_92pct_*.3mf files are now Bambu Studio project files. Every part sits on a filament slot when the file opens: slot 1 black (#1A1A1A), slot 2 tan (#C27A3A), A2L 0.4 printer, PLA Basic, 4 walls, 30% gyroid, tree supports, 5 mm brim, purge into infill, prime tower at x15 y15. The earlier 3MFs had no slots and would have printed in one colour.
- Full markings: the tan edges are now curved. The socks follow a slanted wave around each leg, rising higher on the underside. The jaw line follows the lip and rises into a rounded cheek patch, and the nose is now black. multicolour_black/tan STLs replaced. Close-ups of the softened head and socks: preview_A2L_soft_edges.png.
- Checklist (check_design.py, A2L preset 2 walls/15% infill, PrusaSlicer with Bambu purge data), run with --supports --brim 5 --load x:20 --test-piece test_hook_92pct.stl. Reports in check_onecolour/, check_multicolour/, check_lettering-only/ (look.png, report.md).
  - One colour: PASS 1, 2, 3, 5, 6 (7 h 19 min, 143 g). FAIL 4. NOT RUN 7, 8.
  - Lettering only: PASS 1, 2, 3, 5, 6 (8 h 34 min, 171 g, 54 changes, 19.7 g purged). FAIL 4. NOT RUN 7, 8.
  - Full markings: PASS 1, 2, 3, 5. FAIL 4. FAIL 6 (11 h 52 min, 228 g, 203 changes, 74.2 g purged, over half the part's weight). NOT RUN 7, 8.
  - Line 4 fails the same way on all three: the script holds the part at one end of the plate's x axis (a paw) and pushes the far end, 1.1x margin with 2 kg. That is not how a hanger is loaded; the hook calculation (10 MPa at 2 kg on the hook neck) stands, but line 4 stays unticked.
  - Lines 7 and 8 need Stefan: look at look.png, and print test_hook_92pct.stl (12 min, 6 g).
- The checker's times use the A2L standard preset (2 walls, 15%). The project files set 4 walls and 30% for the hook, which adds roughly 2.5 h and 60 g (from the v6 PrusaSlicer runs).

### Dec 23: one colour picked
Print a2l_combo/Doberman_Biscoff_A2L_92pct_onecolour.3mf. Print test_hook_92pct.stl first (12 min) and hang 2 kg on it overnight. Then look over check_onecolour/look.png (checklist line 7) and log the test result (line 8).
