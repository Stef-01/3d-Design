# The 3D design checklist: which skills to run, in which order

**For every design, on the Bambu Lab A2L Combo.** Pick the route for your kind of design and run every skill on it, in order. `skill_run.py` keeps the proof and will not call a design ready while a skill is missing, silent, failed or older than the file it checked. Rebuilt 2026-12-28 after Stefan's words: "You are missing all the 3d design skills that need to run this is generic and useless".

    source /mnt/project-files/skills/3d-design/_tools/env.sh          # tools missing? bash install-tools.sh --slicers
    R="python $SK/skill_run.py"
    $R start FOLDER --route clip --name "AirPods strap"               # figure, badge, holder, clip, water or edit
    $R set FOLDER stl=part.stl step=part.step src=src/part.py plate=PLATE.3mf      # name the files once
    $R do FOLDER all                                                  # every skill whose files are named; proof goes in FOLDER/proof
    $R do FOLDER bumpmesh                                             # one skill, also for the second opinions
    $R judge FOLDER look pass "Claude: what I saw" picture.png        # steps a person decides
    $R skip FOLDER cadquery "why, from having tried it"               # shows in the report with its reason
    $R report FOLDER                                                  # writes FOLDER/SKILLS.md: goes with every design's report

- Before any skill: read `PRINT_RULES.md` for your kind of part.
- A skill that fails is a shape to fix. If the low mark is meant (a figure that needs supports), record who judged it and why with `judge`.
- A design built as a mesh (planter, statue) has no STEP file, so cad, b123d-modeling and dfm can't measure it. Skip them with that reason and lean on blender-asset-qa and check-cad.
- Skip `picture` only when Stefan sent a picture to copy. 14 of the 18 problems he had to catch would have been settled by brief, find, picture and match-colour.
- After a print: `python $SK/3d-printing-bambu__TrillyD13/scripts/printlog.py --log FOLDER/print-log.json add ...`, and the tracker.
- A worked example: `/mnt/project-files/3d-design/airpods-max-stealth/v5_strap_fit_set/SKILLS.md`.

## One file per design, on as few plates as possible
Stefan's rule for every design (Dec 28, his words): "Make it all one file optimised for printing perfectly with bambulab a2l minimise plates just make it work (have this as a checklist item too whenever designing)". It is the **one-file** step on all six routes, just before check-design.

    python $SK/one_file.py build print_file/NAME_A2L.3mf fit_test.3mf base.3mf "pocket.3mf*2" --first fit_test.3mf --names '1 Fit test - print first|2 Base|3 Pockets'
    python $SK/one_file.py check print_file                       # must end with ONE FILE: READY
    $R set FOLDER plate=print_file/NAME_A2L.3mf && $R do FOLDER one-file

- **What it must be:** one Bambu Studio project in `print_file/` and nothing else there. The A2L, filaments and settings are saved inside. Plates have numbers and names, the fit test is plate 1, and it opens and slices with no warnings.
- **How parts share a plate:** same layer height, and only when sharing adds no colour changes. Up to 1.9 kg a plate, 5 mm between parts. So one-colour parts sit beside a two-colour part only while no extra purge is needed.
- **What it keeps:** each part's own walls, infill, brim, supports, layer height and speeds. Acceleration is one value for the whole file, so the gentlest wins and the tool says so. `*2` prints a file twice. `--keep FILE` leaves that file's layout alone; plates printed one object at a time and painted parts always stay as they are.
- **How "fewest" is tested:** it lays the same parts out again in several orders and also tries to empty each plate onto the others. If any layout needs fewer plates, it fails and says which plates to join. It is a search, not a proof.
- **A plate that must stay on its own** needs a reason, and the report shows it: `--why '3: a 24 h plate would lose too much if it fails'` (in skill_run: `set FOLDER why="--why '3: ...'"`). A design with nothing to test first: `--no-test 'reason'`.
- After joining, run check-design and orca on the one file. Both now read every plate. `--hold` and `--push` points are in the new plate's mm, because parts have moved.
- A quick look without slicing is `--no-slice`; it always ends NOT READY, because only a slice shows warnings. If a command says "getcwd failed", the shared folder refreshed: `cd` into it again and re-run.
- Deliver only that file. Older separate files stay in the design's folder, not beside it.

| Tried on (copies, except the first two) | Before | After |
|---|---|---|
| Jet planter | 3 files, 3 plates | 1 file, 3 plates, same hours and grams |
| AirPods jet | 4 files, 4 plates | 1 file, 4 plates |
| Bathroom units, the 6:24 files | 7 files, 7 plates, 39.9 h, 1,193 g | 1 file, 4 plates, 37.8 h, 1,166 g, 44 fewer colour changes. One plate is 24 h |
| Mary and Jesus | 11 files, 11 plates | 1 file, 9 plates |
| Pipe tower v2 | 6 files, 8 print runs | 1 file, 8 plates, same hours and grams |

## The six routes

### figure: Figure or animal
Our designs: Doberman, Mary and Jesus

**brief** → **find** → **picture** → **match-colour** → **blender-core** → **sculpting** → **retopology** → **likeness** → **check-cad** → **asset-qa** → **analyze** → **look** → **one-file** → **check-design** → **orca** → **test-piece**

Second opinion or fallback: auto-repair when check-cad finds a fault; fit when it comes in parts; bumpmesh when fur, cloth or a rough base; colorize when you have a coloured model; fea when a part of it carries weight; export when it goes on a web page

### badge: Badge, sign or flat logo
Our designs: ADHDme badges, Biscoff sign

**brief** → **find** → **picture** → **match-colour** → **bosl2** → **check-cad** → **analyze** → **preview** → **look** → **one-file** → **check-design** → **orca** → **test-piece**

Second opinion or fallback: kromacut when the picture has shading, not flat colours; cad when you need a STEP file; likeness when it must match a logo exactly; fit when it comes in parts; bumpmesh when a textured background

### holder: Holder or station with fitted parts
Our designs: Skincare and bathroom stations

**brief** → **find** → **picture** → **trace** → **cad** → **b123d-modeling** → **dfm** → **p3d** → **interference** → **fit** → **check-cad** → **analyze** → **look** → **one-file** → **check-design** → **orca** → **test-piece**

Second opinion or fallback: cadquery when cad fails, or a second build to compare; bosl2 when he wants sliders to change sizes; fea when it is pushed or lifted; bumpmesh when a ribbed or matt outside; hardsurface when the model lives in Blender; drawing when someone measures it by hand; render when he is choosing a look

### clip: Clip, hook or part that carries weight
Our designs: AirPods strap, Doberman hook

**brief** → **find** → **cad** → **b123d-modeling** → **cadquery** → **dfm** → **fea** → **p3d** → **check-cad** → **analyze** → **preview** → **one-file** → **check-design** → **orca** → **test-piece**

Second opinion or fallback: bosl2 when he wants sliders to change sizes; b123d-edit when it replaces an older version; b123d-repair when the gate fails; fit when it slides over something; drawing when someone measures it by hand; look when it shows when worn

### water: Planter or tower that holds water
Our designs: Jet planter, both towers

**brief** → **find** → **picture** → **cad** → **b123d-modeling** → **dfm** → **detect** → **fit** → **check-cad** → **asset-qa** → **analyze** → **look** → **one-file** → **check-design** → **orca** → **test-piece**

Second opinion or fallback: fea when a full tank or a tall stack; interference when more than two parts; geometry-nodes when ribs or a repeated pattern; bumpmesh when a stone or stipple finish; retopology when over 300,000 faces

### edit: Changing someone else's file
Our designs: Your Doberman and tower files, the skincare base

**brief** → **check-cad** → **auto-repair** → **openscad** → **detect** → **analyze** → **preview** → **one-file** → **check-design** → **project** → **orca** → **test-piece**

Second opinion or fallback: smart-scale when it needs another size; b123d-edit when you have STEP files; b123d-repair when a STEP file fails; likeness when it must stay like the original; retopology when the mesh is too heavy to edit

## Every step: the skill, the command and the pass mark
`$SK` is this folder. Words like `$stl` are the files you named with `set`; `$out` is the step's own proof folder. To load a skill's full advice, read the `SKILL.md` in its folder.

| Step | Skill or tool | What it does for the design | Command | Pass |
|---|---|---|---|---|
| brief | our brief | Printer, use and load, size, form, colours, filament, reference opened today | by eye, recorded with `judge` | all seven written in the README |
| find | bambu-studio-ai · search | Finds proven designs on MakerWorld and Printables | `python $SK/bambu-studio-ai__heyixuan2/scripts/search.py "$find" --limit 6` | a proven design named, or none found |
| picture | flat pictures | Two or three looks at real size for Stefan to choose from | by eye, recorded with `judge` | Stefan picked one |
| match-colour | match_colour.py | Reads colours off the reference, names the nearest Bambu filament | `python $SK/_tools/match_colour.py $ref $colours` | difference under 5, or said out loud |
| trace | gridfinity-workshop · trace_tool | Phone photo of a bottle or tool on a printed mat, to its true outline | `python $SK/gridfinity-workshop__aaldrich29/scripts/trace_tool.py $photo --out $out/trace` | outline within 1 mm of a ruler |
| likeness | print3d-blender-x2d · likeness | Lays the model over the reference picture and scores the outline | `env PRINT3D_JOBS=$out print3d measure job scale front $ref --ref $ref_mm --points $ref_points --look=$look --up +z && env PRINT3D_JOBS=$out print3d measure job outline front --mask $mask && env PRINT3D_JOBS=$out print3d likeness job --mesh $upright` | 85% or more, every red patch explained |
| cad | text-to-cad · cad | Exact parts and assemblies, with a STEP file | `cad run $src` | builds, bounds as asked |
| b123d-modeling | build123d-mcp · b123d-modeling | Exact measuring of the solid: volume, holes, printability | `python $SK/_tools/b123d.py check $step 330x320x325` | validity gate PASS |
| cadquery | parametric-3d-printing | The same part built a second way in CadQuery, with a bed check | `python $SK/parametric-3d-printing__flowful-ai/run_cadquery_model.py $cq --preview --strict --bed 330x320x325` | closed, fits the bed |
| p3d | print3d-kit | Ready-made screw holes, nut traps, lids and brackets; finds the thinnest spot | `p3d build $p3d --printer 330x320x325 --out $out/p3d` | OK, thinnest spot is meant |
| bosl2 | openscad-bosl2 | One file with sliders, for sizes a person may want to change | `openscad --export-format binstl -o $out/bosl2.stl $scad` | renders, matches the main model |
| openscad | openscad | Turns somebody else's STL back into an editable drawing | `python $SK/openscad__andreahaku/scripts/openscad-profile-extract.py $stl --output $out/profile.scad --json $out/profile.json && openscad --export-format binstl -o $out/rebuilt.stl $out/profile.scad && bash $SK/openscad__andreahaku/scripts/openscad-stl-compare.sh $stl $out/rebuilt.stl $out/compare` | 99% the same as the original |
| b123d-edit | build123d-mcp · b123d-edit | Lists exactly what changed between two versions | `python $SK/_tools/b123d.py diff $old $step` | only what you meant to change |
| blender-core | blender-core | Opens the model in Blender and says what is there | `bl --blend $blend --tool env_report -- --limit 20` | opens, right object names |
| sculpting | blender-sculpting | Smooths and adds detail to figures | `bl --blend $blend --tool sculpt_ops -- --objects $obj --ops smooth=2 apply --save $out/sculpt.blend` | shape kept, faces smoother |
| retopology | blender-retopology-uv | Makes a light copy of a heavy figure for quick checks | `bl --blend $blend --tool auto_retopo -- --objects $obj --method decimate --tris 60000 --save $out/light.blend` | about 60,000 faces, same outline |
| hardsurface | blender-hardsurface-modeling | Softens hard edges evenly | `bl --blend $blend --tool apply_stack -- --objects $obj --preset midpoly --width 0.4 --segments 2 --apply --save $out/soft.blend` | edges softened, sizes kept |
| geometry-nodes | blender-geometry-nodes | Repeating patterns such as ribs, from a small recipe | `bl --blend $blend --tool gn_builder -- --spec $gn --apply $obj --save $out/pattern.blend` | pattern there, still closed |
| bumpmesh | BumpMesh | Real printable surface texture | `node $SK/_check/texture_stl.mjs $stl $texture $out/textured.stl --tile 8 --depth 0.3 --mode 6 --keep-top 1` | closed, 0.3 mm deep or more |
| kromacut | Kromacut | Picture to layered colour print | `kromacut process $ref --max-size 500 --colors $ncol -o $out/reduced.png && kromacut export $out/reduced.png -o $out/layers.3mf --instructions $out/swaps.txt` | small details survive |
| colorize | bambu-studio-ai · colorize | Coloured model to a painted Bambu project | `python $SK/bambu-studio-ai__heyixuan2/scripts/colorize $glb --max-colors 4 -o $out/painted.3mf` | 4 filaments or fewer |
| check-cad | mesh-repair · check-cad | Holes, flipped faces, self-crossing | `mesh-repair check $stl` | ready, or only "limited" self-crossing search |
| auto-repair | mesh-repair · auto-repair | Repairs an STL safely and writes a report | `mesh-repair auto $stl --out-dir $out/repair_$(date +%H%M%S) --lang en` | report read, original kept |
| b123d-repair | build123d-mcp · b123d-repair | Finds why a STEP file fails the gate and how to mend it | `python $SK/_tools/b123d.py repair $step` | gate PASS |
| asset-qa | blender-asset-qa | Loose parts, flipped faces and gaps, plus a four-view sheet | `bl --blend $blend --tool qa_check -- --objects $obj --profile print --max-tris 900000 && bl --blend $blend --tool review_shots -- --objects $obj --res 420 --out $out/four_views.png` | one piece, nothing flipped |
| analyze | bambu-studio-ai · analyze | Score out of 10 for the A2L: overhangs, walls, grip on the bed | `python $SK/bambu-studio-ai__heyixuan2/scripts/analyze.py $stl --printer A2L --material $mat` | 8 or more, or the low marks explained |
| dfm | text-to-cad · dfm | Printing rules on the exact solid | `cad $([[ $step == *.stl ]] && echo stl \|\| echo step) dfm $step --process printing --material $matl --technology fdm --build-volume 330x320x325 --layer-height 0.2 --nozzle 0.4` | OK |
| detect | 3d-printing-bambu · detect_features | Finds screw, pin and magnet holes to protect | `python $SK/3d-printing-bambu__TrillyD13/scripts/detect_features.py $stl` | holes listed with sizes |
| smart-scale | 3d-printing-bambu · smart_scale | Resizes a model but keeps its holes the same size | `python $SK/3d-printing-bambu__TrillyD13/scripts/smart_scale.py $stl $out/scaled.3mf --scale $scale $protect` | holes kept, closed |
| fea | text-to-cad · fea | Full stress study, held and loaded as in real life | `cad step solve $step --study $study --out $out/fea` | 2x margin |
| fit | fit_check.py | Slides one part out of the other and finds catches | `python $SK/_tools/fit_check.py $fixed $moving $way` | PASS |
| interference | text-to-cad · interference | Parts that overlap in an assembly | `cad step interference $assembly` | no pair shares volume |
| look | impeccable and taste, read by hand | One clear subject, even margins, no clutter, matches the brief. Neither has rules for printed objects | by eye, recorded with `judge` | fresh eyes name it without being told |
| render | text-to-cad · render | Photo-like picture for Stefan | `cad run $render` | picture made |
| preview | bambu-studio-ai · preview | Quick picture, no setup | `python $SK/bambu-studio-ai__heyixuan2/scripts/preview.py $stl -o $out/preview.png --views all` | picture made |
| one-file | one_file.py | Stefan's rule: the whole design in one Bambu Studio file for the A2L, test piece on plate 1, on as few plates as will print well | `python $SK/one_file.py check $plate $why` | READY: no warnings, and no layout tried does it on fewer plates |
| check-design | check_all.py | Our ten lines on every plate, with a real Bambu Studio slice, PyMeshLab and lib3mf | `python $SK/check_all.py $out/plates $plate -- $check` | no FAIL |
| orca | OrcaSlicer · text-to-cad print3d | Second opinion on hours and warnings | `python $SK/_tools/orca_file.py $plate $out/orca.3mf && bash $SK/_tools/orca_slice.sh $out/orca.3mf $out/orca 0; grep -s error_string $out/orca/result.json` | within 15% of Bambu Studio |
| project | 3d-printing-bambu · project_3mf | Adds or lists plates without losing settings | `python $SK/3d-printing-bambu__TrillyD13/scripts/project_3mf.py inspect --project $plate` | plates and parts as meant |
| drawing | text-to-cad · engineering-drawing | Drawing with sizes, to check against calipers | `cad run $drawing` | PDF made |
| export | blender-export-pipelines | Model file for a web page | `bl --blend $blend --tool export_asset -- --preset web --objects $obj --out $out/model.glb` | file opens |
| test-piece | test print | The riskiest small piece, printed and tried | by eye, recorded with `judge` | it fits and holds |
| printlog | 3d-printing-bambu · printlog | What settings worked, for next time | `python $SK/3d-printing-bambu__TrillyD13/scripts/printlog.py --log $out/print-log.json list` | the print is in it |

## What running them showed (2026-12-28, on real designs)
Proof: `/mnt/project-files/3d-design/skill-runs-2026-12-28/`.

| Skill | What happened | So |
|---|---|---|
| likeness | Doberman against Stefan's picture: 89%. Only the ears and the tail differ, the two things he asked to change. Give the side the photo was taken from (`look=-y`), or it reads 59% | every figure, and any exact logo |
| check-cad, analyze | The Doberman file Stefan uploaded was inside out. analyze turned it the right way round, auto-repair only reported it | every file from outside |
| openscad | Rebuilt the finished strap as an editable drawing in 2 s, 0.07% off in volume | flat or straight-sided parts from others |
| fea | Rounding the strap's corners did not make it stronger (4.3x against 4.5x), so they stay. Tightest strap: 2.8x | parts that carry weight |
| parametric-3d-printing, print3d-kit, openscad-bosl2, build123d-mcp, text-to-cad | Same strap, volumes within 0.5% of each other | one builds, one checks |
| OrcaSlicer | Strap 1% and planter 8% under Bambu Studio's hours. Refuses the Biscoff and Doberman files because they still name an A1 | every plate |
| match_colour | Biscoff red within 0.9 of PLA Lite Red. colorize read the same red as a pale pink, 11 off | match-colour first, colorize only to paint the file |
| trace_tool | Read a made-up 48 x 72 mm shape about 0.5 mm wide a side. Not tried on a real photo | bottles and tools |
| interference, fit_check | Both found the strap's meant 0.3 mm grip as 11.6 mm3 of overlap | holders; an overlap that is meant gets `judge` |
| b123d-repair | Found the missing face in a strap broken on purpose | a STEP file that fails |
| blender-hardsurface-modeling | Works on the strap, changed nothing that matters there | only for models that live in Blender |
| blender-geometry-nodes | Turned the Doberman into a 1,528-face lump | ribs and patterns only |
| b123d-modeling, dfm on the planter | The planter is a mesh of 229,290 faces: the gate fails and holes can't be read (limit 200,000) | exact parts only |

## What can't run here, and what it lacks
- **orcaslicer-mcp**: the installed OrcaSlicer 2.5.4 has no --mcp switch, so its live connection can't start. OrcaSlicer itself runs as the second slicer.
- **gridfinity-workshop bins**: needs an OpenSCAD development build from files.openscad.org, which this computer can't reach. Its photo tracing runs.
- **bambu-studio-ai search**: MakerWorld and Printables can't be reached from this computer. Use a normal web search and record it with judge.
- **bambu-studio-ai generate**: needs a paid AI model account.
- **reverse-engineer-anything**: reads software, not shapes. It only listed what was inside the Biscoff file.
- **printer control in several skills**: needs the printer's access code.
- **impeccable's checker program and GPTHero**: a safety check stopped both, so they are not run. impeccable's and the taste skill's advice is read by hand at the `look` step; both are written for websites, so only the parts on focus, spacing and clutter apply.

## The check-design step in detail

    export PATH=/opt/3d/bin:/opt/3d/venv/bin:$HOME/.local/bin:$PATH      # tools missing? bash install-tools.sh --slicers
    python check_design.py PLATE.3mf --hold zmin --push "x,y,z>fx,fy,fz" --test-piece COUPON.3mf --out FOLDER
    python check_all.py OUTDIR PROJECT.3mf|FOLDER                         # every plate, and one table of results

| Line | Fails when | Who |
|---|---|---|
| 1. Fits the A2L | Outside 330 x 320 x 325 mm, off the plate, or no room for the purge tower | script |
| 2. Closed mesh | Holes, flipped faces or parts overlapping. It also names any closed hollow inside | script |
| 3. Walls and overhangs | Any Bambu Studio warning, anything thinner than one 0.42 mm line (each colour counted on its own), a slope flatter than 30 degrees with no support, a bridge over 20 mm | script |
| 4. Strong at its weak point | Under 2x margin. **Say how it is really held and pushed:** `--hold` a face (`zmin`) or a ball (`x,y,z,radius`), `--push` in newtons at a point (10 N is about 1 kg). Without them it assumes a 10 N knock at the top, which is wrong for hooks, clips and pegged parts | script, but a person picks the load |
| 5. Stays up on the moving bed | Taller than 4x its base, weight outside the base, or over 2,000 g | script |
| 6. Colour, time and waste | More than 4 colours, a part with no filament slot, or colour waste over half the part's weight | script |
| 7. Looks right | Open `look.png` or `beside.png`, judge it, then `--looked "name: verdict"` | **person** |
| 8. Test piece printed | Until `--printed "what happened"` | **real print** |
| 9. Saved for the A2L | The file names any other printer. "Not run" means it holds shapes only | script |
| 10. Centred (only with `--centred`) | Raised colours more than 0.5 mm off the middle of what they stand on | script |

A project with several plates needs `--plate N`. An empty plate stops the checker.

## What the script cannot tell you
- **Nothing here has been printed yet.** The 2x margin, 20 mm bridge and 4x height are our own cautious guesses until a print says otherwise.
- Hours, grams and waste come from a real Bambu Studio 2.9.2.65 slice with the settings saved in the file. A file with shapes only gets the plain 0.20 mm A2L preset.
- The held-and-pushed sum agreed with bar formulas within about 15%. It leaves out glue, heat, repeated bending and bad layers, and very big thin-walled parts need only the piece round the joint.
- `--centred` compares edges. A shape can be even at the edges and still look off, so line 7 still counts.
- Colours painted on inside Bambu Studio are not counted. Without Bambu Studio installed, times are rough PrusaSlicer estimates.

**New filament:** Bambu filament on its own preset can usually skip tuning. Otherwise temperature, top flow speed, pressure advance, flow ratio, in that order.

**Changed a script?** Run `python _check/selftest.py` (must end with "checker proven"), `python _check/selftest_skills.py` (must end with "report proven") and `python _check/selftest_one_file.py` (must end with "one file proven").
