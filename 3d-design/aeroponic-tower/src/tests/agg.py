import json,collections
d=collections.defaultdict(list)
for l in open('/mnt/project-files/3d-design/aeroponic-tower/src/tests/results/water.jsonl'): r=json.loads(l); d[r['cand']+'-'+r['feed'],r['tilt']].append(r)
for k,v in sorted(d.items()):
    f=lambda q:[x[q] for x in v]; print(k,len(v),'cv %.2f-%.2f worst %.2f-%.2f dry %d-%d out %.1f-%.1f stuck max %.1f'%(min(f('cv')),max(f('cv')),min(f('worst')),max(f('worst')),min(f('dry')),max(f('dry')),min(f('outside_pct')),max(f('outside_pct')),max(f('stuck_pct'))))
