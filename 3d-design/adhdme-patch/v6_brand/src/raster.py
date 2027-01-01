"""Draw shapely geometries to a PIL image (y up, mm -> px)."""
from PIL import Image, ImageDraw
def draw(d, g, col, ox, oy, H, px, hole_col=None):
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.is_empty or not hasattr(p, 'exterior'): continue
        d.polygon([(ox + x * px, oy + (H - y) * px) for x, y in p.exterior.coords], fill=col)
        for h in p.interiors: d.polygon([(ox + x * px, oy + (H - y) * px) for x, y in h.coords], fill=hole_col)
