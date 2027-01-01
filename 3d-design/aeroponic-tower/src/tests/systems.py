"""Pump/hydraulics, clog margin, crowding, reservoir heat, refill interval, energy: same inputs for all candidates."""
import json, math, os, numpy as np
g=9.81; pi=math.pi; res={}
# ---- 1. pump duty. riser friction (Blasius) + lift. Lift = water surface in tub to top outlet
def head(Q_lph, lift, d): 
    Q=Q_lph/3.6e6; A=pi*d*d/4; v=Q/A; Re=max(v*d/1e-6,1); f=.316/Re**.25 if Re>4000 else 64/Re; return lift+(f*(lift+.4)/d+3.5)*v*v/(2*g)
pumps={'12 V, 5 W class (240 L/h, 3 m)':(240,3.0,5),'AC 15 W class (1000 L/h, 1.8 m)':(1000,1.8,15),'AC 25 W class (1500 L/h, 2.2 m)':(1500,2.2,25),'Instructables 30 W (2000 L/h, 2.2 m)':(2000,2.2,30)}
def duty(pump, lift, d):
    Qm,Hm,W=pump; lo,hi=0,Qm
    if head(1,lift,d)>=Hm: return 0
    for _ in range(60):
        q=(lo+hi)/2
        if Hm*(1-(q/Qm)**2)>head(q,lift,d): lo=q
        else: hi=q
    return lo
geo={'A':dict(lift=1.02+.25,d=.0095),'B':dict(lift=1.02+.30,d=.0125),'C':dict(lift=1.24+.30,d=.0230),'D':dict(lift=1.29+.30,d=.0230)}
res['pump']={k:{n:round(duty(p,v['lift'],v['d'])) for n,p in pumps.items()} for k,v in geo.items()}
# mist: 24 fogger nozzles. two bounding assumptions for each: low-pressure fogger 7 L/h at 4 bar, 5.5 L/h at 5.5 bar class
res['mist']={'flow_lph_4bar':24*7,'hydraulic_W':round(24*7/3.6e6*4e5,1),'electrical_W_at_25pct':round(24*7/3.6e6*4e5/.25)}
# ---- 2. energy per day
def wh(W,on,off): return round(W*24*on/(on+off),0)
res['energy_Wh_day']={'top feed 15 W, 3 on/12 off':wh(15,3,12),'top feed 15 W, 15 on/45 off':wh(15,15,45),'Instructables 30 W, 3/12':wh(30,3,12),'mist 75 W, 0.5/29.5':wh(75,.5,29.5),'mist 75 W, 5 s/5 min':wh(75,5/60,5)}
# ---- 3. clog margin: how much of the smallest passage per tier can block before water backs up to a plant mouth
def clog(area_mm2,h_mm,Q_lph,Cd=.6):
    need=Q_lph/3.6e6/(Cd*math.sqrt(2*g*h_mm/1000))*1e6; return round(100*(1-need/area_mm2),1), round(need)
sieve=72*pi*1.5**2*1.0+3*330   # 72 holes 3 mm + three centre sectors around the hose
open3=pi*(46**2-26.2**2)-3*7.2*20+3*330
full=pi*(90**2-13.4**2); pipe=pi*(76**2-13.4**2)
# back-up height: from the floor to the lowest lip of the port above it (A/B: 77 mm in the file; C,D have no floor)
res['clog']={k:dict(zip(('blocked_pct_ok','area_needed_mm2'),clog(a,75,600)),area_mm2=round(a),largest_clear_gap_mm=gap) for k,a,gap in (('A',sieve,12),('B',open3,20),('C',full,76),('D',pipe,62))}
# ---- 4. crowding: nearest neighbour distance between plant crowns
def crowd(sites): P=np.array(sites); D=np.linalg.norm(P[:,None]-P[None],axis=2); D[D<1]=1e9; return round(D.min(0).min()),round(np.median(D.min(0)))
def pt(a,r,z): a=math.radians(a); return (r*math.cos(a),r*math.sin(a),z)
A=[pt(a+18*i,100,120.5*i+105) for i in range(8) for a in (90,210,330)]
A2=[pt(a+18*i,100,160.5*i+105) for i in range(8) for a in (90,210,330)]
C=[pt(a,130,210*i+z) for i in range(6) for z,azs in ((100,(45,225)),(195,(135,315))) for a in azs]
D=[pt(a,118,210*i+(0 if a in(45,225) else 105)) for i in range(6) for a in (45,225,135,315)]
res['spacing_mm']={'A/B stacked directly':crowd(A),'A/B with 40 mm spacers':crowd(A2),'C/E':crowd(C),'D':crowd(D)}
# ---- 5. reservoir temperature on a hot clear Brisbane-type summer day (assumed: air 22-32 C, 1000 W/m2 peak)
def tank(L,alpha,shade,U_extra=0,Tstart=22,dia=.36,towerW=0):
    h=L/1000/(pi*dia**2/4); A=pi*dia*h+pi*dia**2/4; T=Tstart; m=L*4186; pk=0
    for rep in range(3):
        for i in range(24*60):
            t=i/60; Ta=27+5*math.sin((t-9)/24*2*pi); G=max(0,math.sin((t-5)/13.5*pi))*1000 if 5<t<18.5 else 0
            U=1/(1/12+U_extra); q=alpha*G*shade*(dia*h*.55+pi*dia**2/4*0)*(U/12)+U*A*(Ta-T); 
            # evaporation/convection in the wetted column while pumping 20% of the time
            q+=.2*towerW*(Ta-2-T); T+=q*60/m; pk=max(pk,T) if rep==2 else pk
    return round(pk,1)
res['water_peak_C']={'20 L white bucket, full sun':tank(20,.35,1),'20 L coloured/orange bucket, full sun':tank(20,.7,1),'20 L black bucket, full sun':tank(20,.95,1),
 '40 L tub, full sun, grey':tank(40,.6,1),'40 L tub, 10 mm foam jacket + white wrap':tank(40,.35,1,.01/.035),'40 L tub, shaded by wrap with air gap':tank(40,.35,.25),'20 L white, shaded':tank(20,.35,.25)}
# ---- 6. days between refills: 24 plants, 0.08-0.25 L/plant/day
res['refill_days']={f'{L} L usable':(round(L/(24*.25),1),round(L/(24*.08),1)) for L in (13,30,30+40)}
# ---- 7. root room
def chamber(d,h,r=26.8): return round(pi/4*(d*d-r*r)*h/1e6/24,2)
res['chamber_L_per_plant']={'A':chamber(110,8*120.5,14),'B':chamber(110,8*121,14),'C':chamber(180,1260),'D':chamber(152,1300)}
res['radial_clearance_mm_after_55_root_and_8_gap']={k:round(b/2-r/2-55-8,1) for k,b,r in (('A',110,12.7),('B',110,16),('C',180,26.8),('D',152,26.8))}
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'results/systems.json'),'w'),indent=1); print(json.dumps(res,indent=1))
