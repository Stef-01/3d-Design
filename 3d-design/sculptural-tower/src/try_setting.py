"""ex3.py STL LABEL [obj.key=val | proj.key=json]...  one ribbed part, sliced with the project's own settings (no presets loaded)"""
import sys,os,subprocess,json; sys.path.insert(0,'/home/user/t3/src'); sys.dont_write_bytecode=True
import plates as pl, trimesh
f,label=sys.argv[1:3]; o=dict(pl.OPT['ribbed']); pr={}
for a in sys.argv[3:]:
    k,v=a.split('=',1); w,k=k.split('.',1)
    if w=='obj': o[k]=v
    else: pr[k]=json.loads(v) if v[0] in '[' else v
s0=pl.settings; pl.settings=lambda *q:{**s0(*q),**pr}
t=trimesh.load(f); c=t.bounds.mean(0); t.apply_translation((165-c[0],160-c[1],-t.bounds[0,2])); p=f'exo/E_{label}.3mf'; pl.write(p,label,[(label,[('part',t,o)])])
r=subprocess.run(['./bs3.sh',p,'1',f'exo/E_{label}'],capture_output=True,text=True).stdout.strip(); print(f'{label}: '+r.replace('plate 1: ',''),flush=True)
