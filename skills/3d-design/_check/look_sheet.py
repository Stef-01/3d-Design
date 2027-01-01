"""Four views of a design in its real filament colours, on one sheet. args: '[["part.stl","#hex"],...]' out.png"""
import bpy, json, sys, math, os
from mathutils import Vector
import numpy as np
spec, out = json.loads(sys.argv[1]), sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
lo, hi = Vector([1e9] * 3), Vector([-1e9] * 3)
for i, (f, h) in enumerate(spec):
    bpy.ops.wm.stl_import(filepath=f); o = bpy.context.selected_objects[0]; h = h.lstrip('#'); c = [lin(int(h[k:k+2], 16) / 255) for k in (0, 2, 4)]
    m = bpy.data.materials.new(f'm{i}'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .45; o.data.materials.append(m)
    for v in o.bound_box:
        w = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
c, r = (lo + hi) / 2, (hi - lo).length / 2
bpy.ops.mesh.primitive_plane_add(size=r * 40, location=(c.x, c.y, lo.z)); g = bpy.data.materials.new('g'); g.use_nodes = True; next(n for n in g.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.8, .8, .78, 1); bpy.context.object.data.materials.append(g)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.8, .85, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .7
L = bpy.data.lights.new('k', 'AREA'); L.energy = 30 * r * r; L.size = r * 1.6; lo_ = bpy.data.objects.new('k', L); S.collection.objects.link(lo_); lo_.location = c + Vector((-1.6, -1.8, 2.6)) * r; lo_.rotation_euler = (c - lo_.location).to_track_quat('-Z', 'Y').to_euler()
C = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', C); S.collection.objects.link(cam); S.camera = cam; C.lens = 70; C.clip_end = r * 50
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x = 640; S.render.resolution_y = 480; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'
ims = []
for i, d in enumerate(((-.9, -1.3, .8), (0, -.02, 1), (0, -1, .12), (1.2, 1, .5))):
    d = Vector(d).normalized(); cam.location = c + d * r * 4.6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = f'{out}.{i}.png'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(S.render.filepath); a = np.empty(640 * 480 * 4, 'f'); im.pixels.foreach_get(a); ims.append(a.reshape(480, 640, 4)); os.remove(S.render.filepath)
sheet = np.vstack([np.hstack(ims[2:]), np.hstack(ims[:2])]); I = bpy.data.images.new('s', 1280, 960); I.pixels.foreach_set(sheet.ravel()); I.filepath_raw = out; I.file_format = 'PNG'; I.save()
