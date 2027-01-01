import numpy as np, gzip, json, glob, os
T='/tmp/w/mpfb/src/mpfb/data/targets/'
M=np.load('/tmp/w/mh.npz'); V0=M['v']; F=M['F']; G=M['G']
def tgt(p):
    d=np.zeros_like(V0)
    for l in gzip.open(T+p+'.target.gz','rt'):
        if l.startswith('#') or not l.strip(): continue
        a=l.split(); d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
def body(macros,extra={}):
    v=V0.copy()
    for k,w in macros.items(): v+=w*tgt('macrodetails/'+k)
    for k,w in extra.items(): v+=w*tgt(k)
    return v
def grp(*names): return F[np.isin(G,names)]
def joint(v,n): return v[np.unique(F[G=='joint-'+n])].mean(0)
def zup(v): return np.stack([v[:,0],-v[:,2],v[:,1]],-1)
BABY={'caucasian-male-baby':.5,'asian-male-baby':.0,'caucasian-female-baby':.5,'universal-male-baby-averagemuscle-averageweight':.5,'universal-female-baby-averagemuscle-averageweight':.5}
WOMAN={'caucasian-female-young':1.,'universal-female-young-averagemuscle-averageweight':1.}
