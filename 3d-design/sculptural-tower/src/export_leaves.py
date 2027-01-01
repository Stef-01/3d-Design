"""Leaves of one crop as the simulation draws them on harvest day, placed on the tower. export_leaves.py plants.json CROP OUT.npz"""
import sys; from tests_name_view import *
J = json.load(open(sys.argv[1]))[sys.argv[2]]; m = leaves(J); K = np.array(J['K'], float); V = np.array(J['V'], float).reshape(-1, 3); F = np.array(J['F']).reshape(-1, 3); ok = np.isfinite(V[F]).all((1, 2)); c = []
for n in range(len(J['PL'])): c.append(K[(K[:, 0] == n) & ok][:, 2:])
c = np.vstack(c); c = np.round(c/.08)*.08; np.savez(sys.argv[3], v=m.triangles.astype(np.float32), c=c.astype(np.float32)); print(m.triangles.shape, c.shape, len(np.unique(c, axis=0)), 'colours')
