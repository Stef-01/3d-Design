import zipfile,sys,glob,numpy as np,xml.etree.ElementTree as E,itertools,os
n={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
for f in sorted(glob.glob('/mnt/project-files/3d-design/aeroponic-tower/print_files/*/*.3mf')):
    z=zipfile.ZipFile(f); s=E.fromstring(z.read('3D/Objects/object_1.model')); r=E.fromstring(z.read('3D/3dmodel.model')); E.fromstring(z.read('Metadata/model_settings.config')); V={}
    for o in s.iter('{%s}object'%n['m']):
        v=np.array([[float(q.get(c)) for c in 'xyz'] for q in o.iter('{%s}vertex'%n['m'])]); t=np.array([[int(q.get(c)) for c in ('v1','v2','v3')] for q in o.iter('{%s}triangle'%n['m'])]); V[o.get('id')]=(v,np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6)
    O={o.get('id'):[c.get('objectid') for c in o.iter('{%s}component'%n['m'])] for o in r.iter('{%s}object'%n['m'])}; vol=0; lo=[9e9]*3; hi=[-9e9]*3
    for i in r.iter('{%s}item'%n['m']):
        T=np.array(list(map(float,i.get('transform').split()))).reshape(4,3)
        for c in O[i.get('objectid')]: q=V[c][0]@T[:3]+T[3]; lo=np.minimum(lo,q.min(0)); hi=np.maximum(hi,q.max(0)); vol+=V[c][1]
    ok=lo[0]>=0 and lo[1]>=0 and hi[0]<=330 and hi[1]<=320 and lo[2]>-.01 and hi[2]<=325
    print('OK ' if ok else 'BAD',f.split('print_files/')[1],np.round(lo,1),np.round(hi,1),round(vol*1.28e-3),'g solid')
