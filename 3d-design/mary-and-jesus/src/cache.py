import numpy as np, glob, os, gzip
from concurrent.futures import ProcessPoolExecutor
def V(p): 
    return np.array([l.split()[1:4] for l in open(p) if l.startswith('v ')],float)
if __name__=='__main__':
    B='ict/FaceXModel/'
    n=V(B+'generic_neutral_mesh.obj'); F=[]
    for l in open(B+'generic_neutral_mesh.obj'):
        if l.startswith('f '): F.append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    fs=sorted(glob.glob(B+'*.obj')); fs=[f for f in fs if 'generic' not in f]
    with ProcessPoolExecutor(4) as ex: vs=list(ex.map(V,fs))
    d={os.path.basename(f)[:-4]:(v-n).astype('f4') for f,v in zip(fs,vs)}
    F4=np.array([f+[-1]*(4-len(f)) for f in F])
    np.savez('ict.npz',neutral=n,F=F4,**d); print(n.shape,F4.shape,n.min(0),n.max(0),max(map(len,F)))
    # MH
    mb='mpfb/src/mpfb/data/3dobjs/base.obj'; v=V(mb); F=[];G=[];g=None
    for l in open(mb):
        if l.startswith('g '): g=l.split()[1]
        if l.startswith('f '): F.append([int(t.split('/')[0])-1 for t in l.split()[1:]]);G.append(g)
    print(v.shape,len(F),set(G) if len(set(G))<200 else len(set(G)),v.min(0),v.max(0))
    np.savez('mh.npz',v=v,F=np.array([f+[-1]*(4-len(f)) for f in F]),G=np.array(G))
