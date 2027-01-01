from split import *
Z=np.load('lab3.npz'); shp=tuple(Z['shp']); n=int(np.prod(shp)); L={k:np.unpackbits(Z[k],count=n).reshape(shp).astype(bool)[::3,::3,::3] for k in('gown','rust','gold','blue')}
v=(.45*3)**3; E=lambda b:ndi.binary_erosion(b,iterations=1)
def hit(a,b,d): return round(float((a&sweep(E(b),d,140)).sum()*v/1000),1)       # part of a that runs into b when a moves along d
lo=np.load('cov.npz')['lo']; K=pickle.load(open('cuts.pkl','rb'))
for d in ((0,-1,1),(0,-1,0)):
    r=E(L['rust']); path=sweep(E(L['gown']),tuple(-x for x in d),140); blk=r&path; l,c=ndi.label(ndi.binary_dilation(blk)&L['rust'])
    for i in range(1,c+1):
        m=(l==i)&blk
        if m.sum()*v<150: continue
        ii=np.argwhere(m)*1.35+lo; print(d,'rust in the way cm3',round(m.sum()*v/1000,2),ii.min(0).round(),ii.max(0).round(),'gown behind it cm3',round(float((L['gown']&sweep(m,d,140)).sum()*v/1000),1))
print({k:np.round(K['cuts'][k][0]) for k in('mL','mR')})
