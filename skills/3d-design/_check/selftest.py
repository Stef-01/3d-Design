"""Proves the checker: the good files must pass and each broken one must fail on the right line, then the sums and tools are held against known answers. ~2 min.
selftest.py [folder of Stefan's designs]"""
import os, subprocess, sys, tempfile, json, zipfile, numpy as np, trimesh
from concurrent.futures import ThreadPoolExecutor
D = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/3d-design'; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(); sys.path[:0] = [H, f'{H}/_check']
import a2l_project, check_design, hold_push
sys.path.insert(0, f'{H}/_tools'); import fit_check, match_colour
TM = trimesh.transformations.translation_matrix
good = f'{D}/adhdme-patch/a2l/ADHDme_patch_A2L.3mf'; base = f'{D}/adhdme-patch/a2l/stl/ADHDme_patch_A2L_part_base.stl'; jet = f'{D}/jet-rain-planter/stl/JetRain_v2_2_jet.stl'
def save(n, m): m.export(f'{T}/{n}.stl'); return f'{T}/{n}.stl'
m = trimesh.load(base); holed = m.copy(); holed.update_faces(np.arange(len(m.faces)) > 40)
big = m.copy(); big.apply_scale([4.5, 4.5, 1]); j = trimesh.load(jet); j.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
fin = trimesh.boolean.union([m, trimesh.creation.box((30, .3, 6), trimesh.transformations.translation_matrix(m.center_mass + [0, 0, 3]))], engine='manifold')
post = trimesh.boolean.union([m, trimesh.creation.cylinder(1.5, 60, transform=trimesh.transformations.translation_matrix(m.center_mass + [0, 0, 30]))], engine='manifold')
raw, col, _ = check_design.read_3mf(good); its = {}; [its.setdefault(r[1], []).append((r[0], r[2])) for r in raw]; b = np.vstack([r[0].bounds for r in raw]); b = (b.min(0) + b.max(0)) / 2; [r[0].apply_translation([165 - b[0], 160 - b[1], 0]) for r in raw]
sets = a2l_project.settings([col[k] for k in sorted(col)], check_design.MAT['PLA']['p'], {'wipe_tower_x': ['15'], 'wipe_tower_y': ['220']}); proj = f'{T}/project.3mf'; a1 = f'{T}/a1.3mf'
a2l_project.write(proj, list(its.values()), sets); a2l_project.write(a1, list(its.values()), {**sets, 'print_compatible_printers': ['Bambu Lab A1 0.4 nozzle']})
# new since the Dec 28 audit: one broken case for every gap found
shelf = trimesh.boolean.union([trimesh.creation.box((20, 20, 30), TM([0, 0, 15])), trimesh.creation.box((14, 20, 2), TM([16.9, 0, 20]))], engine='manifold')
hook = trimesh.boolean.union([trimesh.creation.box((6, 8, 60), TM([0, 0, 30])), trimesh.creation.box((40, 8, 6), TM([20, 0, 3]))], engine='manifold')
apart = trimesh.util.concatenate([trimesh.creation.box((20, 20, 10), TM([0, 0, 5])), trimesh.creation.box((20, 20, 10), TM([40, 0, 5]))])
base2 = trimesh.creation.box((60, 40, 2), TM([165, 160, 1])); ink = lambda dx: trimesh.creation.box((20, 14, .8), TM([165 + dx, 160, 2.4]))
def two(n, dx, extra=()): f = f'{T}/{n}.3mf'; S = a2l_project.settings(['#FFFFFF', '#1A1A1A'], check_design.MAT['PLA']['p'], {'wipe_tower_x': ['15'], 'wipe_tower_y': ['220']}); a2l_project.write(f, [[(base2, 1), (ink(dx), 2), *extra]], S); return f
hair = (trimesh.creation.box((12, .25, .8), TM([165, 172, 2.4])), 2)
def plates(n):                                                      # plate 1 good, plate 2 has the shelf, plate 3 empty
    f = f'{T}/{n}.3mf'; s = shelf.copy(); s.apply_translation([165 + 396, 160, 0]); a2l_project.write(f, [[(base2, 1)], [(s, 1)]], a2l_project.settings(['#FFFFFF'], check_design.MAT['PLA']['p'])); q = f'{T}/{n}_.3mf'
    with zipfile.ZipFile(f) as a, zipfile.ZipFile(q, 'w', zipfile.ZIP_DEFLATED) as b:
        for i in a.namelist():
            d = a.read(i)
            if i.endswith('model_settings.config'):
                import re; d = d.decode(); ids = re.findall(r'<object id="(\d+)"', d); d = re.sub(r'<plate>.*</plate>', ''.join(f'<plate><metadata key="plater_id" value="{p}"/>' + (f'<model_instance><metadata key="object_id" value="{ids[p - 1]}"/><metadata key="instance_id" value="0"/></model_instance>' if p < 3 else '') + '</plate>' for p in (1, 2, 3)), d, flags=re.S).encode()
            b.writestr(i, d)
    return q
multi = plates('multi')
cases = [('good patch', good, [], (1, 2, 3, 4, 5, 6)), ('good patch saved as an A2L project', proj, [], (1, 2, 3, 4, 5, 6, 9)), ('same project with the A1 left in it', a1, [], 9), ('hole in the mesh', save('hole', holed), [], 2), ('too big for the plate', save('big', big), [], 1), ('0.3 mm fin added', save('fin', fin), [], 3),
         ('3 mm post pushed with 10 N', save('post', post), [], 4), ('planter jet stood on its edge', save('edge', j), [], 5), ('six colours on one AMS Lite', f'{D}/adhdme-patch/ADHDme_patch_X2D_6colour.3mf', [], 6),
         ('flat shelf in mid air, supports off', save('shelf', shelf), [], 3), ('coloured line 0.25 mm wide on a solid base', two('hair', 0, (hair,)), [], 3),
         ('hook held at its top, 3 N on the tip', save('hook3', hook), ['--hold', 'zmax', '--push', '38,0,6>0,0,-3'], (4,)), ('same hook, 60 N on the tip', save('hook60', hook), ['--hold', 'zmax', '--push', '38,0,6>0,0,-60'], 4), ('two loose pieces, one held and the other pushed', save('apart', apart), ['--hold', '0,0,5,8', '--push', '40,0,10>5,0,0'], 4),
         ('logo in the middle', two('mid', 0), ['--centred'], (1, 2, 3, 6, 9, 10)), ('logo 1.5 mm off the middle', two('off', 1.5), ['--centred'], 10), ('plate 1 of a project', multi, ['--plate', '1'], (1, 2, 3, 9)), ('plate 2 of the same project, with the shelf', multi, ['--plate', '2'], 3)]
def run(c):
    o = f'{T}/o_{abs(hash(c[0]))}'; subprocess.run([sys.executable, f'{H}/check_design.py', c[1], '--no-render', '--out', o, *c[2]], capture_output=True, text=True, timeout=300)
    try: L = {l['n']: l['status'] for l in json.load(open(f'{o}/report.json'))['lines']}
    except Exception as e: return c, None, str(e)
    return c, L, (all(L[n] == 'PASS' for n in c[3]) if isinstance(c[3], tuple) else L[c[3]] == 'FAIL')
ok = True
with ThreadPoolExecutor(3) as ex:
    for c, L, r in ex.map(run, cases): ok &= r is True; print(f"{'OK ' if r is True else 'BAD'} {c[0]}: " + (f"wanted {'lines ' + ' '.join(map(str, c[3])) + ' to pass' if isinstance(c[3], tuple) else f'line {c[3]} to fail'}; got " + ' '.join(f'{n}={s}' for n, s in L.items()) if L else f'crashed ({r})'))
def say(n, good_, got): global ok; ok &= bool(good_); print(f"{'OK ' if good_ else 'BAD'} {n}: {got}")
class Bad:                                                            # a slice trimesh cannot fill: a square with a hole and a loop of no area
    discrete = [np.array(q, float) for q in ([[0, 0], [9, 0], [9, 9], [0, 9], [0, 0]], [[3, 3], [6, 3], [6, 6], [3, 6], [3, 3]], [[1, 1], [2, 1], [1, 1], [1, 1]])]
    @property
    def polygons_full(self): raise ValueError('loop of no area')
say('a slice trimesh cannot fill', abs(sum(g.area for g in check_design.full(Bad())) - 72) < 1e-6, 'area still 72 mm2')
odd = f'{T}/odd.3mf'; a2l_project.write(odd, [[(trimesh.creation.box((20, 20, 5), TM((100, 100, 2.5))), 1)]], a2l_project.settings(['#C8CCD2'], check_design.MAT['PLA']['p']))
with zipfile.ZipFile(odd, 'a') as z: z.writestr('Metadata/filament_colours.json', json.dumps({'1': 'silver silk PLA #C8CCD2'}))
say('colours fall back to the saved settings', check_design.read_3mf(odd)[1].get(1, '').upper() == '#C8CCD2', str(check_design.read_3mf(odd)[1]))
r = subprocess.run([sys.executable, f'{H}/check_design.py', multi, '--plate', '3', '--no-render', '--out', f'{T}/e'], capture_output=True, text=True); say('empty plate 3 stops the checker', r.returncode == 2 and 'empty' in r.stdout, r.stdout.strip()[:90])
for n, m, I, c, L, F, pt in (('10 mm square bar', trimesh.creation.box((10, 10, 60), TM([50, 50, 30])), 10**4 / 12, 5, 60, 10, '50,50,60>10,0,0'), ('1.6 mm plate', trimesh.creation.box((20, 1.6, 50), TM([50, 50, 25])), 20 * 1.6**3 / 12, .8, 50, 1, '50,50,50>0,1,0')):
    q = hold_push.solve([m], ['zmin'], [pt], wall=99, infill=1); th = F * (L - q['at'][2]) * c / I; say(f'held-and-pushed sums, {n}', abs(q['layer'] / th - 1) < .2, f"{q['layer']:.2f} MPa, bar formula {th:.2f}")
hole = trimesh.boolean.difference([trimesh.creation.box((20, 20, 20)), trimesh.creation.cylinder(4.2, 30)], engine='manifold'); pin = trimesh.creation.cylinder(4, 24); head = trimesh.boolean.union([pin, trimesh.creation.cylinder(6, 3, transform=TM([0, 0, -12]))], engine='manifold')
a, b = (max(v for _, v in fit_check.slide(hole, p, (0, 0, 1))[0]) for p in (pin, head)); say('pin slides out of its hole, pin with a wide foot catches', a < .5 < b, f'{a} and {b} mm3 in the way')
d = match_colour.near((0xC1, 0x2E, 0x1F), ['PLA Basic']); say("PLA Basic red is named from its own colour", d[0][0] < .1 and 'Red' in d[0][1], d[0][1])
print('checker proven' if ok else 'CHECKER NOT PROVEN'); sys.exit(not ok)
