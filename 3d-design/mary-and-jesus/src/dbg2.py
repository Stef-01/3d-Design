import pickle,numpy as np,trimesh
D=pickle.load(open('final.pkl','rb')); K=D['cuts']; o=pickle.load(open('parts.pkl','rb'))
W=lambda V:(np.asarray(V)-[0,0,K['bot']])*K['s']+[0,0,17]
for k in ('mary_face','jesus_head'):
    for c in ('skin','white','dark','lips'):
        for q in D['fine'][k][c].split(only_watertight=False): print(k,c,q.bounds.round(1).tolist(),round(q.volume,2))
for e in ('eye_ml','eye_mr'): v=W(o[e][0]); print(e,v.min(0).round(1),v.max(0).round(1))
