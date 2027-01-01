"""Do two parts really go together? Slides B out of A along a direction and measures the plastic that would have to pass through plastic.
  fit_check.py A.stl B.stl x,y,z [reach mm]     both files in their assembled places; x,y,z = the way B comes OUT; exit 1 if it catches
Give A as every part that is already in place at that step (join several with commas). Do it in the order of the assembly guide."""
import sys, numpy as np, trimesh, manifold3d as mf
def man(f):
    ms = [trimesh.load(q, force='mesh') for q in f.split(',')] if isinstance(f, str) else [f]
    M = mf.Manifold()
    for m in ms: M = M + mf.Manifold(mf.Mesh(np.asarray(m.vertices, 'f4'), np.asarray(m.faces, 'u4')))
    return M
def slide(A, B, d, reach=None, limit=.5):
    """-> [(mm out, overlap mm3)], gap in place (mm). Under `limit` mm3 counts as brushing."""
    A, B = man(A), man(B); d = np.array(d, float); d /= np.linalg.norm(d); b = np.array(B.bounding_box()); reach = reach or float(np.abs(d) @ (b[3:] - b[:3])) + 5
    return [(round(float(t), 1), round(max(0, (A ^ B.translate(tuple(d * t))).volume()), 2)) for t in np.r_[0, .3, .6, 1, 2, 3, 5, np.arange(8, reach, max(2, reach / 25))]], round(A.min_gap(B, 5), 2)
if __name__ == '__main__':
    r, gap = slide(sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(',')], float(sys.argv[4]) if len(sys.argv) > 4 else None); bad = [q for q in r if q[1] > .5]
    print('FAIL' if bad else 'PASS', f'gap when home {gap} mm;', 'worst catch %.1f mm3 at %.1f mm out; ' % max(((v, t) for t, v in bad)) + f'catches from {bad[0][0]} to {bad[-1][0]} mm' if bad else 'slides clear all the way', '' if bad or gap >= .1 else '(under 0.1 mm will need sanding)'); sys.exit(bool(bad))
