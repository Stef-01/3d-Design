# 3D designs for the Bambu Lab A2L Combo

Every design in one place, with its current print file. **No print has been recorded for any of these yet**, so every fit, strength and time is a calculation or a slicer estimate. Each folder's own README says what was checked and what wasn't.

| Design | Print this file | Start with |
|---|---|---|
| [ADHDme badges](adhdme-patch/v6_brand) | [ADHDme_PROMO_PACK_custard_lilac_A2L.3mf](adhdme-patch/v6_brand/promo_pack/ADHDme_PROMO_PACK_custard_lilac_A2L.3mf) | Plate 1, the test piece. The closest filaments are in its README |
| [AirPods Max jet](airpods-max-stealth) | [AirPods_Max_jet_A2L.3mf](airpods-max-stealth/print_file/AirPods_Max_jet_A2L.3mf) | The [strap fit set](airpods-max-stealth/v5_strap_fit_set), 22 min |
| [Bathroom station](bathroom-station) | [Bathroom_station_A2L.3mf](bathroom-station/dune/print_file/Bathroom_station_A2L.3mf) | Plate 1, the fit test |
| [Biscoff sign and tags](biscoff-sign-and-tags) | [Bone tag](biscoff-sign-and-tags/print_files/2_bone_tag_only.3mf) and [paw tag](biscoff-sign-and-tags/print_files/3_paw_tag_only.3mf) | Both tags slice with no warning. Hold off on the sign (0_test_piece and 1_full_plate): Bambu Studio warns that part of its joint hangs in mid air |
| [Doberman hanger](doberman) | [Doberman_Biscoff_A2L_92pct_onecolour.3mf](doberman/a2l_combo/Doberman_Biscoff_A2L_92pct_onecolour.3mf) | The [test hook](doberman/a2l_combo/test_hook_92pct.stl), 12 min. Bambu Studio still warns about one overhang that its supports can't reach |
| [Grow tower on a PVC pipe](aeroponic-tower) | The plates in [5_pipe_tower_v2](aeroponic-tower/print_files/5_pipe_tower_v2) | The two files that start with 00. Not for sale, see its licence note |
| [Jet rain planter](jet-rain-planter) | [Jet_rain_planter_A2L.3mf](jet-rain-planter/print_file/Jet_rain_planter_A2L.3mf) | Plate 1, the test kit |
| [Mary and Jesus statue](mary-and-jesus) | The plates in [print_files](mary-and-jesus/print_files) | 0_face_test |
| [Sculptural grow tower](sculptural-tower) | [Sculptural_Tower_A2L_v5.3mf](sculptural-tower/Sculptural_Tower_A2L_v5.3mf) | Plate 1, the test piece |
| [Shower station](shower-station) | [Shower_station_smooth_A2L.3mf](shower-station/print_files/Shower_station_smooth_A2L.3mf) | Plate 1, the fit test. Do the glue test before hanging it |
| [Skincare station](skincare-station) | [Skincare_dune_A2L.3mf](skincare-station/print_files/Skincare_dune_A2L.3mf) | Measure the bottles first. It is one long print with no fit test |
| [Sample cable clip](sample-cable-clip) | [cable_clip.3mf](sample-cable-clip/cable_clip.3mf) | The first test part, made for an X2D |

Files named X2D are for a Bambu Lab X2D. Don't use them on the A2L. `adhdme-patch/a2l/` is an old logo, kept here only because the checker tests itself on it.

## Other folders
- `audit-2026-12-28/`: every problem found so far, and what catches it now
- `skill-runs-2026-12-28/`, `toolkit-check-*/`: proof that the tools in [`skills/`](../skills/3d-design) were run on real designs
- `flow-style/`: the shared look of the three stations
- `tracker-page.html`: source of the design tracker page. The tracker's entries aren't in it

## Replaced versions: don't print them
They are on the [`older-versions`](../../../tree/older-versions) branch, zipped by design. GitHub Pages publishes everything on main and has a 1 GB limit, so they are kept apart. READMEs that mention `earlier/`, `earlier_versions/`, `v1/` and similar folders mean those zips. The Doberman's v2 to v5 folders are there too, including the full-size version in two parts.

## Large files
- Slicer output (G-code) is zipped in `slicer-output/` on the `older-versions` branch. Bambu Studio makes it again from the print files.
- Three working files of the statue are stored as `.xz`. Unpack one with `xz -dk FILE`. Only open `.pkl` files you trust.
- Only Python caches and build leftovers are not here. The tools make them again.

## Paths
Scripts and notes that say `/mnt/project-files/` mean the top of this repository. Run `python3 3d-design/set_paths.py` once after cloning to point the scripts at your copy, and `--undo` before you commit.

## Credits
- Doberman hanger: Stefan's own model.
- Grow tower on a PVC pipe: shower and lid from "Modular Hydroponic Tower" by blove, [Printables 720081](https://www.printables.com/model/720081-modular-hydroponic-tower), CC BY-NC 4.0, changed. Layout and pot size from "Vertical Garden Tower parts for 100mm PVC DWV pipe" by John Tran, [Printables 406594](https://www.printables.com/model/406594-vertical-garden-tower-parts-for-100mm-pvc-dwv-pipe), CC BY 4.0, redrawn. The original parts are in `aeroponic-tower/src/zip_parts/`. Not for sale.
- Statue: heads from ICT-FaceKit (USC, MIT licence), bodies from MakeHuman (CC0), both reshaped.
- Fonts: Barlow, Pacifico, M PLUS Rounded 1c, Newsreader and Plus Jakarta Sans, all under the SIL Open Font License 1.1. A copy is in `biscoff-sign-and-tags/src/Pacifico-OFL.txt`.
- Reference pictures in `flow-style/reference/`, `mary-and-jesus/reference/` and the side-by-side comparisons belong to their makers. They show what a design was matched to. The pen holder in `flow-style/` is "Ribbed Pen Holder & Mini Vase - Desk Set", and no part of its file is used or included.
