import pickle,numpy as np,trimesh
D=pickle.load(open('/tmp/w/final.pkl','rb'))
for g in ('body','fine'):
    for k,p in D[g].items():
        for c,m in (p.items() if isinstance(p,dict) else [('',p)]):
            if c in('meta',): continue
            s=[round(float(x.volume),1) for x in m.split(only_watertight=False)]; neg=[v for v in s if v<-.5]
            print(k,c,'bits',len([v for v in s if v>.05]),'hollows inside mm3',sorted(neg)[:6])
