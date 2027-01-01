"""Write the A2L Doberman as Bambu Studio project 3MFs with every part on its own filament slot."""
import sys, json, zipfile, io, numpy as np, trimesh
SK='/mnt/project-files/skills/3d-design'; sys.path.insert(0,SK+'/_check')
import bbl_profile, bambu_flush
TPL=SK+'/bambu-studio-ai__heyixuan2/scripts/bambu_studio_ai/color/bambu_template/'
D='/mnt/project-files/3d-design/doberman/a2l_combo/'
S=0.915; ANG=np.radians(139.5); BX,BY=330,320
BLACK,TAN='#1A1A1A','#C27A3A'
def xf(t):
    t=t.copy(); t.apply_scale(S)
    t.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    t.apply_transform(trimesh.transformations.rotation_matrix(ANG,[0,0,1])); return t
r=xf(trimesh.load('/tmp/w3/mc_all.stl')); b=r.bounds; TR=np.array([BX/2-(b[0,0]+b[1,0])/2, BY/2-(b[0,1]+b[1,1])/2, -b[0,2]])
def place(p): t=xf(trimesh.load(p)); t.apply_translation(TR); return t
def settings(colours):
    s=json.load(open(TPL+'project_settings.config')); pf=json.load(open(TPL+'per_filament_keys.json')); n=len(colours)
    M=bbl_profile.load('machine','Bambu Lab A2L 0.4 nozzle'); P=bbl_profile.load('process','0.20mm Standard @BBL A2L'); F=bbl_profile.load('filament','Bambu PLA Basic @BBL A2L 0.4 nozzle')
    for src in (M,P):
        for k,v in src.items():
            if k in s and k not in pf and k not in ('name','inherits','from','setting_id','instantiation','type'): s[k]=v
    for k in pf:
        if k in F: v=F[k]; s[k]=(list(v[:1]) if isinstance(v,list) else [v])*n
        else: s[k]=list(s[k][:1])*n
    ids=(F['filament_id'],)*2
    s.update({'printer_settings_id':'Bambu Lab A2L 0.4 nozzle','print_settings_id':'0.20mm Standard @BBL A2L','default_print_profile':'0.20mm Standard @BBL A2L',
      'filament_settings_id':['Bambu PLA Basic @BBL A2L 0.4 nozzle']*n,'printer_model':'Bambu Lab A2L','printable_area':['0x0','330x0','330x320','0x320'],'printable_height':'325',
      'filament_colour':[c.upper() for c in colours],'filament_self_index':[str(i+1) for i in range(n)],'filament_map':['1']*n,'filament_nozzle_map':['1']*n,'filament_volume_map':['0']*n,
      'flush_volumes_matrix':[str(0 if i==j else bambu_flush.purge(colours[i],colours[j],ids=ids)) for i in range(n) for j in range(n)],'flush_volumes_vector':['140']*(2*n),
      'different_settings_to_system':['']*(n+2),'inherits_group':['']*(n+2),
      # our strength and print choices: 4 walls, 30% gyroid, tree supports, 5 mm outer brim, purge into infill
      'wall_loops':'4','sparse_infill_density':'30%','sparse_infill_pattern':'gyroid','enable_support':'1','support_type':'tree(auto)','support_threshold_angle':'30',
      'brim_type':'outer_only','brim_width':'5','flush_into_infill':'1','enable_prime_tower':'1' if n>1 else '0','wipe_tower_x':['15'],'wipe_tower_y':['15'],'prime_tower_width':'35'})
    return s
NS='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
def rels(t): return f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
CT='<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n'
def write(path, parts, title):
    """parts: [(mesh in plate mm, slot, name)]"""
    allv=np.vstack([m.vertices for m,_,_ in parts]); c=(allv.min(0)+allv.max(0))/2; c[2]=allv[:,2].min()+(allv[:,2].max()-allv[:,2].min())/2
    objs=[]; comps=[]; ps=[]
    for i,(m,slot,name) in enumerate(parts,1):
        v=m.vertices-c
        objs.append(f'  <object id="{i}" p:UUID="0001{i:04d}-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'+'\n'.join(f'     <vertex x="{a:.4f}" y="{bb:.4f}" z="{d:.4f}"/>' for a,bb,d in v)+'\n    </vertices>\n    <triangles>\n'+'\n'.join(f'     <triangle v1="{a}" v2="{bb}" v3="{d}"/>' for a,bb,d in m.faces)+'\n    </triangles>\n   </mesh>\n  </object>')
        comps.append(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="0001{i:04d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
        ps.append(f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{slot}"/>\n    </part>')
    oid=len(parts)+1
    obj_model='<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '+NS+'>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'+'\n'.join(objs)+'\n </resources>\n <build/>\n</model>\n'
    root=f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" {NS}>
 <metadata name="Application">BambuStudio-02.07.01.62</metadata>
 <metadata name="BambuStudio:3mfVersion">1</metadata>
 <metadata name="Title">{title}</metadata>
 <resources>
  <object id="{oid}" p:UUID="00000001-61cb-4c03-9d28-80fed5dfa1dc" type="model">
   <components>
{chr(10).join(comps)}
   </components>
  </object>
 </resources>
 <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">
  <item objectid="{oid}" p:UUID="00000002-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}" printable="1"/>
 </build>
</model>
'''
    ms=f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="{oid}">
    <metadata key="name" value="{title}"/>
    <metadata key="extruder" value="1"/>
    <metadata face_count="{sum(len(m.faces) for m,_,_ in parts)}"/>
{chr(10).join(ps)}
  </object>
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value=""/>
    <metadata key="locked" value="false"/>
    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="1"/>
    </model_instance>
  </plate>
</config>
'''
    slots=sorted({s for _,s,_ in parts}); cols=[BLACK,TAN][:len(slots)]
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',CT); z.writestr('_rels/.rels',rels('/3D/3dmodel.model')); z.writestr('3D/3dmodel.model',root)
        z.writestr('3D/_rels/3dmodel.model.rels',rels('/3D/Objects/object_1.model')); z.writestr('3D/Objects/object_1.model',obj_model)
        z.writestr('Metadata/model_settings.config',ms); z.writestr('Metadata/project_settings.config',json.dumps(settings(cols),indent=4))
    print('wrote',path)
V5='/mnt/project-files/3d-design/doberman/v5_sleek_tested/Doberman_Biscoff_v5_fullsize_unsplit.stl'
one=place(V5)
mb,mt=place('/tmp/w3/mc2_black.stl'),place('/tmp/w3/mc2_tan.stl')
lb,lt=place('/tmp/w3/bo_black.stl'),place('/tmp/w3/bo_tan.stl')
for t,n in [(one,'onecolour'),(mb,'multicolour_black'),(mt,'multicolour_tan'),(lb,'lettering-only_black'),(lt,'lettering-only_tan')]:
    t.export(D+f'Doberman_Biscoff_A2L_92pct_{n}.stl'); print(n,t.is_watertight,t.bounds.round(1).tolist())
write(D+'Doberman_Biscoff_A2L_92pct_onecolour.3mf',[(one,1,'Doberman (slot 1)')],'Biscoff Doberman one colour')
write(D+'Doberman_Biscoff_A2L_92pct_multicolour.3mf',[(mb,1,'black body (slot 1)'),(mt,2,'tan markings and Biscoff (slot 2)')],'Biscoff Doberman full markings')
write(D+'Doberman_Biscoff_A2L_92pct_lettering-only.3mf',[(lb,1,'black body (slot 1)'),(lt,2,'tan Biscoff (slot 2)')],'Biscoff Doberman lettering only')
