import pickle,numpy as np,manifold3d as mf
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']; M=lambda m:mf.Manifold(mf.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4')))
P={k:M(B[k]) for k in B if k!='pin'}; 
for k in F: P[k]=M(F[k]['all'] if 'all' in F[k] else F[k][[c for c in F[k] if c!='meta'][0]])
def hit(ks,d,obs,ts=(0,.5,1,2,3,5,8,12,20,30,45,60)):
    u=np.array(d,float)/np.linalg.norm(d); o={}
    for t in ts:
        for a in ks:
            q=P[a].translate(tuple(u*t))
            for b in obs:
                x=q^P[b]; v=x.volume()
                if v>.05: o.setdefault((a,b),[]).append((t,round(v,1),round(2*v/max(x.surface_area(),1e-6),3)))
    return o
f=lambda k:F[k]['meta']; d0=f('mary_face')['R']@np.array([0,-1.,0])
# the order in the guide: Jesus is put together on the bench first, then the whole child slides in
S=[('feet R',['jesus_foot_R'],f('jesus_foot_R')['a'],['gown']),('feet L',['jesus_foot_L'],f('jesus_foot_L')['a'],['gown','jesus_foot_R']),('jesus hand',['jesus_hand'],f('jesus_hand')['a'],['gown']),('jesus head',['jesus_head'],f('jesus_head')['ax'],['gown','jesus_hand']),('jesus hair',['jesus_hair'],f('jesus_hair')['d'],['gown','jesus_head']),
('dress lower',['rust_lower'],(0,-1,0),['blue_lower','blue_upper']),('dress upper',['rust_upper'],(0,-1,0),['blue_lower','blue_upper','rust_lower']),('base',['blue_lower','rust_lower'],(0,0,1),['base']),('scarf',['gold'],(0,0,1),['blue_upper','rust_upper']),('mary hair',['mary_hair'],d0,['gold']),('mary face',['mary_face'],d0,['gold','mary_hair']),
('child',['gown','jesus_foot_L','jesus_foot_R','jesus_hand','jesus_head','jesus_hair'],(0,-1,1),['blue_lower','blue_upper','rust_lower','rust_upper','gold','mary_face','mary_hair']),
('mary right hand',['mary_right_hand'],(.2,-1,.6),list(P)),('mary left hand',['mary_left_hand'],f('mary_left_hand')['a'],list(P))]
if __name__=='__main__':
    for n,ks,d,obs in S:
        r=hit(ks,d,[o for o in obs if o not in ks]); print(n,'clear all the way' if not r else ''); [print('    ',a,'on',b,'(mm out, mm3, mean depth mm)',v) for (a,b),v in r.items()]
