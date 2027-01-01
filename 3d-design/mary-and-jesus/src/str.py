import sys; sys.path.insert(0,'/mnt/project-files/skills/3d-design'); import check_design as C, pickle, trimesh, numpy as np
exec(open('/tmp/w/plates.py').read().split("if __name__")[0])
lim=C.MAT['PLA']['layer']; print('limit across layers MPa',lim,'along',C.MAT['PLA']['flat'])
if __name__=='__main__':
    for k in ['mary_right_hand','mary_left_hand','jesus_hand','jesus_foot_L','jesus_foot_R']:
        m=put(*limb(k),(0,0))[0][0]; ax='x' if k=='jesus_hand' else 'z'; b=C.weakest(m,ax,3.,lim if ax=='z' else C.MAT['PLA']['flat']); p=[round(float(C.polys(m,[z])[0].area),1) for z in (1,3,5,7,9)]; print(k,'held at its peg, along',ax,'tall',round(m.bounds[1][2],1),{a:round(float(v),2) for a,v in b.items()},'areas',p)
