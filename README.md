# A2L project index

[Open the board](https://stef-01.github.io/3d-Design/) · [Download the A2L dock](models/MagSafe-Dock-A2L.3mf) · [Assembly guide](models/dock-guide.pdf)

An independent project log for 3D prints. Drag each illustration horizontally to rotate, or focus the preview and use the arrow keys. Open a build to check off tasks and record observations. Filter by stage, priority, material, collection or pins. Sort by column, reverse the order, or use the grab handles to reorder manually. Workflow columns support drag and drop and a stage selector. Select Edit details to set a due date, priority and collection. Browser edits stay on the current device. Export a JSON backup before clearing site data. Import replaces the current browser's board after confirmation. To publish a shared update, edit the templates in board.js and commit to main. Existing browser work is retained.

## MagSafe 3 under-desk dock
- The A2L edition uses the 330 × 320 × 325 mm build volume, a 0.4 mm nozzle, textured PEI and Generic PETG. Plate 1 holds the plug gauge and holder parts. Plate 2 contains the continuous 312.6 mm rails and ejector. Two full-length rails replace parts 01–04 in the original guide. Use the existing hole layout. A2L slice estimates are 23.24 g and 339.88 g respectively.
- [Original R1 package](models/magsafe-dock-r1.zip) includes split rails, editable Python source, fit tests and a full-scale mounting layout. The GLB is a reference to the original assembly. Both versions are untested prototypes. Start with the unplugged cable, gauge and supported dummy. Read the complete guide before assembly. The holder changes cable breakaway behaviour.
- Derived from [Laptop under desk dock v38 by mairas](https://www.printables.com/model/254298-laptop-under-desk-dock) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The printed remix is offered under the same licence. Changes include the MagSafe holder, stop, rail clearance, ejector and A2L layout.

## DESKÄBILD
The board records a personal revision of Amethyst3D's lap desk. The rotating illustration is an independent study. No original photographs, derivative model or print profile for this project is distributed here. The two-leg estimate counts plate 1 twice, then plates 2 and 3. Confirm the actual shelf dimensions first.

## Design tools
Run `tools/setup.sh` once on a Mac. Gridfinity generation also needs the OpenSCAD development snapshot (`brew install --cask openscad@snapshot`).

- [Print playbook](docs/printing-playbook.md). Design, slicing and troubleshooting rules for the A2L, drawn from Alexandre Chappel's [63 tips](https://www.youtube.com/watch?v=gPW_mitgosw) with links to each one.
- **Printability check.** `tools/py tools/print_check.py part.stl` tests the mesh, build volume, bed contact, overhangs, side holes and bolt holes above nut pockets. It reads geometry only and does not replace the slice preview.
- **Gridfinity.** [gridfinity-workshop](skills/3d-design/gridfinity-workshop__aaldrich29) v1.3.0 by [aaldrich29](https://github.com/aaldrich29/gridfinity-workshop) (MIT) makes bins, baseplates and tool bins traced from a photo. Ask Claude Code in this folder, or run `tools/gf make_bin.py cup --width 2 --depth 1 --height 6 --out out/screws`. A2L settings are in [gridfinity_defaults.json](gridfinity_defaults.json).
- **Fit coupon.** `tools/py tools/fit_coupon.py` makes a small test for sliding gaps, side holes and nut pockets. It has not been printed yet.

## Slicing notes
Bambu Studio 02.09.02.65 returned success with empty plate warning fields for both projects. The CLI also logged missing machine_full/process_full preset lookups and flagged the stock T65535 AMS unload command in the A2L end routine. These are unsliced 3MF projects. Select the installed A2L profile and actual spool, re-slice, inspect supports and clearances, and resolve any warnings before printing. No print or load test has been performed.

## All designs, source files and skills
- [3d-design/](3d-design): every design with its current print file, pictures, source and checks. Start with its [README](3d-design/README.md). None of these has a recorded print yet.
- The [project board](https://stef-01.github.io/3d-Design/) shows each design from Idea to Complete, with its downloads. Its list is [designs.js](designs.js).
- [skills/](skills): the design and printing skills, with [CHECKLIST.md](skills/3d-design/CHECKLIST.md) as the starting point, and who made each one.
- [older-versions](../../tree/older-versions): replaced versions, on their own branch. Don't print them.
