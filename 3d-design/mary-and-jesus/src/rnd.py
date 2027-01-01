# render helper: python rnd.py out.png mesh.npz views...   mesh npz: v, f(tri), optional c (per-face rgb)
import bpy, numpy as np, sys, math
from mathutils import Vector, Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def srgb(c): return tuple(((x/12.92) if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c)
def mat(name,c,rough=.55,sss=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value=(*srgb(c),1); b.inputs['Roughness'].default_value=rough
    return m
def obj(name,v,f,c=(.78,.74,.70),smooth=True,rough=.55):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in x if i>=0) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(name,c,rough)); return o
def two_tone(o,field,c0,c1,rough=.6):
    me=o.data; at=me.attributes.new('f','FLOAT','POINT'); at.data.foreach_set('value',np.asarray(field,'f4')); m=bpy.data.materials.new('tt'); m.use_nodes=True; nt=m.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=rough
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='f'; g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=0; nt.links.new(a.outputs['Fac'],g.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(g.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*srgb(c0),1); mx.inputs[7].default_value=(*srgb(c1),1); nt.links.new(mx.outputs[2],b.inputs['Base Color']); me.materials.clear(); me.materials.append(m)
def lights(R,center,energy=1.0,yaw=0):
    # key upper left, fill right, rim back ; R = scene radius
    def area(az,el,dist,size,e):
        l=bpy.data.lights.new('a','AREA'); l.size=size*R; l.energy=e*energy*R*R*10
        o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o)
        a=math.radians(az+yaw); el=math.radians(el)
        p=Vector(center)+Vector((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)))*dist*R
        o.location=p; o.rotation_euler=(Vector(center)-p).to_track_quat('-Z','Y').to_euler()
    area(-50,48,4,1.0,17); area(55,10,4,2.5,3.5); area(170,40,4,2,9)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.25
def cam(az,el,center,dist,lens=85,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.clip_end=1e5; c.clip_start=.01
    o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o)
    a=math.radians(az); e=math.radians(el)
    p=Vector(center)+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
    o.location=p; o.rotation_euler=(Vector(center)-p).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
def render(path,w=700,h=700,samples=32):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Standard'; s.render.filepath=path; s.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
def sheet(paths,out,cols):
    from PIL import Image
    ims=[Image.open(p).convert('RGB') for p in paths]; w,h=ims[0].size; r=(len(ims)+cols-1)//cols
    S=Image.new('RGB',(w*cols,h*r))
    for i,m in enumerate(ims): S.paste(m,((i%cols)*w,(i//cols)*h))
    S.save(out)
