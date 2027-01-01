#!/usr/bin/env python3
"""A copy of a Bambu file with the A2L's settings saved inside, so it opens ready to slice. The original is never touched.
  save_settings.py OLD.3mf NEW.3mf --filament 'Bambu PETG HF @BBL A2L' [--colours '#C9C5BC,#2B2D33'] [--process '0.12mm High Quality @BBL A2L'] [--set wall_loops=3 ...]
For a file that holds shapes only (line 9 of check_design.py says NOT RUN). Walls, brims and print order already set on its parts and plate still count."""
import argparse, json, os, sys, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_check')); import a2l_project as a, bbl_profile
p = argparse.ArgumentParser(); p.add_argument('old'); p.add_argument('new'); p.add_argument('--filament', action='append', help='once for all, or once per colour in slot order'); p.add_argument('--process'); p.add_argument('--colours'); p.add_argument('--set', nargs='*', default=[]); q = p.parse_args()
z = zipfile.ZipFile(q.old); names = z.namelist()
if 'Metadata/project_settings.config' in names: sys.exit('this file already holds settings: change them in Bambu Studio, or build it again')
if os.path.exists(q.new): sys.exit('that name is taken: ' + q.new)
hexes = q.colours.split(',') if q.colours else ['#808080']; fil = q.filament or ['Bambu PLA Basic @BBL A2L 0.4 nozzle']; fil = fil * len(hexes) if len(fil) == 1 else fil
S = a.settings(hexes, fil[0]); per = set(json.load(open(f'{a.TPL}/per_filament_keys.json'))) | {'filament_settings_id', 'filament_ids'}
for i, f in enumerate(fil):
    if f != fil[0]: o = a.settings(hexes, f); [S[k].__setitem__(i, o[k][i]) for k in per if isinstance(S.get(k), list) and len(S[k]) == len(hexes) and isinstance(o.get(k), list) and len(o[k]) == len(hexes)]
if q.process: S.update({k: v for k, v in bbl_profile.load('process', q.process).items() if k not in a.META}); S['print_settings_id'] = q.process
own = dict(x.split('=', 1) for x in q.set); S.update(own); d = S['different_settings_to_system']; d[0] = ';'.join(sorted(own)); S['different_settings_to_system'] = d
a.recopy(q.old, q.new, add=S); print(f'{os.path.basename(q.new)}: {S["print_settings_id"]}, {" + ".join(dict.fromkeys(fil))}, {len(hexes)} colour(s)' + (', ' + ', '.join(f'{k} {v}' for k, v in own.items()) if own else ''))
