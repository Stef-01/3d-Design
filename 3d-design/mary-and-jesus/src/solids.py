import sys; sys.path.insert(0,'/tmp/w')
from rnd import *; import scene,ict,mh,feat,hair,faces,numpy as np
def ev(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=e.to_mesh(); V=np.zeros(len(q.vertices)*3); q.vertices.foreach_get('co',V); q.calc_loop_triangles(); T=np.zeros(len(q.loop_triangles)*3,int); q.loop_triangles.foreach_get('vertices',T); e.to_mesh_clear(); return V.reshape(-1,3),T.reshape(-1,3)
def thick(V,F,t,off=0,sub=0):
    o=obj('t',V,F); 
    if sub: m=o.modifiers.new('u','SUBSURF'); m.levels=sub
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=t; m.offset=off; m.use_even_offset=False
    r=ev(o); bpy.data.objects.remove(o); return r
def sub(V,F,l=1):
    o=obj('t',V,F); m=o.modifiers.new('u','SUBSURF'); m.levels=l; r=ev(o); bpy.data.objects.remove(o); return r
def join(ps):
    V=[];F=[];n=0
    for v,f in ps:
        f=np.asarray(f); 
        if f.shape[1]==4: f=feat.tri(f)
        V.append(v);F.append(f+n);n+=len(v)
    return np.concatenate(V),np.concatenate(F)
def vox(ps,size,smooth=0,name='v'):
    V,F=join(ps); o=obj('t',V,F); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=size; m.use_smooth_shade=True
    if smooth: m=o.modifiers.new('sm','SMOOTH'); m.iterations=smooth; m.factor=.5
    r=ev(o); bpy.data.objects.remove(o); return r
def L(n): d=np.load(f'/tmp/w/{n}.npz'); return d['v'],d['f']
def torus(c,R,r,normal,n=64,k=14,ry=None,wav=None):
    nr=scene.nrm(normal); e1=scene.nrm(np.cross(nr,[0.3,1,0.1])); e2=np.cross(nr,e1); a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,2*np.pi,k,endpoint=False); ry=ry or r
    A,B=np.meshgrid(a,b,indexing='ij'); rr=R+r*np.cos(B); w=(0 if wav is None else wav(A))
    P=np.array(c)+(rr*np.cos(A))[...,None]*e1+(rr*np.sin(A))[...,None]*e2+(ry*np.sin(B)+w)[...,None]*nr
    f=[[i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k] for i in range(n) for j in range(k)]; return P.reshape(-1,3),np.array(f)
def ico(c,r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=r,location=c); o=bpy.context.object; v=np.array([o.matrix_world@x.co for x in o.data.vertices]); f=np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in o.data.polygons]); bpy.data.objects.remove(o); return v,f
def plinth(poly,ztop,h):
    # stone plinth with a soft moulding; rings are inward/outward offsets of one outline
    prof=[(0.0,ztop-h),(0.0,ztop-h*.42),(-.35,ztop-h*.34),(-.75,ztop-h*.28),(-.75,ztop-h*.20),(-.45,ztop-h*.10),(-.55,ztop-h*.03),(-.80,ztop)]
    n=360; R=[]; c=np.array(poly.centroid.coords[0])
    for d,z in prof:
        q=np.array(poly.buffer(d+.8,quad_segs=24).exterior.coords)[:-1]; a=np.arctan2(q[:,1]-c[1],q[:,0]-c[0]); r=np.hypot(*(q-c).T); o=np.argsort(a); t=np.linspace(-np.pi,np.pi,n,endpoint=False); rr=np.interp(t,a[o],r[o],period=2*np.pi); R.append(np.stack([c[0]+rr*np.cos(t),c[1]+rr*np.sin(t),np.full(n,z)],1))
    V=np.concatenate(R+[[[c[0],c[1],prof[0][1]]],[[c[0],c[1],ztop]]]); f=[]
    for i in range(len(prof)-1):
        for j in range(n): k=(j+1)%n; f+=[[i*n+j,i*n+k,(i+1)*n+k],[i*n+j,(i+1)*n+k,(i+1)*n+j]]
    m=len(prof)*n
    for j in range(n): k=(j+1)%n; f+=[[m,k,j],[m+1,(len(prof)-1)*n+j,(len(prof)-1)*n+k]]
    return V,np.array(f)
def lipsoft():
    n=ict.head({0:2.0}); P=n[[feat.MP[i] for i in range(48,60)]]
    from scipy.interpolate import splprep,splev
    tck,_=splprep(np.r_[P,P[:1]].T,s=0,per=1); C=np.stack(splev(np.linspace(0,1,240),tck),1)
    from matplotlib.path import Path as MPath
    q=n[:14034]; ins=MPath(C[:,:2]).contains_points(q[:,:2]); from scipy.spatial import cKDTree
    d=cKDTree(C).query(q)[0]; w=np.full(len(n),-1.0); w[:14034]=np.where(ins&(q[:,2]>8.6),1,-1)*np.minimum(d,.5); w[11248:]=-1
    return .5+w
def parts(mx=scene.MARY,bx=scene.JES,cl=.22,fc=.09):
    """clean solids per colour in scene cm"""
    reset(); H=scene.heads(scene.CFG,mx,bx); M,B=scene.bodies(); mv,bv=M.pose(),B.pose(); bf=mh.grp('body'); out={}
    wM=lambda *k:M.W[:,[M.ix[b] for b in M.order if any(x in b for x in k)]].sum(1); wB=lambda *k:B.W[:,[B.ix[b] for b in B.order if any(x in b for x in k)]].sum(1)
    out['scarf']=vox([thick(*L('scarf_t'),1.1,off=1)],cl,5)
    import pattern; V_,T_=out['scarf']; out['scarfpat']=pattern.mottle(V_)
    out['cloak']=vox([thick(*L('cloak_t'),1.0,off=0,sub=1)],cl,2)
    core=feat.tri(bf); core=core[(mv[core][:,:,2].max(1)<137)]; ncore=feat.vnorm(mv,core)
    ab=wM('wrist','finger','metacarpal','lowerarm')<.05; core=core[ab[core].all(1)]
    dv,df=L('dress'); 
    out['dress']=vox([thick(dv,df,1.0,0),thick(*L('bodice_t'),1.0,0),thick(mv+ncore*.7,core,1.6,-1)],cl,2)
    nk=B.p('neck01'); up=scene.nrm(H['cb']-nk); 
    import trimesh
    fs0=ict.faces('face','back'); tb=trimesh.Trimesh(H['b'],feat.tri(fs0),process=False); hb_=scene.CFG['b_head']; ax=scene.headR(hb_['yaw'],hb_['pitch']*.4,0)@np.array([0,.10,1.]); ax=scene.nrm(ax)
    pn=nk+ax*.75; sec=tb.section(ax,pn); pts=max(sec.discrete,key=len); nc=(pts.max(0)+pts.min(0))/2; nr=np.linalg.norm(pts-nc,axis=1); print('neck ring',nc.round(1),nr.min().round(2),nr.max().round(2))
    col=torus(nc-ax*.30,nr.mean()+.10,.50,ax,ry=.42,wav=lambda a:.10*np.sin(9*a)+.06*np.sin(14*a+1))
    bt=feat.tri(bf); okb=(wB('wrist','finger','metacarpal','lowerarm02','foot','toe','lowerleg')<.05)&((bv-nc)@ax<-.3)&(wB('head','jaw','neck02','neck03','oculi','special','levator','temporalis','risorius','oris','orbicularis','tongue')<.25); bt=bt[okb[bt].all(1)]; nb=feat.vnorm(bv,bt)
    gv,gf=L('gown_t'); gk=((gv[gf[:,0]]-nc)@ax<-.6)&(gv[gf].max(1)[:,2]>0); gf=gf[gk]
    from scipy.spatial import ConvexHull
    rg=torus(nc-ax*.55,nr.mean()+.05,.2,ax)[0]; sh=okb&((bv-nc)@ax>-6.0)&((bv-nc)@ax<-3.0)&(wB('upperarm')<.35); hp=np.r_[rg,(bv+feat.vnorm(bv,bt)*.95)[sh]]; hu=ConvexHull(hp); hs=hu.simplices.copy(); hc=hp.mean(0)
    for i_,t_ in enumerate(hs):
        a_,b_,c_=hp[t_]
        if np.cross(b_-a_,c_-a_)@(a_-hc)<0: hs[i_]=t_[::-1]
    yoke=(hp,hs)
    f0z=(B.p('foot.L')[2]+B.p('foot.R')[2])/2; tg=trimesh.Trimesh(gv,feat.tri(gf),process=False).slice_plane([0,0,f0z+3.2],[.12,.10,1.]); gv,gf=np.array(tg.vertices),np.array(tg.faces)
    def hullof(sel,pad,cut=True):
        lp=np.concatenate([bv[sel]+pad*np.array(u) for u in ((0,-1,0),(0,1,0),(1,0,0),(-1,0,0),(0,0,.8))]); 
        if cut: lp=lp[(lp-[0,0,f0z+3.0])@np.array([.12,.10,1.])>.3]
        lh=ConvexHull(lp); ls=lh.simplices.copy(); lc=lp.mean(0)
        for i_,t_ in enumerate(ls):
            a_,b_,c_=lp[t_]
            if np.cross(b_-a_,c_-a_)@(a_-lc)<0: ls[i_]=t_[::-1]
        return lp,ls
    leghull=hullof(wB('lowerleg')>.6,1.15); lap=hullof(wB('upperleg')>.6,1.0,False)
    out['gown']=vox([thick(gv,gf,.8,0),yoke,leghull,lap,thick(bv+nb*.5,bt,1.4,-1),col],cl*.8,9)
    gV,gT=out['gown']; gn=feat.vnorm(gV,gT); lowz=f0z+3.2; ra=np.clip((lowz+13-gV[:,2])/9,0,1)*np.clip((gV[:,2]-lowz+1.2)/1.0,0,1); cc=gV[gV[:,2]<lowz+8].mean(0); an=np.arctan2(gV[:,1]-cc[1],gV[:,0]-cc[0])
    fold=np.sin(9*an+.9*np.sin(2*an)+.10*(gV[:,2]-lowz))+.45*np.sin(16*an+1.3); side_=np.clip(1-np.abs(gn[:,2])*1.6,0,1); out['gown']=(gV+gn*(.32*fold*ra*side_)[:,None],gT)
    # hands & feet
    sm,sf=sub(mv,bf,2); 
    def pick(v,f,ok): 
        g=f[ok[f].all(1)] if f.shape[1]==3 else f[ok[np.where(f<0,f[:,[0]],f)].all(1)]; return v,g
    hm=wM('wrist','finger','metacarpal')>.02; hm|=wM('lowerarm02')>.55
    out['mhands']=sub(*pick(mv,bf,hm),2); hb=(wB('wrist','finger','metacarpal','lowerarm02')>.05); fat=bv+feat.vnorm(bv,feat.tri(bf))*(.13*np.clip(wB('finger','metacarpal','wrist'),0,1))[:,None]; out['bhand']=sub(*pick(fat,bf,hb),2); ft=wB('foot','toe','lowerleg')>.25; out['bfeet']=sub(*pick(bv,bf,ft),2)
    for k in 'mb':
        fs=ict.faces('face','back','mouth','sock',*(('gums',) if k=='m' else ())); fs=fs[(ict.N[fs][:,:,1].min(1)>(-13 if k=='m' else -14))]
        v=H[k]; out['skin_'+k]=sub(v,fs,2 if k=='m' else 2); 
        lm=lipsoft(); lv,lt=sub(np.c_[lm,ict.N[:,1:]],fs,2); out['lipf_'+k]=lv[lt][:,:,0].mean(1)>.5
        tgt=H['cb'] if k=='m' else H['bt']; 
        for s,(c,r) in H['e'+k].items():
            out[f'eye_{k}{s}']=scene.eyeball(c,r*.985,tgt,iris=.54 if k=='m' else .66); out[f'brow_{k}{s}']=feat.brow(v,s,*((.30,.10,.14) if k=='m' else (.20,.07,.07)))
    FB=ict.faces('face','back'); nv=11248
    rm,G=hair.subd(faces.mary({})[:nv],FB,2); pm,_=hair.subd(H['m'][:nv],FB,2); out['hair_m']=hair.mary_hair(rm,pm,G)
    rb,G=hair.subd(faces.baby({})[:nv],FB,3); pb,_=hair.subd(H['b'][:nv],FB,3); out['hair_b']=hair.soft_curls(rb,pb,G)
    from shapely.geometry import MultiPoint
    pv=np.concatenate([out['cloak'][0],out['dress'][0]]); pv=pv[(pv[:,2]>1.0)&(pv[:,2]<9)][:,:2]; hull=MultiPoint(pv[::7]).convex_hull.buffer(9,quad_segs=24).buffer(-7.4,quad_segs=24); out['base']=plinth(hull,1.0,7.0)
    out['collar']=(nc,ax,nr.min()); out['H']=H; return out
COL=dict(base=(.72,.66,.55),scarf=(.80,.55,.20),cloak=(.13,.33,.58),dress=(.58,.22,.14),gown=(.94,.93,.89),mhands=(.87,.71,.61),bhand=(.93,.77,.68),bfeet=(.93,.77,.68),skin_m=(.87,.71,.61),skin_b=(.93,.77,.68),hair_m=(.18,.11,.07),hair_b=(.70,.48,.25))
def draw(o,skip=()):
    for k,c in COL.items():
        if k in skip: continue
        v,f=o[k]; x=obj(k,v,f,c,rough=.6)
        if k=='scarf' and 'scarfpat' in o: two_tone(x,o['scarfpat'],c,(.55,.20,.10))
        if k.startswith('skin'):
            w=o.get('lipf_'+k[-1]); 
            if w is not None: x.data.materials.append(mat('lip',(.70,.36,.32) if k[-1]=='m' else (.88,.60,.54))); x.data.polygons.foreach_set('material_index',w.astype(int))
    for k in 'mb':
        for s in 'lr':
            P,F,kd=o[f'eye_{k}{s}']; e=obj('e',P,F,(.93,.92,.90),rough=.35); e.data.materials.append(mat('i',(.20,.11,.07),.3)); e.data.polygons.foreach_set('material_index',kd.astype(int))
            obj('w',*o[f'brow_{k}{s}'],(.22,.13,.08) if k=='m' else (.55,.36,.18))
def shoot(name,views,wh,samples=16):
    ps=[]
    for i,(c,az,el,R) in enumerate(views):
        for o in list(bpy.data.objects):
            if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
        lights(R,c,yaw=az*.6 if abs(az)<120 else 180); cam(az,el,c,R*6.5,lens=85); p=f'/tmp/w/o/{name}_{i}.png'; render(p,*wh,samples); ps.append(p)
    sheet(ps,f'/tmp/w/o/{name}.png',len(ps))
if __name__=='__main__':
    import pickle,time; t=time.time(); o=parts(); pickle.dump(o,open('/tmp/w/parts.pkl','wb')); print('parts',round(time.time()-t,1),{k:len(v[1]) for k,v in o.items() if isinstance(v,tuple)})
