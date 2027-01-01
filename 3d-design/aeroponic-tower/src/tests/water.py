"""Water-path simulation (ray tracing on the real part meshes). A few thousand water parcels leave the top outlet holes
(or the feed-pipe jets / mist nozzles), fall, run down whatever wall they hit along the steepest line, and let go at edges.
Reports: plants wetted, evenness (coefficient of variation), and parcels that end up outside the tower.
Film behaviour at edges is an assumption, so every case runs as 'drip' (lets go at once) and 'cling' (follows undersides
up to 35 deg past vertical), level and tilted, and with seedling and grown roots."""
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from assemblies import *
def seg_dist(p, a, b):
    d = b-a; t = np.clip(((p-a)@d)/(d@d), 0, 1); return np.linalg.norm(p-(a+t[:, None]*d), axis=1)
def keep_in(q, r):     # roots hang inside the column: a drip leaves them inside the wall, not through it
    a = np.hypot(q[:, 0], q[:, 1]); f = np.minimum(1, (r-4)/np.maximum(a, 1e-6)); q[:, :2] *= f[:, None]; return q
def run(k, feed='top', tilt=0., cling=False, grown=False, n=2400, seed=1, C=None, jitter=.035, diag=False):
    rng = np.random.default_rng(seed); C = C or candidate(k); m = C['mesh']; I = trimesh.ray.ray_pyembree.RayMeshIntersector(m, scale_to_box=False)
    g = np.array([sin(radians(tilt)), 0, -cos(radians(tilt))]) if tilt else np.array([0, 0, -1.])
    FN = m.face_normals; S = C['sites']; A = np.array([s['p0'] for s in S]); B = np.array([s['p1'] for s in S]); Rr = np.array([s['rad'] for s in S])
    hang = 160. if grown else 25.
    hits = np.zeros(len(S)); out = np.zeros(n, bool); last = np.full(n, -1)
    if feed == 'top': p = C['emit'](n, rng); v0 = None
    else:
        idx = rng.integers(0, len(S), n); d = B[idx]-0; az = np.radians([S[i]['az'] for i in idx]); tgt = (A[idx]*.35+B[idx]*.65)
        p = np.c_[13.4*np.cos(az), 13.4*np.sin(az), tgt[:, 2]+3]
        dirn = tgt-p; dirn /= np.linalg.norm(dirn, axis=1)[:, None]
        sp = .06 if feed == 'jet' else .45
        dirn += rng.normal(0, sp, dirn.shape); dirn /= np.linalg.norm(dirn, axis=1)[:, None]
        # straight throw until the root zone or a wall
        alive = np.ones(n, bool); o = p.copy()
        loc_t = np.full(n, 200.); hi = I.intersects_first(o, dirn); L, ri, _ = I.intersects_location(o, dirn, multiple_hits=False); loc_t[ri] = np.linalg.norm(L-o[ri], axis=1)
        for s in np.arange(0, 120, 3.):
            q = o+dirn*s; ok = alive & (s < loc_t-1)
            for j in range(len(S)):
                h = ok & (seg_dist(q, A[j], B[j]) < Rr[j]) & (last != j)
                if h.any(): hits[j] += h.sum(); last[h] = j; p[h] = keep_in(B[j]+rng.normal(0, 7, (h.sum(), 3))*[1, 1, 0], C['rin']); alive[h] = False; ok &= ~h
        p[alive] = (o+dirn*np.maximum(loc_t-2, 1)[:, None])[alive]
    live = np.ones(n, bool); att = np.full(n, -1)
    for step in range(9000):
        ii = np.flatnonzero(live)
        if len(ii) == 0: break
        q = p[ii]; a = att[ii]; fr = a < 0
        # free fall: one ray to the next surface, checking roots on the way
        f = ii[fr]
        if len(f):
            L, ri, tri = I.intersects_location(p[f], np.repeat(g[None], len(f), 0), multiple_hits=False)
            end = p[f]+g*3000; tr = np.full(len(f), -1); end[ri] = L; tr[ri] = tri
            dist = np.linalg.norm(end-p[f], axis=1); new = end.copy(); caught = np.full(len(f), -1); best = dist.copy()
            lat = rng.normal(0, jitter, (len(f), 2))
            for j in range(len(S)):   # nearest root zone crossed on the way down
                a0, b0 = A[j], B[j]; 
                for t in np.linspace(0, 1, 7).tolist()+[1+hang/60*u for u in (.33, .66, 1.)]:
                    c = a0+(b0-a0)*min(t, 1) if t <= 1 else b0+np.array([0, 0, -1.])*(t-1)*60
                    w = c-p[f]; al = w@g; per = np.linalg.norm(w-al[:, None]*g+np.c_[lat*al[:, None], np.zeros(len(f))], axis=1); rr = Rr[j]*(1 if t <= 1 else .7)
                    h = (al > 0) & (al < best) & (per < rr) & (last[f] != j)
                    caught[h] = j; best[h] = al[h]
            for j in np.unique(caught[caught >= 0]):
                h = caught == j; hits[j] += h.sum(); last[f[h]] = j
                new[h] = keep_in(B[j]+np.array([0, 0, -hang*.6])+rng.normal(0, 7, (h.sum(), 3))*[1, 1, 0], C['rin']); tr[h] = -1
            nohit = (caught < 0) & (tr < 0)
            p[f] = new; att[f] = np.where(caught >= 0, -1, tr)
            hh = (caught < 0) & (tr >= 0); p[f[hh]] += FN[tr[hh]]*.25; last[f[hh]] = -1
            e = f[nohit]; live[e] = False
            # where did it leave?  (back-project to the tower foot)
            base = p[e]-g*((p[e][:, 2]-C['zbot'])/g[2])[:, None]*1.; r = np.hypot(base[:, 0], base[:, 1]); out[e] = r > C['rout']+1
        s = ii[~fr]
        if len(s):
            N = FN[att[s]]; d = g-(N@g)[:, None]*N; L_ = np.linalg.norm(d, axis=1); flat = L_ < .12     # nearly level: water ponds and spreads instead of running
            d = np.where(flat[:, None], d*4+rng.normal(0, 1, (len(s), 3)), d); d -= (np.sum(d*N, 1))[:, None]*N; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            st = np.where(flat, 3., 1.5)[:, None]; q = p[s]+d*st
            # wall ahead?
            L1, r1, t1 = I.intersects_location(p[s], d, multiple_hits=False); ahead = np.zeros(len(s), bool)
            dd = np.linalg.norm(L1-p[s][r1], axis=1); w = dd < st[r1, 0]+.3; ahead[r1[w]] = True
            nt = att[s].copy(); nt[r1[w]] = t1[w]; q[r1[w]] = L1[w]+FN[t1[w]]*.25
            # still on the surface?
            L2, r2, t2 = I.intersects_location(q, -FN[nt], multiple_hits=False); on = np.zeros(len(s), bool); ok = np.linalg.norm(L2-q[r2], axis=1) < 1.6
            on[r2[ok]] = True; nt[r2[ok]] = t2[ok]; q[r2[ok]] = L2[ok]+FN[t2[ok]]*.25
            lim = -sin(radians(35.)) if cling else -.02      # normal pointing this far down = lets go
            over = (FN[nt]@(-g)) < lim; free = ~on | over
            q[free] = q[free]+FN[att[s]][free]*.3
            # a parcel may never pass through plastic: if the move crosses a face, stay put and nudge along the wall
            mvv = q-p[s]; ln = np.linalg.norm(mvv, axis=1); L3, r3, _ = I.intersects_location(p[s], mvv/np.maximum(ln, 1e-9)[:, None], multiple_hits=False)
            bad = np.zeros(len(s), bool); bad[r3[np.linalg.norm(L3-p[s][r3], axis=1) < ln[r3]-1e-3]] = True
            q[bad] = p[s][bad]+FN[att[s]][bad]*.05; free &= ~bad; nt[bad] = att[s][bad]
            tw = np.cross(N, rng.normal(0, 1, (len(s), 3)))*.4; q[bad] += tw[bad]
            p[s] = q; att[s] = np.where(free, -1, nt)
    out[live] = False; mean = hits.mean()
    r = dict(cand=k, feed=feed, tilt=tilt, film='cling' if cling else 'drip', roots='grown' if grown else 'seedling', dry=int((hits < .25*mean).sum()), cv=round(float(hits.std()/mean), 3), worst=round(float(hits.min()/mean), 2),
             hits_per_parcel=round(float(hits.sum()/n), 2), outside_pct=round(float(out.mean()*100), 2), stuck_pct=round(float(live.mean()*100), 2))
    return (r, hits, p[live], out) if diag else r
if __name__ == '__main__':
    k, feed = sys.argv[1], sys.argv[2]; C = candidate(k)
    for tilt in (0, 2, 4):
        for cl in (False, True):
            for gr in (False, True): print(json.dumps(run(k, feed, tilt, cl, gr, n=int(os.environ.get('N', 1500)), C=C)), flush=True)
