from solids import *
H=scene.heads(); reset(); fs=ict.faces('face','back','mouth','sock')
for k,c1,c2 in (('b',(.93,.77,.68),(.88,.60,.54)),('m',(.87,.71,.61),(.70,.36,.32))):
    v=H[k]; V,T=sub(v,fs,1); lm=lipsoft(); lv,lt=sub(np.c_[lm,ict.N[:,1:]],fs,1); x=obj('s',V,T,c1); x.data.materials.append(mat('l',c2)); x.data.polygons.foreach_set('material_index',(lv[lt][:,:,0].mean(1)>.5).astype(int))
    for s in 'lr':
        P,F,kd=scene.eyeball(H['e'+k][s][0],H['e'+k][s][1]*.985,H['bt'] if k=='b' else H['cb'],iris=.66 if k=='b' else .54); e=obj('e',P,F,(.93,.92,.90)); e.data.materials.append(mat('i',(.20,.11,.07),.3)); e.data.polygons.foreach_set('material_index',kd.astype(int)); obj('w',*(feat.brow(v,s,.20,.07,.07) if k=='b' else feat.brow(v,s,.30,.10,.14)),(.66,.46,.26) if k=='b' else (.22,.13,.08))
FB=ict.faces('face','back'); nv=11248; rb,G=hair.subd(faces.baby({})[:nv],FB,3); pb,_=hair.subd(H['b'][:nv],FB,3); obj('h',*hair.soft_curls(rb,pb,G),(.70,.48,.25),rough=.65)
shoot('PT',[((14,-5,142),-5,0,15),((20,-7,140.5),-5,0,8.5),((20,-7,140.5),-30,5,8.5)],(560,480),10)
