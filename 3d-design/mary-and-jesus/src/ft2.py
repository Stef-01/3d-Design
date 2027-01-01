import sys; sys.path.insert(0,'/tmp/w'); import scene,pickle,numpy as np
M,B=scene.bodies(); 
for n in ('pelvis.L','upperleg01.L','upperleg01.R','lowerleg01.L','lowerleg01.R','foot.L','foot.R','toe1-1.L','toe1-1.R'): print(n,B.p(n).round(1))
o=pickle.load(open('parts.pkl','rb')); V=o['dress'][0]
for z in (100,96,92,88):
    for x in (6,9,12,15,18): 
        m=(abs(V[:,2]-z)<1)&(abs(V[:,0]-x)<1); print(z,x,V[m,1].min().round(1) if m.any() else None,end=' | ')
    print()
G=o['gown'][0]; print('gown low z',G[:,2].min(), G.min(0),G.max(0))
