import sys; sys.path.insert(0,'/tmp/w3')
from render_a2l import R, grid, BLK, TAN
import trimesh, numpy as np
p=sys.argv[1]; out=sys.argv[2]
b=trimesh.load(f'/tmp/w3/{p}_black.stl'); t=trimesh.load(f'/tmp/w3/{p}_tan.stl'); mc=[(b,BLK),(t,TAN)]
head=np.array([-140,0,88.0])
grid([R(mc,215,12,target=head,span=110,title='head three-quarter'),R(mc,270,3,target=head,span=110,title='head side'),
      R(mc,240,25,target=[-180,0,22],span=90,title='front socks'),R(mc,300,25,target=[180,0,22],span=90,title='hind socks')],out)
