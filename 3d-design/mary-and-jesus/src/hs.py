import pickle,numpy as np
exec(open('/tmp/w/plates.py').read().split("if __name__")[0])
for k in ['mary_right_hand','mary_left_hand','jesus_hand','jesus_foot_L','jesus_foot_R']:
    m=put(*limb(k),(0,0))[0][0]; r=[]
    for z in (.5,1,1.5,3,5):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); q=s.to_2D()[0] if s else None; r.append(round(q.area,1) if q is not None else 0)
    print(k,round(m.bounds[1][2],1),r)
