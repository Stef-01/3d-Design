"""pod made for one pipe, tried in another; optional lift limit (lock pin in place)"""
import sys,heapq,time; sys.path.insert(0,'/mnt/project-files/3d-design/aeroponic-tower/src'); from pipe import *
def run(podq,pipeq,maxlift=99,T=45):
    m=pod(podq); m=(m^box(0,podq['Ro']+9,-80,80,-80,80)).simplify(.08); pp=(pipe_piece(pipeq,-75,75)^box(0,200,-65,65,-75,75)).simplify(.03)
    x0=podq['Ro']; S=.5; hc={}
    def hit(s):
        if s not in hc: hc[s]=((m.translate((-x0,0,0)).rotate((0,-s[2],0)).translate((x0+S*s[0],0,S*s[1])))^pp).volume()>.6
        return hc[s]
    N=[(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1) if (a,b,c)!=(0,0,0)]
    starts=[(a,b,0) for a in range(-3,4) for b in range(-3,4) if not hit((a,b,0))]
    if not starts: return 'does not seat'
    st=min(starts,key=lambda s:abs(s[0])+abs(s[1])); Q_=[(0,0,st)]; dist={st:0}; t0=time.time()
    while Q_ and time.time()-t0<T:
        f,d,s=heapq.heappop(Q_)
        if d>dist[s]: continue
        if s[0]*S>=13: return f'goes in (seats at {st[0]*S},{st[1]*S})'
        for di in N:
            n=(s[0]+di[0],s[1]+di[1],s[2]+di[2])
            if not(-8<=n[0]<=40 and -36<=n[1]<=36 and -40<=n[2]<=40) or n[1]*S>maxlift: continue
            if d+1<dist.get(n,1e9) and not hit(n): dist[n]=d+1; heapq.heappush(Q_,(d+1+2.5*(26-n[0]),d+1,n))
    return 'NO WAY OUT' if not Q_ else 'time'
if __name__=='__main__':
    q=geo(); c=sys.argv[1]
    if c=='a':
        print('pinned (lift<=1.5):',run(q,q,1.5)); print('pinned (lift<=3):',run(q,q,3)); print('pinned 4:',run(q,q,4))
    if c=='b':
        for w in (3.0,3.5,3.7,3.9): print('wall',w,run(q,geo(wall=w)))
    if c=='c':
        for h in (75,75.5,77,78): print('hole',h,run(q,geo(hole=h)))
        print('od 110.0',run(q,geo(od=110.0)))
    if c=='d': print('SN10 pod in SN10',run(geo(wall=3.9),geo(wall=3.9))); print('DN150',run(geo(od=160.5,wall=4.0),geo(od=160.5,wall=4.0))); print('DN90',run(geo(od=90.2,wall=2.5,hole=64.),geo(od=90.2,wall=2.5,hole=64.)))
