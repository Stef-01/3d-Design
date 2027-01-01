---
name: gridfinity-workshop
description: Design Gridfinity bins, divided bins, baseplates, item holders and custom tool bins traced from a photo, for this repo's Bambu Lab A2L. Use whenever the user mentions Gridfinity, organising a drawer or tool chest with printed bins, a tool cutout or shadow board, or sends a photo of tools on a tracing mat.
---
# Gridfinity for the A2L

Read `skills/3d-design/gridfinity-workshop__aaldrich29/SKILL.md` and follow it, with these changes. If a script reports a missing tool, run `tools/setup.sh`.

- **Running scripts.** Where it says `python3 scripts/X.py ...`, use `tools/gf X.py ...` from the repo root. That supplies the Python packages, OpenSCAD, library and saved defaults, so skip its setup section and its `export` lines.
- **Defaults.** They live in `gridfinity_defaults.json`, not in memory. Read its `notes`. Feet, stacking lip and magnets are unconfirmed, so ask before the first real bin and save the answers there.
- **Drawer baseplates.** Its `outer_Width`/`outer_Depth` command omits the grid size, which gives a solid slab with one cell and no warning. Always add `--width` and `--depth` as whole cells, rounding the drawer size in mm / 42 down. A 450 × 300 mm drawer is `tools/gf make_bin.py baseplate --width 10 --depth 7 --set 'outer_Width=[0,450]' --set 'outer_Depth=[0,300]' --split --out out/drawer`. Confirm the grid in the render.
- **Mats.** Send `skills/3d-design/gridfinity-workshop__aaldrich29/assets/mats/tool_tracing_mat_a4.pdf` unless the user prefers another size.
- **Output.** Write to `out/<name>/`.
- **Before delivering.** Run `tools/py tools/print_check.py` on each STL as well as viewing the render. A split baseplate is one STL holding every piece: check it with `--pieces`, and tell the user to choose Split to objects in Bambu Studio.
- **Slicer advice.** Give the line width from the defaults' notes, and the rest from `docs/printing-playbook.md`. Empty bins suit PLA with little infill.
