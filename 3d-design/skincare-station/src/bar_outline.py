"""Saves the plan of the lower lock bar and the sleeve's sizes for bar_exact.py.  python src/bar_outline.py"""
import json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import station as st, station2 as s2
D = s2.D; q = s2.SPR; P = max((st.Polygon(p) for p in s2.bar('f').slice(D['f0']+.5).to_polygons()), key=lambda p: p.area).buffer(0).buffer(-.15).buffer(.15).simplify(.06)
json.dump(dict(bar=[list(c) for c in P.exterior.coords][:-1], t=s2.C['deck_t'], sleeve=dict(r=q['bore']/2-.3, h=D['ft']-D['zb'], ri=q['d']/2+.7, lift=q['lift'])), open(f'{H}/bar_outline.json', 'w'))
