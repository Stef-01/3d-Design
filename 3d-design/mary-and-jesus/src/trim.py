"""last fit: take off whatever would still touch a neighbour while a small part slides home"""
import pickle,numpy as np,trimesh,manifold3d as mf,time
T='/tmp/w/'; D=pickle.load(open(T+'final.pkl','rb')); B,F=D['body'],D['fine']; t0=time.time()
M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4')))
def back(x): q=x.to_mesh(); return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def box(lo,hi): return mf.Manifold.cube(tuple(float(x) for x in np.array(hi)-lo)).translate(tuple(float(x) for x in lo))
def clear(k,tools,d,dist,gap=.12):
    parts={c:m for c,m in F[k].items() if c!='meta'}; allm=[m.bounds for m in parts.values()]; tools=[h.simplify(.03) for h in tools]; lo=np.min([b[0] for b in allm],0); hi=np.max([b[1] for b in allm],0); d=np.array(d,float)/np.linalg.norm(d); u=np.cross(d,(0.3,.5,.8)); u/=np.linalg.norm(u); w=np.cross(d,u); before=after=0
    for t in np.r_[0:2:.5,2:dist:1.]:
        qs=[]
        for h in tools:
            h=h^box(lo+d*t-1,hi+d*t+1)
            if h.is_empty(): continue
            for o in (0*u,u*gap,-u*gap,w*gap,-w*gap): qs.append(h.translate(tuple(-d*t+o)))
        if not qs: continue
        tool=mf.Manifold.batch_boolean(qs,mf.OpType.Add)
        for c in parts:
            a=M(parts[c]); v=(a^tool).volume()
            if v>1e-4: before+=v*(c=='all' or 'all' not in parts); parts[c]=back(a-tool)
    for c in parts:
        ps=M(parts[c]).decompose(); keep=[p for p in ps if p.volume()>.05]
        if keep and len(keep)<len(ps): parts[c]=back(mf.Manifold.batch_boolean(keep,mf.OpType.Add))
    print(k,'trimmed mm3',round(before,1),'time',round(time.time()-t0),flush=True); return k,parts
f=lambda k:F[k]['meta']; ax=lambda k:f(k)['a']
J=[('mary_hair',['gold'],f('mary_face')['R']@np.array([0,-1.,0]),32,.12),('mary_face',['gold'],f('mary_face')['R']@np.array([0,-1.,0]),32,.12),('jesus_hair',['head'],f('jesus_hair')['d'],20,.08),('jesus_head',['gown'],f('jesus_head')['ax'],10,.1),('jesus_foot_L',['gown'],ax('jesus_foot_L'),16,.1),('jesus_foot_R',['gown'],ax('jesus_foot_R'),16,.1),
   ('mary_right_hand',['gown','rust_upper'],(.2,-1,.6),12,.12),('mary_left_hand',['gown','rust_upper'],ax('mary_left_hand'),14,.12),('jesus_hand',['gown'],ax('jesus_hand'),7,.08)]
def run(j): k,ts,d,n,g=j; return clear(k,[M(F['jesus_head']['all'] if q=='head' else B[q]) for q in ts],d,n,g)
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as p:
        for k,parts in p.imap_unordered(run,J): F[k].update(parts)
    pickle.dump(D,open(T+'final.pkl','wb')); print('saved',round(time.time()-t0))
