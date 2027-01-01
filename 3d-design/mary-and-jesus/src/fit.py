"""do the parts fit: overlap between neighbours in place, and while each slides in (order of assembly)"""
import pickle,numpy as np,manifold3d as mf,itertools
D=pickle.load(open('/tmp/w/final.pkl','rb')); B,F=D['body'],D['fine']; M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
P={k:M(B[k]) for k in B if k!='pin'}
for k in F: P[k]=M(F[k]['all'] if 'all' in F[k] else F[k][[c for c in F[k] if c!='meta'][0]])
bb={k:np.array(p.bounding_box()) for k,p in P.items()}
ov=lambda a,b:max(0,(a^b).volume())
print('in place, overlap mm3 over 0.05:')
for a,b in itertools.combinations(P,2):
    if (bb[a][:3]<bb[b][3:]).all() and (bb[b][:3]<bb[a][3:]).all():
        v=ov(P[a],P[b])
        if v>.05: print('  ',a,b,round(v,2))
ff=lambda k:F[k]['meta']; done=[]; G=['gown','jesus_foot_L','jesus_foot_R','jesus_hand']
S=[(['blue_lower','blue_upper'],None),(['rust_lower'],(0,-1,0)),(['rust_upper'],(0,-1,0)),(['gold'],(0,0,1)),(['mary_hair'],ff('mary_hair')['R']@np.array([0,-1.,0])),(['mary_face'],ff('mary_face')['R']@np.array([0,-1.,0])),(G,(0,-1,1)),(['jesus_head'],ff('jesus_head')['ax']),(['jesus_hair'],ff('jesus_hair')['d']),(['mary_right_hand'],(.2,-1,.6)),(['mary_left_hand'],ff('mary_left_hand')['a'])]
for ks,d in S:
    if d is not None:
        d=np.array(d,float); d/=np.linalg.norm(d); r=[]
        for t in (.5,2,5,12,30,60): r.append(round(sum(ov(P[a].translate(tuple(d*t)),P[b]) for a in ks for b in done),1))
        print(ks[0],'sliding, overlap mm3 at .5 2 5 12 30 60 mm out:',r,flush=True)
    done+=ks
