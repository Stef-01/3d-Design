"""Shared solid-building helpers for the badge builders."""
import numpy as np, trimesh, manifold3d as mf, shapely
from shapely.geometry.polygon import orient

def cs(g):
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.is_empty or p.area < 1e-4: continue
        p = orient(p, 1.0); out.append(np.asarray(p.exterior.coords)[:-1]); out += [np.asarray(i.coords)[:-1] for i in p.interiors]
    return mf.CrossSection(out)
def ext(g, z0, t): return mf.Manifold.extrude(cs(g), t).translate((0, 0, z0))
def tm(M): m_ = M.to_mesh(); t = trimesh.Trimesh(np.asarray(m_.vert_properties)[:, :3], np.asarray(m_.tri_verts), process=True); return t
def clean(g): return shapely.set_precision(g, 0.002).buffer(0) if g is not None and not g.is_empty else None

def base_solid(outline, T):
    """flat base: chamfered bottom, straight side, quarter-round top edge made of 4 fine steps (finer than a 0.2 mm layer)"""
    R = 0.8 if T >= 1.2 else 0.6; CH = 0.3 if T >= 1.2 else 0.2
    M = ext(outline.buffer(-CH, quad_segs=32), 0, CH) + ext(outline, CH, T - R - CH)
    steps = 4
    for i in range(steps):
        a0, a1 = np.pi / 2 * i / steps, np.pi / 2 * (i + 1) / steps
        inset = R * (1 - np.cos(a1)); z0 = T - R + R * np.sin(a0); z1 = T - R + R * np.sin(a1)
        M = M + ext(outline.buffer(-inset, quad_segs=32), z0, z1 - z0)
    return M

