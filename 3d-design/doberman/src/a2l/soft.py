import numpy as np, trimesh, manifold3d as mf, math
m=trimesh.load('/tmp/w2/fl2_sleek.stl')
def centroid(x,side):
    s=m.section(plane_origin=[x,0,0],plane_normal=[1,0,0]); best=None
    for e in s.discrete:
        c=e.mean(0)
        if np.sign(c[1])==side and c[2]<60: best=c
    return best
def smin(a,b,k):  # smooth min (keeps rounded joins)
    h=max(k-abs(a-b),0.0)/k; return min(a,b)-h*h*k*0.25
def sock_fn(legs,s0,A):
    # legs: list of (origin, unit axis pointing to the paw, e_up)
    def f(x,y,z):
        p=np.array((x,y,z)); best=-1e9
        for o,a,e1,e2 in legs:
            d=p-o; s=d@a; r=d-s*a; th=math.atan2(r@e2,r@e1)
            # tan comes further up the back/underside of the leg, in a smooth wave with a soft point
            sb=s0+A*math.cos(th)+0.35*A*math.cos(2*th)
            lat=8.5-np.linalg.norm(r)     # stay on this leg (radius ~8.5)
            best=max(best,min(s-sb,lat+6))
        return best
    return f
def leg_frames(x_in,x_out):
    L=[]
    for side in (1,-1):
        c0=centroid(x_in,side); c1=centroid(x_out,side); a=(c1-c0)/np.linalg.norm(c1-c0)
        up=np.array([0,0,1.0]); e1=up-(up@a)*a; e1/=np.linalg.norm(e1); e2=np.cross(a,e1)
        L.append((c0,a,e1,e2))
    return L
def socks():
    front=leg_frames(-158,-176); hind=leg_frames(156,172)
    # s measured from the inner section, along the leg toward the paw; old straight cuts sat about 9-10 mm out
    F=mf.Manifold.level_set(sock_fn(front,10.0,5.0),[-225,-40,-8,-150,40,52],0.7)
    H=mf.Manifold.level_set(sock_fn(hind,7.5,5.0),[150,-40,-8,225,40,55],0.7)
    return F+H
def muzzle():
    def f(x,y,z):
        t=min(max((x+165)/47,0),1)
        ztop=86.6+5.5*t*t+5.0*math.exp(-((x+120)/6.5)**2)   # follows the lip line, rises into a rounded cheek spot
        a=ztop-z
        xb=-112.5-14*max(92-z,0)**2/144                   # back edge curves forward toward the throat
        b=xb-x
        c=x+172                                           # front bound beyond the nose
        return smin(smin(a,b,4.0),c,2.0)
    return mf.Manifold.level_set(f,[-175,-30,60,-100,30,105],0.6)
