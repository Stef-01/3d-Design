"""stage 2: exclusive, removable body pieces on the 0.45 mm grid"""
from split import *
import scene
D=np.load('/tmp/w/cov.npz'); g=Grid(D['lo'],[1,1,1]); vx=float(D['vx']); s=float(D['s']); bot=float(D['bot']); shp=D['cloak'].shape; g.n=np.array(shp)
C=lambda k:D[k]>127
tomm=lambda p:(np.array(p,float)-[0,0,bot])*s
M,Bb=scene.bodies(); H=pickle.load(open('/tmp/w/parts.pkl','rb'))['H']
X=[ (np.arange(n)*vx+g.lo[i]).astype('f4') for i,n in enumerate(shp)]
def half(p,a): # signed distance to plane
    a=np.array(a)/np.linalg.norm(a); return (X[0][:,None,None]-p[0])*a[0]+(X[1][None,:,None]-p[1])*a[1]+(X[2][None,None,:]-p[2])*a[2]
def fillp(b,r): return fill2d(b.astype('f4'),r)>.5
CL=.18
cloak=C('cloak'); dress=C('dress'); scarf=C('scarf'); log('loaded')
hands=C('hands'); cuts={}
for S in 'LR':
    w=tomm(M.p('wrist.'+S)); e=tomm(M.p('lowerarm01.'+S)); a=(w-e)/np.linalg.norm(w-e); f=tomm(M.p('finger3-2.'+S)); cuts['m'+S]=(w-a*4.0,a,f)
nearL=lambda c,r:((X[0][:,None,None]-c[0])**2+(X[1][None,:,None]-c[1])**2+(X[2][None,None,:]-c[2])**2)<r*r
fore=np.zeros(shp,bool)
for S in 'LR':
    p,a,f=cuts['m'+S]; fore|=hands&(half(p,a)<0)&nearL(p,75)
core=fillp(cloak|dress|fore,2.2); core[:,:,X[2]<0]=False; log('core')
neck=tomm([0,0,132.5])[2]; head=fillp(scarf|(C('skin')&(X[2]>neck)[None,None,:]),1.2); gold=head&(scarf|((X[2]>neck)[None,None,:])); log('gold')
gold&=~cloak; gold&=~sweep(cloak,(0,0,1),shp[2]); log('gold swept')
rust=core&~cloak&~grow(gold,CL); rust&=~sweep(cloak,(0,-1,0),shp[1]); log('rust')
gown=fillp(C('gown'),1.0)&~grow(gold,CL)
bh=C('bhand'); w=tomm(Bb.p('wrist.L')); e=tomm(Bb.p('lowerarm01.L')); a=(w-e)/np.linalg.norm(w-e); cuts['bL']=(w-a*4.0,a,None); gown|=bh&(half(w-a*4.0,a)<0)&nearL(w,30)
bf=C('bfeet')
for S in 'LR':
    w=tomm(Bb.p('foot.'+S)); k=tomm(Bb.p('lowerleg01.'+S)); a=(w-k)/np.linalg.norm(w-k); cuts['f'+S]=(w-a*2.5,a,None)
gown&=~grow(cloak,CL)
gown&=~sweep(cloak|gold,(0,-1,1),max(shp)); log('gown vs cloak')
# where gown and dress meet, the gown keeps its outside; the dress gives way
sl=rust&(half(cuts['mL'][0],cuts['mL'][1])>-60)&(half(cuts['mL'][0],(0,-1,0))>-2)&(np.abs(half(cuts['mL'][0],(0,0,1)))<22)&(X[0][:,None,None]>cuts['mL'][0][0]-12)   # Mary's left sleeve stays, it carries the seat
sleeve=sl&~C('gown'); gown&=~sweep(sleeve,(0,-1,1),max(shp)); log('gown')
def biggest(b,mm3=80):
    l,n=ndi.label(b); 
    if n<2: return b
    z=ndi.sum_labels(np.ones_like(l,'u1'),l,range(1,n+1)); log('  comps',n,'biggest cm3',np.round(np.sort(z)[::-1][:4]*vx**3/1000,2)); return l==(z.argmax()+1)
feet=np.zeros(shp,bool)
for S in 'LR':
    p,a,_=cuts['f'+S]; feet|=bf&(half(p,a)>-6)&nearL(p,25)
rust&=~sweep(grow(feet,CL+.12),(0,1,-1),60); log('feet clear the dress')
def where(b): q=np.argwhere(b); return '' if len(q)==0 else (q.min(0)*vx+g.lo).round().tolist()+(q.max(0)*vx+g.lo).round().tolist()
# the scarf goes on from above: nothing of the dress may sit over it
b1=rust&sweep(gold,(0,0,-1),shp[2]); b2=gold&sweep(rust,(0,0,1),shp[2]); print('dress over scarf cm3',round(b1.sum()*vx**3/1000,2),where(b1),'| scarf under dress cm3',round(b2.sum()*vx**3/1000,2),where(b2))
rust&=~sweep(grow(gold,CL),(0,0,-1),shp[2]); gold=biggest(gold)
# the gown goes in from the front and above: what sits behind the dress along that way becomes dress
gown=biggest(gown); G2=gown&~sweep(rust&~grow(gown,.6),(0,-1,1),max(shp)); freed=gown&~G2; print('gown handed to the dress cm3',round(freed.sum()*vx**3/1000,2),where(freed)); gown=biggest(ndi.binary_opening(G2,iterations=1)); rust|=freed; rust&=~sweep(cloak,(0,-1,0),shp[1]); rust&=~sweep(grow(gold,CL),(0,0,-1),shp[2])
rust&=~grow(gown,CL); rust&=~sweep(gown,(0,1,-1),40)|(half(cuts['mL'][0],(0,0,1))<-400); rust=biggest(rust)
blue=(core|cloak)&~grow(rust|gold|gown,CL); blue[:,:,X[2]<0]=False
blue&=cloak|~(sweep(rust,(0,1,0),shp[1])|sweep(grow(gold,CL),(0,0,-1),shp[2])|sweep(gown,(0,1,-1),60)); blue=ndi.binary_opening(blue,iterations=1)|(blue&cloak); blue=biggest(blue); log('blue')
for k,b in dict(gown=gown,rust=rust,gold=gold,blue=blue).items(): print(k,round(b.sum()*vx**3/1000,1),'cm3',[ (round(float(X[i][np.where(b.any(tuple(j for j in range(3) if j!=i)))[0][[0,-1]]][0]),1),round(float(X[i][np.where(b.any(tuple(j for j in range(3) if j!=i)))[0][[0,-1]]][1]),1)) for i in range(3)])
np.savez_compressed('/tmp/w/lab.npz',gown=np.packbits(gown),rust=np.packbits(rust),gold=np.packbits(gold),blue=np.packbits(blue),shp=shp); pickle.dump(dict(cuts=cuts,lo=g.lo,vx=vx,s=s,bot=bot),open('/tmp/w/cuts.pkl','wb')); log('saved')
