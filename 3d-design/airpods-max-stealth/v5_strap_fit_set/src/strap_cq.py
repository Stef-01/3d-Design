"""Strap 3 built a second time, in CadQuery, to compare volumes with the first build."""
import cadquery as cq
# PARAMETERS
CUP_W=83.0; CLEAR=.3; GRIP=.45; T_FACE=1.4; T_CLIP=1.2; DROP=14.0; WIDTH=10.0; ROUND=2.0; BEAD_R=.9; BEAD_UP=1.6; RIB=.5
a=CUP_W/2+CLEAR; o=a+T_CLIP
result=cq.Workplane('XY').polyline([(-o,DROP),(-o,1),(-o+1.2,-T_FACE),(o-1.2,-T_FACE),(o,1),(o,DROP),(a,DROP),(a,ROUND+1),(a-ROUND,0),(-a+ROUND,0),(-a,ROUND+1),(-a,DROP)]).close().extrude(WIDTH)
for s in (1,-1): result=result.union(cq.Workplane('XY').center(s*(CUP_W/2-GRIP+BEAD_R),DROP-BEAD_UP).circle(BEAD_R).extrude(WIDTH).intersect(cq.Workplane('XY').rect(2*o,60).extrude(WIDTH)))
for i in range(3): result=result.union(cq.Workplane('XY').center(o,4+2*i).circle(RIB).extrude(WIDTH))
cq.exporters.export(result,'strap_cq.stl',tolerance=.01,angularTolerance=.1)
