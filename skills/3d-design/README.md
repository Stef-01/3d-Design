# 3D design toolkit for the Bambu Lab A2L Combo

**Start here: `CHECKLIST.md`. Pick the route for your kind of design and run every skill on it with `skill_run.py`.** This file is only the reference for what is installed.
Updated 2026-12-28: every skill was run on a real design (`/mnt/project-files/3d-design/skill-runs-2026-12-28/`), after an audit of every design (`/mnt/project-files/3d-design/audit-2026-12-28/README.md`).

Rebuild the tools in a new cloud session: `bash install-tools.sh --slicers` (this folder persists, `/opt/3d` does not). Versions are pinned; a clean re-install was tested on 2026-12-22.
Then `source _tools/env.sh` in each shell: several skills only looked broken because they couldn't find Blender, a slicer or a screen.

## The A2L, from Bambu Studio's own preset files (commit 9d78c04, Dec 21 2026)
- 330 x 320 x 325 mm, one 0.4 mm direct-drive nozzle, no blocked corners. Bambu's launch post gives bed 80 C max, nozzle 300 C max, open frame.
- The bed moves front to back. Bambu slows it as the print grows: 8 m/s2 at the plate down to 1 m/s2 at 225 mm. Printed weight is capped at 2,000 g.
- AMS Lite: 11 s to load and 12 s to unload per change, plus the purge. Purge tower 35 mm wide.
- PLA Basic 220 C on a 55 C bed, PETG HF 240 C on 70 C.
- Older X2D files stay valid for an X2D: main nozzle 256 x 256 x 261 mm, second nozzle 235.5 x 256 x 256 mm.

## Added 2026-12-22 (each one run on a real design here)
| Tool | Version | Licence | What it is for | Tested on |
|---|---|---|---|---|
| BumpMesh engine (CNCKitchen/stlTexturizer, 936 stars seen Sep) | fd50bdc | AGPL-3.0; site says free for commercial work | Printable surface texture | planter drip tray: ribs crisp, output closed |
| Kromacut (vycdev/Kromacut, 369 stars) | 4.5.0 | AGPL-3.0 | Picture to layered colour 3MF, with swap plan | ADHDme masthead: valid 3MF, small red dot lost at 3 colours |
| PyMeshLab (1,014 stars) | 2025.7 | GPL-3.0 | Finds faces cutting through each other | all checked designs |
| lib3mf | 2.5.0 | check before redistributing | Official 3MF reader | caught a bad package in the sample cable clip 3MF |
| Stress simulation in text-to-cad (CalculiX 2.23) | cad 0.11.30 | MIT (cad) | Full FEA on STEP files | cable clip faces listed; bar solved, 5.8 to 6.2 MPa against 5.7 to 6.0 by hand |
| Bambu presets and purge tables | 9d78c04 | AGPL-3.0 | A2L limits, real purge per colour pair | ADHDme patch, 3 colours |

AGPL and GPL cover the programs, not the parts you print with them. `cad` reports usage by default; the installer turns that off.

## Added 2026-12-28: what the audit led to
    python check_all.py OUTDIR PROJECT.3mf|FOLDER          # every plate of a design, one table, and sources nobody saved
    python check_design.py P.3mf --plate 2                 # one plate of a project
    python check_design.py P.3mf --hold zmax --push "38,0,6>0,0,-5"      # bends the part where it is really held
    python check_design.py P.3mf --centred --picture ref.png             # measures margins; puts the reference beside the render
    python _tools/fit_check.py fixed.stl moving.stl 0,0,1                # slides one part out of the other
    python _tools/match_colour.py picture.png coat=10,10,60,60           # closest Bambu filaments to a colour in a picture

- Any Bambu Studio warning now fails line 3. Before, floating cantilevers were only noted.
- Line 3 looks at each colour on its own, so a coloured hairline on a solid base is caught. Line 4 says when a weak neck is hollow, and uses the walls and infill saved in the file.

## Added 2026-12-26: real slices, and print rules
**Read `PRINT_RULES.md` before you tune a print.** It lists the shape rules, the settings that saved hours on the grow tower, and the popular tricks that were turned down.

Stefan said yes on Dec 26 ("Yes install both") to downloading and running **Bambu Studio 2.9.2.65** and **OrcaSlicer 2.5.4** on Claude's own cloud computer. That covers slicing any design here. It doesn't cover Stefan's Mac or sending anything to the printer.

    bash install-tools.sh --slicers                       # or: bash _tools/install_slicers.sh   (about 10 s)
    bash _tools/bambu_slice.sh PROJECT.3mf PLATE OUTDIR    # hours, grams, minutes by feature, warnings
    python _tools/orca_file.py IN.3mf OUT.3mf && bash _tools/orca_slice.sh OUT.3mf OUTDIR      # second opinion, plate 1
    python _tools/gcode_stats.py FILE.gcode [zmin zmax]    # true line width and speed by feature
    python _tools/layer_picture.py FILE.gcode Z OUT.png    # one layer, coloured by feature
    python _tools/overhang_scan.py PART.stl [layer]        # anything that starts in mid air

- Both files were checked by sha256. OrcaSlicer's matches the official one on its release page. For Bambu Studio I only saw the start of the official number, and it matches.
- The OrcaSlicer 2.5.0 file noted here on Dec 22 was never run and isn't used.
- They need Ubuntu 24.04. "Failed to connect to display" lines in the log are harmless.
- `check_design.py` now runs Bambu Studio itself and prints its hours, grams and waste. How far the old PrusaSlicer estimates were off: on 10 plates over an hour, from 37% too short to 41% too long; on small pieces up to 56% too short. Table for 16 plates: `/mnt/project-files/3d-design/toolkit-check-2026-12-26/README.md`.
- **The hidden A1 is fixed at its source.** The template in `bambu-studio-ai__heyixuan2` was made for the Bambu Lab A1, and `print_compatible_printers` kept that name, so Bambu Studio's command line refused files built from it. Our copy is now the A2L throughout (`_check/a2l_project.py template` rebuilds it from Bambu's presets; the A1 original is beside it as `project_settings.a1-original.config`). Files built before Dec 26 keep the old name until they are built again: the Doberman and the Biscoff sign. Line 9 of the checker finds them.
- Building a new project file: use `_check/a2l_project.py` (`settings()` and `write()`), and everything in it is the A2L's.

## Skills (folder = skill__author)

All 13 were run on real designs on 2026-12-28 and all are on a route. An earlier version of this file dropped eight of them without running them; that was wrong. Steps are the names `skill_run.py` uses.

| Folder | Source repo | Built on | Skills in it | Steps in CHECKLIST.md | Run on | Limits seen |
|---|---|---|---|---|---|---|
| blender-skills__EL4CTEO | github.com/EL4CTEO/blender-skills | Blender 5.3 | blender-core, blender-sculpting, blender-retopology-uv, blender-asset-qa, blender-hardsurface-modeling, blender-geometry-nodes, blender-export-pipelines | blender-core, sculpting, retopology, asset-qa, hardsurface, geometry-nodes, export | Doberman, AirPods strap | geometry-nodes wrecks figures; pass `--max-tris 900000` to asset-qa |
| text-to-cad__earthtojake | github.com/earthtojake/text-to-cad | build123d, `cad` 0.11.30 | cad, fea, render, engineering-drawing, print3d | cad, dfm, interference, fea, render, drawing, orca | AirPods strap | exact parts only, a mesh gets no verdict. Its print3d needs a project file, so it goes through `_tools/orca_file.py` |
| build123d-mcp__pzfreo | github.com/pzfreo/build123d-mcp | build123d | b123d-modeling, b123d-edit, b123d-repair | same names, through `_tools/b123d.py` | AirPods strap v4 and v5 | meshes up to 200,000 faces |
| mesh-repair__alphadl | github.com/alphadl/mesh-repair-mcp | trimesh | check-cad, auto-repair | same names | six designs | big meshes get a "limited" search for faces that cross; reports an inside-out file but doesn't turn it |
| bambu-studio-ai__heyixuan2 | github.com/heyixuan2/bambu-studio-ai | trimesh, Bambu Studio | one | find, analyze, preview, colorize | Doberman, strap, planter, Biscoff | search is blocked here; generation and printer status need accounts |
| 3d-printing-bambu__TrillyD13 | github.com/TrillyD13/3d-printing-skill | trimesh | one | detect, smart-scale, project, printlog | planter, Doberman, strap | |
| openscad__andreahaku | github.com/andreahaku/openscad_claude_skill | OpenSCAD 2021.01 | one | openscad | finished strap STL | straight-sided parts; its compare needs binary STL |
| openscad-bosl2__swh | github.com/swh/openscad-skill | OpenSCAD, BOSL2 | one | bosl2 | strap | |
| parametric-3d-printing__flowful-ai | github.com/flowful-ai/cad-skill | CadQuery | one | cadquery | strap | save the STL beside the script |
| print3d-kit__skurzynowski | github.com/skurzynowski/print3d-kit | build123d, `p3d` | one | p3d | strap | no A2L preset: `--printer 330x320x325` |
| print3d-blender-x2d__mfranzon | github.com/mfranzon/print3d | Blender | one | likeness | Doberman against Stefan's picture | its slicing is for the X2D, so only its measuring is used |
| gridfinity-workshop__aaldrich29 | github.com/aaldrich29/gridfinity-workshop | OpenSCAD | one | trace | a made-up photo | trays need an OpenSCAD development build, blocked here |
| orcaslicer-mcp__official | github.com/OrcaSlicer/orcaslicer-mcp-skills | OrcaSlicer | one | none | tried, `--mcp` refused | needs an OrcaSlicer build with that switch; 2.5.4 has none |

## Skills found but not installed: waiting for Stefan's yes (2026-12-28)
Known from their pages only. None has been run.

| Repo | Licence | Why |
|---|---|---|
| Keyes/svg3dprint | MIT | SVG logo to one part per colour inside a saved Bambu project, warns about lines too thin to print. For the badges. New, 0 stars |
| evnchn-agentic/agentic-3d-modeling | MIT | Snap-fit holding force, sizes read off a photo with a bank card as the ruler. For the stations |
| wilsonwaters/3d-printing (3d-print-designer) | MIT | Hinges, gears, screw and insert rules, OpenSCAD to a Bambu project |
| gokayfem/image-to-sculpt | MIT | One picture to a figure, measured against it. Needs a paid fal account, about $2 a figure |

Looked at and left: colorplate (MIT, STL only, svg3dprint does more), figurine-colorize (needs a paid Tripo account), print-studio (needs a Mac with 24 GB for figures), relief-plate (printing plates), Kiln (AGPL, drives the printer), blender-expert-skills and 3d-print-skill (no licence given).

## Tools on this machine (`/opt/3d`, rebuilt by install-tools.sh)
- `/opt/3d/venv` (Python 3.12): CadQuery 2.8, build123d 0.12, trimesh, manifold3d, pyrender, vtk, p3d, print3d, build123d-mcp, mesh-repair-mcp
- `/opt/3d/blender-venv` (Python 3.13): Blender 5.3.1 as `bpy`; `/opt/3d/bin/blender` is a headless CLI shim (`_tools/blender_shim.py`) supporting `-b`, `--factory-startup`, `file.blend`, `--python`, `--python-expr`, `--python-exit-code`, `--`
- OpenSCAD 2021.01 + BOSL2 (`/opt/3d/openscad-libs`), admesh, PrusaSlicer 2.7.2 (A2L settings in `_check/a2l_0.20.ini`), `cad` (text-to-cad)
- Bambu Studio printer profiles incl. X2D: `/opt/3d/bambu-profiles/resources/profiles/BBL`

## Mesh editing (e.g. the Doberman)
- Inspect / QA: `python3 blender-skills__EL4CTEO/blender-core/scripts/run_in_blender.py --blend FILE --tool qa_check -- --objects NAME`
- Sculpt ops: `--tool sculpt_ops` (blender-sculpting); retopo: `--tool auto_retopo`
- Every part of a design into one project on the fewest plates: `one_file.py build` and `one_file.py check` (see CHECKLIST.md)
- Files with shapes only: `_tools/save_settings.py OLD.3mf NEW.3mf --filament ... --set wall_loops=3` saves the A2L's settings in a copy
- Direct bpy: `/opt/3d/blender-venv/bin/python script.py` with `import bpy`
- Booleans/repair: trimesh + manifold3d in `/opt/3d/venv`; `mesh-repair check|auto FILE.stl`

## Not installed, and why
- **Tweaker-3** (auto-orientation, 113 stars): ran. It told us to stand the flat Doberman hanger on its edge, so not kept.
- **pymeshfix, gmsh, PyVista, meshio, scikit-fem, Pynite**: overlap with what is here.
- **OpenFOAM** (flow): heavy, and no design needs it yet. The tower's pump and pipes can be done by hand sums.
- **fogleman/sdf**: overlaps CadQuery, build123d and Blender. **MeshLib**: licence page could not be read.
- **HueForge**: paid desktop program. The $24 licence forbids selling prints; selling needs $60 a year or more.
- **Printer control** (DMontgomery40/bambu-printer-mcp 534 stars, bambuddy 3,597, ha-bambulab 2,558): need the printer's access code or Bambu login, so left to Stefan.
- **Blender MCP, FreeCAD MCP, Kiln, agentcad**: need a desktop app running.
- **wrong-nebula/sculta**: 35,852 stars 20 days after it was created. Looks inflated, not trusted.
- text-to-cad has 29,230 stars in 8 months. Kept because it ran correctly here, not because of the stars.

## For Stefan's own computer, best value first (the order is Claude's opinion)
1. **Bambu Studio** (free): final slice for the A2L, colour painting, purge volumes, sending prints.
2. **BumpMesh** (free, in the browser, files stay on the computer): texture in minutes, commercial use allowed.
3. **OrcaSlicer** (free): the best filament calibration tests. Printing straight from it needs Bambu Connect or the printer's developer mode, which turns off Bambu's cloud.
4. **Blender** (free): sculpting organic shapes and good renders. Slowest to learn.
5. **FreeCAD 1.1** (free) for exact parts, business use allowed. Fusion is easier and the favourite on Bambu's forum, but its free licence is non-commercial only, so not for ADHDme work.
6. **Plasticity** ($175 once): sleek curved surfaces by hand. Only after the free ones.
