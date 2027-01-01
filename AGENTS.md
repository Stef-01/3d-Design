# Working in this repo

3D-printed parts for a Bambu Lab A2L: 330 × 320 × 325 mm, one 0.4 mm nozzle, textured PEI, 80 °C bed limit, open frame. PLA, PETG and TPU only.

## Where things are
- `index.html`, `designs.js`, `board.js`, `board.css`, `assets/`: the public project board. `designs.js` is the list of designs it shows, with their stage, facts, files and holds. GitHub Pages serves `main` from the root, so a push to `main` goes live.
- `3d-design/<name>/`: every design with its source, pictures, checks and print file. Start with `3d-design/README.md`.
- `skills/3d-design/`: `CHECKLIST.md` (which checks to run for each kind of design), `PRINT_RULES.md` (shape and speed rules with sliced numbers) and the tools behind them. They were set up on Ubuntu, so some do not run on this Mac. Paths starting `/mnt/project-files/` mean the repo root.
- `models/`: files the board offers for download. The dock's Python source is inside `models/magsafe-dock-r1.zip`.
- `docs/printing-playbook.md`: design, slicing and troubleshooting rules. Read it before modelling or advising on a print.
- `tools/`: `print_check.py` (printability), `fdm_shapes.py` (support-free holes, nut pockets, chamfered blocks), `fit_coupon.py` (tolerance test), `gf` (Gridfinity), `py` (this repo's Python).
- `skills/3d-design/gridfinity-workshop__aaldrich29/`: an unmodified copy of v1.3.0, which `tools/gf` runs. Settings belong in `gridfinity_defaults.json`.
- `.claude/skills/`: `gridfinity-workshop` and `fdm-mechanical-fit`.
- `out/`, `.venv/`, `.tools/`: generated, not committed.

## Commands
```bash
tools/setup.sh                                   # once per machine
tools/py -m unittest discover -s tests           # after changing tools/
tools/py tools/print_check.py out/part.stl       # every part, in print orientation
tools/gf make_bin.py cup --width 2 --depth 1 --height 6 --out out/screws
```

## Rules
- Commit every finished edit, merge it to `main` and push, without asking. This is the owner's standing instruction (1 January 2027). Run the tests first, pull before merging, and never force-push. The repo is public, so still stop and ask if a change contains anything private.
- Run `print_check.py` on every part before handing it over. Fix each failure. Fix or explain each warning.
- A passing check is geometry only. Say that a part is unprinted and untested until someone has printed it.
- For a full design, follow `skills/3d-design/CHECKLIST.md`. `print_check.py` is the quick first pass that runs on the Mac.
- Try things in `out/`. Finished designs go in `3d-design/<name>/`, as one Bambu Studio file with the fit test on plate 1. Files the board links to go in `models/`.
- GitHub Pages publishes everything on `main` and has a 1 GB limit. `main` held about 715 MB on 1 January 2027. Replaced versions go on the `older-versions` branch.
- Record measured tolerances in the playbook's last table and prefer them to its starting values.
- Keep the source and licence of every remix. DESKÄBILD model files stay local and must not be committed.
- A design shows on the site only when it has an entry in `designs.js` and a 960 x 600 picture at `assets/designs/<id>.webp`. Add or update both with every design change, including its stage. `tests/test_board.py` fails when one is missing.
- Board stages are Idea, Designing, Ready to print, Printing and Complete. A known fault goes in `hold` and keeps the design in Designing. Use Complete only after a real print has been tested.
- After changing `designs.js`, `board.js` or `board.css`, update the matching `?v=` value in `index.html`.
