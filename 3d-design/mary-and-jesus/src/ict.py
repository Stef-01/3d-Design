import numpy as np
D=np.load('/tmp/w/ict.npz'); N=D['neutral']; F=D['F']
# parts polygons
P=dict(face=(0,9230),back=(9230,11144),mouth=(11144,13226),sock=(13226,14034),gums=(14034,17006),teeth=(17006,21496),scl_l=(21496,22296),iris_l=(22296,23094),scl_r=(23094,23894),iris_r=(23894,24692),lash=(25304,26384))
def head(ident={},expr={}):
    v=N.copy()
    for k,w in ident.items(): v+=D['identity%03d'%k]*w
    for k,w in expr.items():
        if k in D: v+=D[k]*w
        else: v+=(D[k+'_L']+D[k+'_R'])*w
    return v
def faces(*parts): return np.concatenate([F[P[p][0]:P[p][1]] for p in parts])
def zup(v): return np.stack([v[:,0],-v[:,2],v[:,1]],1)  # face looks to -Y, z up
