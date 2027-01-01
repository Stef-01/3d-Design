"""Proves that skill_run.py cannot call a design ready with a skill missing, silent, failed or out of date. ~20 s"""
import json, os, subprocess, sys, tempfile, trimesh
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(); D = f'{T}/d'; ok = True
def run(*a): r = subprocess.run([sys.executable, f'{H}/skill_run.py', *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
def say(n, good, got): global ok; ok &= bool(good); print(f"{'OK ' if good else 'BAD'} {n}: {got.strip().splitlines()[-1][:110] if got.strip() else ''}")
sys.path.insert(0, H); import skill_run as S
for k, (_, _, must, also) in S.R.items(): say(f'route {k} names real steps', all(s in S.S for s in [*must.split(), *also]), f'{len(must.split())} steps, {len(also)} extra')
used = {s for r in S.R.values() for s in [*r[2].split(), *r[3]]}; say('every skill is on a route', set(S.S) - used <= {'printlog'}, 'off route: ' + ', '.join(set(S.S) - used))
os.makedirs(D); trimesh.creation.box((30, 20, 10)).export(f'{D}/a.stl'); run('start', D, '--route', 'clip', '--name', 'box'); run('set', D, 'stl=a.stl')
c, o = run('report', D); say('nothing run', c == 1 and 'fea missing' in o, o)
c, o = run('do', D, 'fea'); say('files not set', 'set step, study first' in o, o)
run('do', D, 'check-cad'); j = json.load(open(f'{D}/proof/run.json')); say('a closed box passes', j['steps']['check-cad']['result'] == 'pass', str(j['steps']['check-cad']))
m = trimesh.load(f'{D}/a.stl'); m.update_faces([True] * 11 + [False]); m.export(f'{D}/a.stl'); c, o = run('report', D); say('model changed after the check', 'check-cad out of date' in o, o)
run('do', D, 'check-cad'); c, o = run('report', D); say('a box with a hole fails', 'check-cad failed' in o, o)
run('set', D, 'plate=none.3mf'); run('do', D, 'check-design'); c, o = run('report', D); say('a check that never ran is no pass', 'check-design failed' in o, o)
for s in S.R['clip'][2].split(): j = json.load(open(f'{D}/proof/run.json')); j['steps'][s] = dict(result='pass', note='', proof='', at=''); json.dump(j, open(f'{D}/proof/run.json', 'w'))
c, o = run('report', D); say('everything done', c == 0 and o.strip() == 'READY', o)
j['steps'].pop('test-piece'); json.dump(j, open(f'{D}/proof/run.json', 'w')); c, o = run('report', D); say('no test print yet', 'READY TO PRINT THE TEST PIECE' in o, o)
run('skip', D, 'cadquery', 'the exact part was built once and measured, a second build adds nothing here'); run('report', D); say('a skip shows with its reason', 'Skipped, with the reason' in open(f'{D}/SKILLS.md').read(), 'in SKILLS.md')
print('report proven' if ok else 'REPORT BROKEN'); sys.exit(not ok)
