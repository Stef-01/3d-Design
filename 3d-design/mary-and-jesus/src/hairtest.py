from plates import *
for a in (-60,-25,0,90): save(f'h{a}',[put([(F['mary_hair']['dark'],1)],Rx(a)@F['mary_hair']['meta']['R'].T,(165,160))],['dark'],MATTE,FINE,dict(COMMON,wall_loops='3',sparse_infill_density='15%'))
import manifold3d as mf
M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype('f4'),m.faces.astype('u4'))); a=M(F['jesus_hand']['skin']); O={'gold':M(B['gold']),'rust':M(B['rust_upper']),'gown':M(B['gown']),'rh':M(F['mary_right_hand']['skin'])}; u=F['jesus_hand']['meta']['a']
print('jesus hand last',{t:{k:round((a.translate(tuple(u*t))^p).volume(),1) for k,p in O.items() if (a.translate(tuple(u*t))^p).volume()>.05} for t in(1,3,5,7)})
