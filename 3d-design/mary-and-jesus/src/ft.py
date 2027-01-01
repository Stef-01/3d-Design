from split import *
D=np.load('cov.npz'); K=pickle.load(open('cuts.pkl','rb')); Z=np.load('lab.npz'); shp=tuple(Z['shp']); n=int(np.prod(shp)); L={k:np.unpackbits(Z[k],count=n).reshape(shp).astype(bool) for k in('gown','rust','gold','blue')}
f=D['bfeet']>127; lb,c=ndi.label(f); lo=K['lo']; vx=K['vx']
for i in range(1,c+1):
    m=lb==i
    if m.sum()<200: continue
    ii=np.argwhere(m); print(i,m.sum()*vx**3/1000,(ii.min(0)*vx+lo).round(1),(ii.max(0)*vx+lo).round(1),{k:round(float((L[k]&m).sum()/m.sum()),2) for k in L},'dress',round(float(((D['dress']>127)&m).sum()/m.sum()),2),'gowncov',round(float(((D['gown']>127)&m).sum()/m.sum()),2))
print({k:np.round(K['cuts'][k][0],1) for k in ('fL','fR','mL','mR','bL')},{k:np.round(K['cuts'][k][1],2) for k in ('fL','fR','mL','mR','bL')})
