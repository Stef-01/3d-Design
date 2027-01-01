import zipfile, re, hashlib, sys
def plate(p, n):
    z=zipfile.ZipFile(p); cfg=z.read('Metadata/model_settings.config').decode(); pl=re.findall(r'<plate>.*?</plate>',cfg,re.S)[n]; ids=re.findall(r'object_id" value="(\d+)"',pl); m=z.read('3D/3dmodel.model').decode(); out={}
    for i in ids:
        o=re.search(rf'<object id="{i}">.*?</object>',cfg,re.S).group(0); name=re.search(r'key="name" value="([^"]*)"',o).group(1); f=re.search(rf'<object id="{i}".*?p:path="/([^"]+)"',m,re.S).group(1); tr=re.search(rf'<item objectid="{i}"[^>]*transform="([^"]*)"',m).group(1); mesh=re.search(r'<mesh>.*</mesh>',z.read(f).decode(),re.S).group(0); md=re.findall(r'<metadata key="(?!name|matrix)([^"]+)" value="([^"]*)"',o); out[name]=(hashlib.md5(mesh.encode()).hexdigest(),tr,str(md))
    return out, re.search(r'plater_name" value="([^"]*)"',pl).group(1), z.read('Metadata/project_settings.config')
a,na,sa=plate(sys.argv[1],0); b,nb,sb=plate(sys.argv[2],0); print(na==nb, len(a), len(b), 'same settings', sa==sb); 
for k in sorted(set(a)|set(b)): 
    if a.get(k)!=b.get(k): print('DIFF',k,[x==y for x,y in zip(a.get(k,('',)*3),b.get(k,('',)*3))], a.get(k,('','',''))[1:], b.get(k,('','',''))[1:])
print('compared')
