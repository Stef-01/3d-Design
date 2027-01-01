import sys; sys.path.insert(0,'/mnt/project-files/3d-design/aeroponic-tower/src/tests'); import water; from water import *
k,t,cl=sys.argv[1],float(sys.argv[2]),sys.argv[3]=='1'; r,h,_,out=run(k,'top',t,cl,False,n=1200,diag=True); print(r['cand'],t,r['film'],'cv',r['cv'],'worst',r['worst'],'dry',r['dry'],'out',r['outside_pct'],'stuck',r['stuck_pct'])
