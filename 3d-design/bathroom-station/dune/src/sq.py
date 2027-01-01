import sys, json, numpy as np; import tube_sim as t
used, gap, stop, D = map(float, sys.argv[1:5]); r = float(sys.argv[5]) if len(sys.argv) > 5 else .019
q = t.Tube(1.0, r=r, D=D, **t.cradle(back=.085, pocket=.052, front=-.0225)); q.Vend = used*q.Vfull; q.settle()       # paste gone, but the tube has sprung back round
X0 = q.X.copy(); top = q.P[:, 2].max(); q.sl = [top+.001, .12, .013, gap, .0052, .003, stop, 0]; T = (top-stop)/.12+.25; R = q.go(T, 6.)
F = R[:, 12]; z = top-np.minimum(.12*R[:, 0]-.12*R[0, 0], top-stop); full = z > stop+.004
wid = lambda lo, hi: np.ptp(q.P[(q.P[:, 2] > lo) & (q.P[:, 2] < hi)][:, 0])*1e3
def volz(z0):
    P, T_ = q.P, q.M['T']; A = P[T_]; c = A.mean(1); m = c[:, 2] > z0; return
print(json.dumps(dict(used=used, gap=gap*1e3, D=D, tube=2*r*1e3, stop=stop*1e3, push_mean=round(float(F[full].mean()), 1), push_p95=round(float(np.percentile(F[full], 95)), 1), cap_moves=round(float(np.linalg.norm(q.X-X0)*1e3), 1), side_force=round(float(np.abs(R[full, 10]).max()), 1), thick_above_stop=round(float(wid(stop+.02, top)), 1), thick_below=round(float(wid(.03, stop)), 1), top_now=round(float(q.P[:, 2].max()*1e3)))), flush=True)
