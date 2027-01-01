import time, sys, pickle; t=time.time(); import dune as d; from flow import *
u=sys.argv[1]; P=d.build(u); B=P['body']; b=B.bounding_box(); print(u,'size',np.round([b[3]-b[0],b[4]-b[1],b[5]-b[2]],1),'cm3',round(B.volume()/1000),'area cm2',round(B.surface_area()/100),'tris',B.num_tri(),'names',len(P['names'].decompose()),'cells',len(P['_cells']),'sand ml',round(sum(p.area*h for p,h in P['_cells'])/1000),'roofs',sorted(h for _,h in P['_cells'])[-6:], round(time.time()-t),'s')
for k,m in P.items():
    if k[0]!='_' and not m.is_empty(): tm(m).export(f'/tmp/w/e/out/{u}_{k}.stl')
json=__import__('json'); json.dump([(list(map(list,p.exterior.coords)),h) for p,h in P['_cells']],open(f'/tmp/w/e/out/{u}_cells.json','w'))
