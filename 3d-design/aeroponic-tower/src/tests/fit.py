import sys; sys.path.insert(0,'/mnt/project-files/3d-design/aeroponic-tower/src'); from cad import *
T=tier(); tr=tray().translate((0,0,H-12.0)); C=cap().translate((0,0,H)); cups=add(*[port_frame(cup().translate((0,0,-58)),a,z) for z,azs in zip(P['port_z'],P['port_az']) for a in azs])
U=T.translate((0,0,H)); up=cups.translate((0,0,H))
for n,x,y in [('tray-tier',tr,T),('tray-cap',tr,C),('cap-tier',C,T),('cups-tier',cups,T),('cups-upper tier',cups,U),('upper cups-tier',up,T),('tray-cups',tr,cups),('cups-cups',cups,up)]: print(n,round((x^y).volume(),1))
r=cyl(13.4,1500,-100); print('riser-cups',(r^cups).volume()); print('tray ext',to_tm(tray()).extents, 'comps',len(tray().decompose()))
to_tm(tray()).export('/tmp/w/tray.stl'); to_tm(pipe_tray()).export('/tmp/w/pipe_tray.stl'); to_tm(tier()).export('/tmp/w/tier.stl'); to_tm(cap()).export('/tmp/w/cap.stl'); to_tm(cups).export('/tmp/w/cups.stl')
exec(open('/tmp/w/seal.py').read().split("if __name__")[0].split('from scipy')[1].join(['from scipy','']))
s=[(a,z) for z,azs in zip(P['port_z'],P['port_az']) for a in azs]
print('tier sealed:',flood(tier(),port_plugs(s)+cyl(RO+.2,1.5,-10)+cyl(RS+1,2,H-1)))
