"""bpy render. args: spec.json = [{out,w,h,ortho,dir,roll,parts:[[stl,hex,[x,y,z],[rx,ry,rz deg]]],ground}]"""
import bpy, json, sys, math
from mathutils import Vector, Euler, Matrix
lin = lambda v: v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
for J in json.load(open(sys.argv[1])):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; lo, hi = Vector([1e9]*3), Vector([-1e9]*3)
    for i, (f, h, loc, rot) in enumerate(J['parts']):
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]; o.matrix_world = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(); bpy.context.view_layer.update()
        h = h.lstrip('#'); c = [max(lin(int(h[k:k+2], 16)/255), .012) for k in (0, 2, 4)]; m = bpy.data.materials.new(f'm{i}'); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = J.get('rough', .42); o.data.materials.append(m)
        if not J.get('noframe', {}).get(str(i)):
            for v in o.bound_box: w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    c, r = (lo+hi)/2, (hi-lo).length/2; d = Vector(J['dir']).normalized()
    if J.get('ground', 1):
        bpy.ops.mesh.primitive_plane_add(size=r*40, location=(c.x, c.y, lo.z-.02)); g = bpy.data.materials.new('g'); g.use_nodes = True; q = [lin(int(J.get('bg', 'E9E6E0')[k:k+2], 16)/255) for k in (0, 2, 4)]
        next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*q, 1); bpy.context.object.data.materials.append(g)
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.92, .94, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = J.get('amb', .82)
    L = bpy.data.lights.new('k', 'AREA'); L.energy = J.get('key', 33)*r*r; L.size = r*1.3; k = bpy.data.objects.new('k', L); S.collection.objects.link(k); k.location = c+Vector((-1.7, 1.5, 2.4))*r; k.rotation_euler = (c-k.location).to_track_quat('-Z', 'Y').to_euler()
    C = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', C); S.collection.objects.link(cam); S.camera = cam; C.clip_end = r*60; cam.location = c+d*r*6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if J.get('ortho'): C.type = 'ORTHO'; C.ortho_scale = max(hi.x-lo.x, (hi.y-lo.y)*J['w']/J['h'])*J.get('pad', 1.1)
    else: C.lens = J.get('lens', 88)
    S.render.engine = 'CYCLES'; S.cycles.samples = int(J.get("s", 20)); S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = J['w'], J['h']; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.filepath = J['out']; bpy.ops.render.render(write_still=True)
