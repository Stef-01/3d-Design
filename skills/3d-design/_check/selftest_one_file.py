"""Proves one_file.py: it must join files without losing settings, and catch every way a design can break Stefan's one-file rule. ~40 s"""
import json, os, re, subprocess, sys, tempfile, zipfile, trimesh
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, f'{H}/_check']; import a2l_project as a, one_file as of
T = tempfile.mkdtemp(); ok = True; PLA = 'Bambu PLA Basic @BBL A2L 0.4 nozzle'; TM = trimesh.transformations.translation_matrix
def box(w, d, h, x, y): return trimesh.creation.box((w, d, h), TM((x, y, h / 2)))
def mk(n, items, hexes=('#FFFFFF',), **kw): S = a.settings(list(hexes), PLA); S.update(kw); a.write(f'{T}/{n}.3mf', items, S); return f'{T}/{n}.3mf'
def run(*c): r = subprocess.run([sys.executable, '-B', f'{H}/one_file.py', *c], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
def say(n, good, got=''): global ok; ok &= bool(good); print(f"{'OK ' if good else 'BAD'} {n}: {str(got).strip()[:150]}")
def fails(f, *x): c, t = run('check', f, '--no-slice', *x); return [l[6:].split(':')[0] for l in t.splitlines() if l.startswith('FAIL')], t
t_, big, small = mk('test', [[(box(20, 20, 5, 100, 100), 1)]]), mk('big', [[(box(200, 150, 10, 165, 160), 1)]], wall_loops='4'), mk('small', [[(box(60, 60, 5, 165, 160), 1)], [(box(40, 40, 5, 60, 60), 1)]])
dark = mk('dark', [[(box(60, 60, 5, 165, 160), 1)]], hexes=('#1A1A1A',)); out = f'{T}/all.3mf'
c, o = run('build', out, t_, big, small + '*2', dark, '--first', t_, '--names', 'Fit test|White parts|Black parts'); say('four files join', c == 0 and '4 files into 1, 3 plates' in o, o.splitlines()[0])
P, S, pl = of.read(out); say('every part is there, twice where asked', len(P) == 7, len(P)); say('walls stay with their own part', [q.obj.get('wall_loops') for q in P].count('4') == 1, [q.obj.get('wall_loops') for q in P]); say('both colours kept', S['filament_colour'] == ['#FFFFFF', '#1A1A1A'], S['filament_colour'])
gap = min((max(max(p.lo[0] - q.hi[0], q.lo[0] - p.hi[0]), max(p.lo[1] - q.hi[1], q.lo[1] - p.hi[1])) for p in P for q in P if p is not q and p.plate == q.plate), default=9); say('parts keep their distance', gap >= 4, f'{gap:.1f} mm'); say('black parts are not mixed in', all(len(set().union(*(q.cols for q in P if q.plate == i))) == 1 for i in range(3)))
c, o = run('check', out); say('the joined file passes, sliced for real', c == 0 and 'ONE FILE: READY' in o, o.splitlines()[-1])
f, _ = fails(T); say('several files in the folder', f == ['One file'], f)
def spread(names):                                   # the same small parts, one to a plate
    q = [of.read(f)[0] for f in (t_, small)]; ps = [q[0][0], *q[1]]; pp = []
    for r in ps: r.slots = [1]; x = of.Plate(.2); x.put = [(r, None, None)]; pp.append(x)
    of.write(f'{T}/spread.3mf', pp, names, dict(of.read(t_)[1], wipe_tower_x=['15'] * 3, wipe_tower_y=['220'] * 3)); return f'{T}/spread.3mf'
f, o = fails(spread(['1 Fit test', '2 Plate', '3 Lid'])); say('a plate that was not needed', f == ['Fewest plates'], next(l for l in o.splitlines() if 'Fewest' in l))
f, _ = fails(spread(['1 Fit test', '2 Plate', '3 Lid']), '--why', '3: printed in another week'); say('the same, with a reason', f == [], f)
f, _ = fails(spread(['Fit test', '', 'Lid'])); say('plates without names', 'Plates named and numbered' in f, f); f, _ = fails(spread(['1 Base', '2 Plate', '3 Lid'])); say('no test piece first', 'Test piece on plate 1' in f, f)
f, _ = fails(mk('edge', [[(box(60, 60, 5, 20, 160), 1)]])); say('a part over the edge', 'Every part on a plate' in f, f)
z0 = f'{T}/bare.3mf'
with zipfile.ZipFile(t_) as x, zipfile.ZipFile(z0, 'w') as y: [y.writestr(n, x.read(n)) for n in x.namelist() if 'project_settings' not in n]
f, _ = fails(z0); say('a file with shapes only', f == ['Set up for the A2L'], f)
f, _ = fails(mk('a1', [[(box(20, 20, 5, 100, 100), 1)]], print_compatible_printers=['Bambu Lab A1 0.4 nozzle'])); say('another printer named inside', f == ['Set up for the A2L'], f)
print('one file proven' if ok else 'ONE FILE BROKEN'); sys.exit(not ok)
