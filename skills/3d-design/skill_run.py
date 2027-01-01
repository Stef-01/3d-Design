#!/usr/bin/env python3
"""Runs the 3D design skills for one kind of design and shows which ones left proof. A design is only ready when nothing is missing.
  skill_run.py routes                                       the six kinds of design and their skills, in order
  skill_run.py table                                        every step's skill, job, command and pass mark, as CHECKLIST.md shows them
  skill_run.py start DIR --route clip --name "AirPods strap"
  skill_run.py set DIR stl=part.stl step=part.step ref=photo.png load="0,0,5,8|40,0,10>5,0,0"
  skill_run.py set DIR why="--why '3: too tall to share'"      only when a plate has to stay on its own
  skill_run.py do DIR check-cad                             runs that step's command, keeps its output in DIR/proof
  skill_run.py do DIR all                                   every step whose files are set
  skill_run.py do DIR b123d-modeling -- any other command   when the usual command doesn't fit
  skill_run.py judge DIR look pass "name: what you saw" [picture]     steps a person or a fresh pair of eyes decides
  skill_run.py skip DIR kromacut "why, from having tried it"          leaves a line in the report, never a silent gap
  skill_run.py report DIR                                   writes DIR/SKILLS.md, exits 1 until the design is ready"""
import glob, hashlib, json, os, re, shlex, string, subprocess, sys, time
SK = os.path.dirname(os.path.abspath(__file__)); BL = f'python {SK}/blender-skills__EL4CTEO/blender-core/scripts/run_in_blender.py'; BA = f'python {SK}/bambu-studio-ai__heyixuan2/scripts'; TD = f'python {SK}/3d-printing-bambu__TrillyD13/scripts'; OA = f'{SK}/openscad__andreahaku/scripts'; CQ = f'python {SK}/parametric-3d-printing__flowful-ai'; GF = f'python {SK}/gridfinity-workshop__aaldrich29/scripts'; T = f'python {SK}/_tools'
# id: (skill or tool by its real name, what it does for the design, command, what counts as a pass, regex that means FAIL in its output)
S = {
 # settle and measure
 'brief':          ('our brief', 'Printer, use and load, size, form, colours, filament, reference opened today', None, 'all seven written in the README', None),
 'find':           ('bambu-studio-ai · search', 'Finds proven designs on MakerWorld and Printables', BA + '/search.py "$find" --limit 6', 'a proven design named, or none found', None),
 'picture':        ('flat pictures', 'Two or three looks at real size for Stefan to choose from', None, 'Stefan picked one', None),
 'match-colour':   ('match_colour.py', 'Reads colours off the reference, names the nearest Bambu filament', T + '/match_colour.py $ref $colours', 'difference under 5, or said out loud', None),
 'trace':          ('gridfinity-workshop · trace_tool', 'Phone photo of a bottle or tool on a printed mat, to its true outline', GF + '/trace_tool.py $photo --out $out/trace', 'outline within 1 mm of a ruler', None),
 'likeness':       ('print3d-blender-x2d · likeness', 'Lays the model over the reference picture and scores the outline', 'env PRINT3D_JOBS=$out print3d measure job scale front $ref --ref $ref_mm --points $ref_points --look=$look --up +z && env PRINT3D_JOBS=$out print3d measure job outline front --mask $mask && env PRINT3D_JOBS=$out print3d likeness job --mesh $upright', '85% or more, every red patch explained', r'covers the photo.s outline ([0-7]\d|8[0-4])%'),
 # build
 'cad':            ('text-to-cad · cad', 'Exact parts and assemblies, with a STEP file', 'cad run $src', 'builds, bounds as asked', r'Traceback|error:'),
 'b123d-modeling': ('build123d-mcp · b123d-modeling', 'Exact measuring of the solid: volume, holes, printability', T + '/b123d.py check $step 330x320x325', 'validity gate PASS', r'gate: FAIL'),
 'cadquery':       ('parametric-3d-printing', 'The same part built a second way in CadQuery, with a bed check', CQ + '/run_cadquery_model.py $cq --preview --strict --bed 330x320x325', 'closed, fits the bed', r'"(watertight|fits_bed)": false|"returncode": [1-9]'),
 'p3d':            ('print3d-kit', 'Ready-made screw holes, nut traps, lids and brackets; finds the thinnest spot', 'p3d build $p3d --printer 330x320x325 --out $out/p3d', 'OK, thinnest spot is meant', r'== .*: (FAIL|ERROR)'),
 'bosl2':          ('openscad-bosl2', 'One file with sliders, for sizes a person may want to change', 'openscad --export-format binstl -o $out/bosl2.stl $scad', 'renders, matches the main model', r'ERROR|WARNING'),
 'openscad':       ('openscad', 'Turns somebody else\'s STL back into an editable drawing', f'python {OA}/openscad-profile-extract.py $stl --output $out/profile.scad --json $out/profile.json && openscad --export-format binstl -o $out/rebuilt.stl $out/profile.scad && bash {OA}/openscad-stl-compare.sh $stl $out/rebuilt.stl $out/compare', '99% the same as the original', r'Result: (POOR|FAIR)'),
 'b123d-edit':     ('build123d-mcp · b123d-edit', 'Lists exactly what changed between two versions', T + '/b123d.py diff $old $step', 'only what you meant to change', None),
 'blender-core':   ('blender-core', 'Opens the model in Blender and says what is there', f'{BL} --blend $blend --tool env_report -- --limit 20', 'opens, right object names', r'"ok": ?false'),
 'sculpting':      ('blender-sculpting', 'Smooths and adds detail to figures', f'{BL} --blend $blend --tool sculpt_ops -- --objects $obj --ops smooth=2 apply --save $out/sculpt.blend', 'shape kept, faces smoother', r'"ok": ?false'),
 'retopology':     ('blender-retopology-uv', 'Makes a light copy of a heavy figure for quick checks', f'{BL} --blend $blend --tool auto_retopo -- --objects $obj --method decimate --tris 60000 --save $out/light.blend', 'about 60,000 faces, same outline', r'"ok": ?false'),
 'hardsurface':    ('blender-hardsurface-modeling', 'Softens hard edges evenly', f'{BL} --blend $blend --tool apply_stack -- --objects $obj --preset midpoly --width 0.4 --segments 2 --apply --save $out/soft.blend', 'edges softened, sizes kept', r'"ok": ?false'),
 'geometry-nodes': ('blender-geometry-nodes', 'Repeating patterns such as ribs, from a small recipe', f'{BL} --blend $blend --tool gn_builder -- --spec $gn --apply $obj --save $out/pattern.blend', 'pattern there, still closed', r'"ok": ?false'),
 'bumpmesh':       ('BumpMesh', 'Real printable surface texture', f'node {SK}/_check/texture_stl.mjs $stl $texture $out/textured.stl --tile 8 --depth 0.3 --mode 6 --keep-top 1', 'closed, 0.3 mm deep or more', r'"open":[1-9]'),
 'kromacut':       ('Kromacut', 'Picture to layered colour print', 'kromacut process $ref --max-size 500 --colors $ncol -o $out/reduced.png && kromacut export $out/reduced.png -o $out/layers.3mf --instructions $out/swaps.txt', 'small details survive', None),
 'colorize':       ('bambu-studio-ai · colorize', 'Coloured model to a painted Bambu project', BA + '/colorize $glb --max-colors 4 -o $out/painted.3mf', '4 filaments or fewer', None),
 # check the shape
 'check-cad':      ('mesh-repair · check-cad', 'Holes, flipped faces, self-crossing', 'mesh-repair check $stl', 'ready, or only "limited" self-crossing search', r'"failed_checks": \[\s*"|face inward'),
 'auto-repair':    ('mesh-repair · auto-repair', 'Repairs an STL safely and writes a report', 'mesh-repair auto $stl --out-dir $out/repair_$(date +%H%M%S) --lang en', 'report read, original kept', None),
 'b123d-repair':   ('build123d-mcp · b123d-repair', 'Finds why a STEP file fails the gate and how to mend it', T + '/b123d.py repair $step', 'gate PASS', r'gate: FAIL'),
 'asset-qa':       ('blender-asset-qa', 'Loose parts, flipped faces and gaps, plus a four-view sheet', f'{BL} --blend $blend --tool qa_check -- --objects $obj --profile print --max-tris 900000 && {BL} --blend $blend --tool review_shots -- --objects $obj --res 420 --out $out/four_views.png', 'one piece, nothing flipped', r'"(nonmanifold_edges|boundary_edges|inside_out_islands|inconsistent_normals_edges)": ?[1-9]'),
 'analyze':        ('bambu-studio-ai · analyze', 'Score out of 10 for the A2L: overhangs, walls, grip on the bed', BA + '/analyze.py $stl --printer A2L --material $mat', '8 or more, or the low marks explained', r'Score [0-7](\.\d)?/10'),
 'dfm':            ('text-to-cad · dfm', 'Printing rules on the exact solid', 'cad $([[ $step == *.stl ]] && echo stl || echo step) dfm $step --process printing --material $matl --technology fdm --build-volume 330x320x325 --layer-height 0.2 --nozzle 0.4', 'OK', r'^FAILED'),
 'detect':         ('3d-printing-bambu · detect_features', 'Finds screw, pin and magnet holes to protect', TD + '/detect_features.py $stl', 'holes listed with sizes', None),
 'smart-scale':    ('3d-printing-bambu · smart_scale', 'Resizes a model but keeps its holes the same size', TD + '/smart_scale.py $stl $out/scaled.3mf --scale $scale $protect', 'holes kept, closed', r'"watertight": false'),
 'fea':            ('text-to-cad · fea', 'Full stress study, held and loaded as in real life', 'cad step solve $step --study $study --out $out/fea', '2x margin', r'FAILED|only [01]\.\d+. the load'),
 'fit':            ('fit_check.py', 'Slides one part out of the other and finds catches', T + '/fit_check.py $fixed $moving $way', 'PASS', r'^FAIL'),
 'interference':   ('text-to-cad · interference', 'Parts that overlap in an assembly', 'cad step interference $assembly', 'no pair shares volume', r'^FAILED|overlap.*[1-9]\d* mm'),
 # look
 'look':           ('impeccable and taste, read by hand', 'One clear subject, even margins, no clutter, matches the brief. Neither has rules for printed objects', None, 'fresh eyes name it without being told', None),
 'render':         ('text-to-cad · render', 'Photo-like picture for Stefan', 'cad run $render', 'picture made', r'Traceback'),
 'preview':        ('bambu-studio-ai · preview', 'Quick picture, no setup', BA + '/preview.py $stl -o $out/preview.png --views all', 'picture made', None),
 # print file
 'one-file':       ('one_file.py', 'Stefan\'s rule: the whole design in one Bambu Studio file for the A2L, test piece on plate 1, on as few plates as will print well', f'python {SK}/one_file.py check $plate $why', 'READY: no warnings, and no layout tried does it on fewer plates', r'ONE FILE: NOT READY'),
 'check-design':   ('check_all.py', 'Our ten lines on every plate, with a real Bambu Studio slice, PyMeshLab and lib3mf', f'python {SK}/check_all.py $out/plates $plate -- $check', 'no FAIL', r'with no failed line, [1-9]|STOPPED'),
 'orca':           ('OrcaSlicer · text-to-cad print3d', 'Second opinion on hours and warnings', f'python {SK}/_tools/orca_file.py $plate $out/orca.3mf && bash {SK}/_tools/orca_slice.sh $out/orca.3mf $out/orca 0; grep -s error_string $out/orca/result.json', 'within 15% of Bambu Studio', r'error_string": "(?!Success)[^"]+'),
 'project':        ('3d-printing-bambu · project_3mf', 'Adds or lists plates without losing settings', TD + '/project_3mf.py inspect --project $plate', 'plates and parts as meant', None),
 'drawing':        ('text-to-cad · engineering-drawing', 'Drawing with sizes, to check against calipers', 'cad run $drawing', 'PDF made', r'Traceback'),
 'export':         ('blender-export-pipelines', 'Model file for a web page', f'{BL} --blend $blend --tool export_asset -- --preset web --objects $obj --out $out/model.glb', 'file opens', r'"ok": ?false'),
 'test-piece':     ('test print', 'The riskiest small piece, printed and tried', None, 'it fits and holds', None),
 'printlog':       ('3d-printing-bambu · printlog', 'What settings worked, for next time', TD + '/printlog.py --log $out/print-log.json list', 'the print is in it', None),
}
# route: (kind, our real design, steps that must leave proof, second opinions and fallbacks with when to use them)
R = {
 'figure': ('Figure or animal', 'Doberman, Mary and Jesus', 'brief find picture match-colour blender-core sculpting retopology likeness check-cad asset-qa analyze look one-file check-design orca test-piece', {'auto-repair': 'check-cad finds a fault', 'fit': 'it comes in parts', 'bumpmesh': 'fur, cloth or a rough base', 'colorize': 'you have a coloured model', 'fea': 'a part of it carries weight', 'export': 'it goes on a web page'}),
 'badge':  ('Badge, sign or flat logo', 'ADHDme badges, Biscoff sign', 'brief find picture match-colour bosl2 check-cad analyze preview look one-file check-design orca test-piece', {'kromacut': 'the picture has shading, not flat colours', 'cad': 'you need a STEP file', 'likeness': 'it must match a logo exactly', 'fit': 'it comes in parts', 'bumpmesh': 'a textured background'}),
 'holder': ('Holder or station with fitted parts', 'Skincare and bathroom stations', 'brief find picture trace cad b123d-modeling dfm p3d interference fit check-cad analyze look one-file check-design orca test-piece', {'cadquery': 'cad fails, or a second build to compare', 'bosl2': 'he wants sliders to change sizes', 'fea': 'it is pushed or lifted', 'bumpmesh': 'a ribbed or matt outside', 'hardsurface': 'the model lives in Blender', 'drawing': 'someone measures it by hand', 'render': 'he is choosing a look'}),
 'clip':   ('Clip, hook or part that carries weight', 'AirPods strap, Doberman hook', 'brief find cad b123d-modeling cadquery dfm fea p3d check-cad analyze preview one-file check-design orca test-piece', {'bosl2': 'he wants sliders to change sizes', 'b123d-edit': 'it replaces an older version', 'b123d-repair': 'the gate fails', 'fit': 'it slides over something', 'drawing': 'someone measures it by hand', 'look': 'it shows when worn'}),
 'water':  ('Planter or tower that holds water', 'Jet planter, both towers', 'brief find picture cad b123d-modeling dfm detect fit check-cad asset-qa analyze look one-file check-design orca test-piece', {'fea': 'a full tank or a tall stack', 'interference': 'more than two parts', 'geometry-nodes': 'ribs or a repeated pattern', 'bumpmesh': 'a stone or stipple finish', 'retopology': 'over 300,000 faces'}),
 'edit':   ('Changing someone else\'s file', 'Your Doberman and tower files, the skincare base', 'brief check-cad auto-repair openscad detect analyze preview one-file check-design project orca test-piece', {'smart-scale': 'it needs another size', 'b123d-edit': 'you have STEP files', 'b123d-repair': 'a STEP file fails', 'likeness': 'it must stay like the original', 'retopology': 'the mesh is too heavy to edit'}),
}
# a skill that says nothing, or stops halfway, must not read as a pass: these words have to be in its output
MUST = {'one-file': r'ONE FILE: READY', 'check-design': r'(\d+) plates checked: \1 with no failed line', 'check-cad': r'"scope": "geometry_only"', 'analyze': r'Score \d', 'b123d-modeling': r'gate: PASS', 'b123d-repair': r'gate: PASS', 'orca': r'estimated.*time', 'fit': r'^PASS', 'likeness': r'covers the photo.s outline', 'cadquery': r'"watertight": true', 'fea': r'safety factor', 'dfm': r'^OK', 'p3d': r'== .*: OK', 'openscad': r'Result: '}
CANT = {'orcaslicer-mcp': 'the installed OrcaSlicer 2.5.4 has no --mcp switch, so its live connection can\'t start. OrcaSlicer itself runs as the second slicer', 'gridfinity-workshop bins': 'needs an OpenSCAD development build from files.openscad.org, which this computer can\'t reach. Its photo tracing runs', 'bambu-studio-ai search': 'MakerWorld and Printables can\'t be reached from this computer. Use a normal web search and record it with judge', 'bambu-studio-ai generate': 'needs a paid AI model account', 'reverse-engineer-anything': 'reads software, not shapes. It only listed what was inside the Biscoff file', 'printer control in several skills': 'needs the printer\'s access code'}
def load(d): return json.load(open(f'{d}/proof/run.json'))
def save(d, j): json.dump(j, open(f'{d}/proof/run.json', 'w'), indent=1)
def digest(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12] if os.path.isfile(p) else None
def need(cmd): return sorted({x for x in re.findall(r'\$([a-z_0-9]+)', cmd)} - {'out', 'why'})
def do(d, sid, own=None):
    j = load(d); name, _, cmd, _, bad = S[sid]; cmd = ' '.join(own) if own else cmd
    if not cmd: return print(f'{sid}: a person decides this one, use judge')
    miss = [k for k in need(cmd) if k not in j['files']]
    if miss: return print(f'{sid}: set {", ".join(miss)} first')
    out = os.path.abspath(f'{d}/proof/{sid}'); os.makedirs(out, exist_ok=True); full = string.Template(cmd).safe_substitute({k: ' '.join(map(shlex.quote, shlex.split(v))) for k, v in {'why': '', **j['files']}.items()}, out=shlex.quote(out)); t = time.time()
    r = subprocess.run(['bash', '-c', f'source {SK}/_tools/env.sh; {full}'], cwd=d, capture_output=True, text=True, timeout=1500); txt = re.sub(r'(?m)^\s*view: http://127.*\n', '', r.stdout + r.stderr); open(f'{out}/output.txt', 'w').write(f'$ {full}\n\n{txt}\n[exit {r.returncode}, {time.time() - t:.0f} s]\n')
    hit = re.search(bad, txt, re.M) if bad else None; lack = sid in MUST and not own and not re.search(MUST[sid], txt, re.M | re.I); ok = (r.returncode == 0 or sid in ('check-cad', 'auto-repair') and r.returncode == 3) and not hit and not lack   # check-cad ends on 3 when a mesh is too big for its self-crossing search
    far = ''
    if sid == 'orca' and ok and (b := glob.glob(f'{d}/proof/check-design/plates/*/report.json')) and (m := re.findall(r'total estimated time: (?:(\d+)d )?(?:(\d+)h )?(?:(\d+)m )?(\d+)s', txt)):
        o, k = sum(int(x or 0) * y for q in m for x, y in zip(q, (86400, 3600, 60, 1))), sum(json.load(open(x))['slice'].get('seconds', 0) for x in b)      # every plate of the project
        if len(m) != len(b): ok, far = False, f'{len(m)} plates in OrcaSlicer, {len(b)} in Bambu Studio'
        elif k: far = f'{o / k * 100 - 100:+.0f}% hours against Bambu Studio'; ok = abs(o / k - 1) <= .15
    j['steps'][sid] = dict(result='pass' if ok else 'fail', note=(far or hit.group(0) if hit or far else '' if ok else 'no verdict in its output' if lack else f'exit {r.returncode}')[:90], proof=f'proof/{sid}/output.txt', at=time.strftime('%Y-%m-%d %H:%M'), inputs={k: digest(os.path.join(d, j['files'][k])) for k in need(cmd) if k in j['files'] and os.path.isfile(os.path.join(d, j['files'][k]))}); save(d, j); print(f"{'pass' if ok else 'FAIL'}  {sid} ({name}) {time.time() - t:.0f} s {j['steps'][sid]['note']}")
def report(d):
    j = load(d); kind, _, must, also = R[j['route']]; must = must.split(); L = [f"# Skills run on {j['name']}", '', f'Route: {kind}', '', '| | Step | Skill | Result | Proof |', '|---|---|---|---|---|']; bad = []
    for n, sid in enumerate(must, 1):
        s = j['steps'].get(sid); mark = '☐'
        if not s: res = '**missing**'; bad.append(f'{sid} missing')
        else:
            stale = [k for k, h in s.get('inputs', {}).items() if h and digest(os.path.join(d, j['files'].get(k, ''))) != h]; res = s['result'] + (f": {s['note']}" if s['note'] else '')
            if stale: res = f"**out of date**, {', '.join(stale)} changed since"; bad.append(f'{sid} out of date')
            elif s['result'] == 'fail': bad.append(f'{sid} failed')
            elif s['result'] == 'pass': mark = '☑'
            if s['proof'] and not os.path.exists(os.path.join(d, s['proof'])): res = '**proof file gone**'; mark = '☐'; bad.append(f'{sid} has no proof')
        L.append(f"| {mark} | {n}. {sid} | {S[sid][0]} | {res} | {s['proof'] if s and s['proof'] else ''} |")
    L += ['', '| Second opinion or fallback | Use it when | Result |', '|---|---|---|'] + [f"| {S[k][0]} | {w} | {(lambda s: s['result'] + (': ' + s['note'] if s['note'] else '') if s else 'not needed or not run')(j['steps'].get(k))} |" for k, w in also.items()]
    for k in also: bad += [f'{k} failed'] if j['steps'].get(k, {}).get('result') == 'fail' else []
    early = [b for b in bad if not b.startswith('test-piece')]; head = 'NOT READY: ' + ', '.join(bad) if early else 'READY TO PRINT THE TEST PIECE' if bad else 'READY'
    skips = [f"{k}: {v['note']}" for k, v in j['steps'].items() if v['result'] == 'skipped']
    if skips: head += f', {len(skips)} skipped with a reason'; L += ['', 'Skipped, with the reason:', *(f'- {x}' for x in skips)]
    L.insert(3, f'**{head}**\n'); open(f'{d}/SKILLS.md', 'w').write('\n'.join(L) + '\n'); print(head + ('\n  ' + '\n  '.join(skips) if skips else '')); return not early
def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'routes':
        for k, (kind, ours, must, also) in R.items(): print(f"\n{k}: {kind} ({ours})\n  " + ' > '.join(must.split()) + '\n  also: ' + '; '.join(f'{x} if {w}' for x, w in also.items()))
        return
    if a[0] == 'table':
        short = lambda c: (c or 'by eye, recorded with `judge`').replace(BL, 'bl').replace(BA, 'python $SK/bambu-studio-ai__heyixuan2/scripts').replace(TD, 'python $SK/3d-printing-bambu__TrillyD13/scripts').replace(CQ, 'python $SK/parametric-3d-printing__flowful-ai').replace(GF, 'python $SK/gridfinity-workshop__aaldrich29/scripts').replace(T, 'python $SK/_tools').replace(SK, '$SK').replace('|', '\\|')
        print('| Step | Skill or tool | What it does for the design | Command | Pass |\n|---|---|---|---|---|')
        for k, (n, w, c, ok, _) in S.items(): print(f"| {k} | {n} | {w} | {'`' + short(c) + '`' if c else short(c)} | {ok} |")
        return
    d = a[1]
    if a[0] == 'start':
        os.makedirs(f'{d}/proof', exist_ok=True); route = a[a.index('--route') + 1]; assert route in R, f'routes: {", ".join(R)}'
        if os.path.exists(f'{d}/proof/run.json'): sys.exit('already started: ' + d)
        save(d, dict(name=a[a.index('--name') + 1] if '--name' in a else os.path.basename(d.rstrip('/')), route=route, files=dict(mat='PLA', matl='pla', check='', why='', ncol='4'), steps={})); print('steps: ' + ' > '.join(R[route][2].split()))
    elif a[0] == 'set': j = load(d); j['files'].update(x.split('=', 1) for x in a[2:]); save(d, j)
    elif a[0] == 'do':
        own = a[a.index('--') + 1:] if '--' in a else None; j = load(d)
        for sid in ([s for s in R[j['route']][2].split() if S[s][2] and all(k in j['files'] for k in need(S[s][2]))] if a[2] == 'all' else [a[2]]): do(d, sid, own)
    elif a[0] in ('judge', 'skip'):
        j = load(d); sid = a[2]; assert sid in S
        if a[0] == 'judge':
            assert a[3] in ('pass', 'fail') and ':' in a[4], 'judge DIR STEP pass|fail "who: what they saw" [picture]'
            j['steps'][sid] = dict(result=a[3], note=a[4], proof=a[5] if len(a) > 5 else '', at=time.strftime('%Y-%m-%d %H:%M'))
        else:
            assert len(a[3]) > 15, 'say why, from having tried it'; j['steps'][sid] = dict(result='skipped', note=a[3], proof='', at=time.strftime('%Y-%m-%d %H:%M'))
        save(d, j)
    elif a[0] == 'report': sys.exit(not report(d))
if __name__ == '__main__': main()
