import numpy as np, trimesh, json, sys, zipfile
D='/mnt/project-files/3d-design/doberman/a2l_combo/'
S=0.915; ANG=np.radians(139.5); BX,BY=330,320
src_one='/mnt/project-files/3d-design/doberman/v5_sleek_tested/Doberman_Biscoff_v5_fullsize_unsplit.stl'
ref=trimesh.load('/tmp/w3/mc_all.stl')   # same body without engraving, defines the placement
def xf(t):
    t=t.copy(); t.apply_scale(S)
    t.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    t.apply_transform(trimesh.transformations.rotation_matrix(ANG,[0,0,1]))
    return t
r=xf(ref); b=r.bounds; T=np.array([BX/2-(b[0,0]+b[1,0])/2, BY/2-(b[0,1]+b[1,1])/2, -b[0,2]])
def place(t):
    t=xf(t); t.apply_translation(T); return t
one=place(trimesh.load(src_one)); black=place(trimesh.load('/tmp/w3/mc_black.stl')); tan=place(trimesh.load('/tmp/w3/mc_tan.stl'))
for t,n in [(one,'Doberman_Biscoff_A2L_92pct_onecolour'),(black,'Doberman_Biscoff_A2L_92pct_multicolour_black'),(tan,'Doberman_Biscoff_A2L_92pct_multicolour_tan')]:
    t.export(D+n+'.stl'); print(n,'bounds',t.bounds.round(1).tolist(),'watertight',t.is_watertight)
sc=trimesh.Scene(); sc.add_geometry(one,node_name='Doberman one colour',geom_name='Doberman one colour'); sc.export(D+'Doberman_Biscoff_A2L_92pct_onecolour.3mf')
sc=trimesh.Scene(); sc.add_geometry(black,node_name='black body',geom_name='black body'); sc.add_geometry(tan,node_name='tan markings and Biscoff',geom_name='tan markings and Biscoff'); sc.export(D+'Doberman_Biscoff_A2L_92pct_multicolour.3mf')
# PrusaSlicer project 3MF: one object, two volumes with extruders 1 (black) and 2 (tan)
V=np.vstack([black.vertices,tan.vertices]); F=np.vstack([black.faces,tan.faces+len(black.vertices)])
nb=len(black.faces)
verts='\n'.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x,y,z in V)
tris='\n'.join(f'<triangle v1="{a}" v2="{b_}" v3="{c}"/>' for a,b_,c in F)
model=f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<resources><object id="1" type="model"><mesh><vertices>
{verts}
</vertices><triangles>
{tris}
</triangles></mesh></object></resources>
<build><item objectid="1"/></build></model>'''
cfg=f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
<object id="1" instances_count="1">
<metadata type="object" key="name" value="Doberman"/>
<volume firstid="0" lastid="{nb-1}"><metadata type="volume" key="name" value="black"/><metadata type="volume" key="volume_type" value="ModelPart"/><metadata type="volume" key="extruder" value="1"/></volume>
<volume firstid="{nb}" lastid="{len(F)-1}"><metadata type="volume" key="name" value="tan"/><metadata type="volume" key="volume_type" value="ModelPart"/><metadata type="volume" key="extruder" value="2"/></volume>
</object>
</config>'''
ct='''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'''
rels='''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'''
with zipfile.ZipFile('/tmp/w3/mc_prusa.3mf','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',ct); z.writestr('_rels/.rels',rels); z.writestr('3D/3dmodel.model',model); z.writestr('Metadata/Slic3r_PE_model.config',cfg)
print('prusa project written; tower corner free near (25,25)')
