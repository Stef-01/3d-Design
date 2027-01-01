"""Hand-calculation checks, identical inputs for every candidate. SI units inside."""
import json, math, os
g=9.81; rho=1000; pi=math.pi
C={ # height of column above base m, projected foliage half width, module data
 'A':dict(h=.964,pitch=.1205,n=8,plast=3.30,riserwater=.12,joint='free',play=0.0008,rlug=.052,rseat=.057,od=.115,base='lid'),
 'B':dict(h=.967,pitch=.1209,n=8,plast=3.6,riserwater=.12,joint='tight',od=.115,base='arms'),
 'C':dict(h=1.26,pitch=.21,n=6,plast=4.25,riserwater=.45,joint='rod',od=.184,base='arms'),
 'D':dict(h=1.30,pitch=1.3,n=1,plast=6.4,riserwater=.45,joint='pipe',od=.160,base='arms')}
C['S']=dict(h=.80,pitch=.1,n=8,plast=1.215*1.9+24*.027+.5,riserwater=.15,joint='pipe',od=.110,base='floor')   # drain pipe, hook-in pockets: lid 0.35 m up carries nothing, pipe stands on the tub floor
C['E']=dict(C['C'],riserwater=.1)
out={}
for k,c in C.items():
  r={}
  for load,(mp,off,spread) in {'leafy':(.25,.17,.15),'heavy':(.8,.25,.25)}.items():   # wet plant kg, centre of mass radius m, foliage radius m
    W=(c['plast']+c['riserwater']+24*mp)*g; hc=c['h']*.5
    # wind: foliage cylinder; drag coefficient 0.6 (porous) and 1.0
    Aw=c['h']*2*(off+spread*.5)
    for V in (8,12,17):
      q=.5*1.2*V*V; F=q*Aw*.6
      M_wind=F*hc
      M_one=6*mp*g*off  # all plants on one side harvested -> lopsided
      M=M_wind+M_one
      r[f'{load}_M_{V}']=round(M,1)
    # tipping: tower + tub (tub radius .17, water 25 L or nearly empty 6 L), pump etc 1.5 kg
    for water in (6,25):
      Rb=.17; Wtot=W+(water+2.5)*g
      # M = q*A*cd*(hub height+hc) ; base height .35
      Mres=Wtot*Rb-6*mp*g*off
      V=math.sqrt(max(Mres,0)/(.5*1.2*Aw*.6*(.35+hc)))
      r[f'{load}_tip_wind_{water}L']=round(V*3.6)
    r[f'{load}_W']=round(W)
  # joint slack lean (only the zip joint is loose): opens once moment > weight*radius
  if c['joint']=='free':
    th=c['play']/(c['rseat']+c['rlug']*.5); r['slack_deg_per_joint']=round(math.degrees(th),2)
    r['top_lean_mm']=round(1000*th*sum(c['h']-i*c['pitch'] for i in range(c['n'])))
    for load,mp in (('leafy',.25),('heavy',.8)):
      Wt=(c['plast']+24*mp)*g; r[f'slack_opens_at_Nm_{load}']=round(Wt*c['rseat']*.5,1)
  else: r['top_lean_mm']=0
  out[k]=r; print(k,json.dumps(r))
json.dump(out,open(os.path.join(os.path.dirname(__file__),'results/mech.json'),'w'),indent=1)
# rod preload that keeps every joint of C closed
R=.099
for M in (15,30,60): print('C moment',M,'Nm needs total preload', round(2*M/(2*R)*1.0),'N minus dead weight ->', round(M/(R*.95)),'N total;', round(M/(R*.95)/4),'N per rod')
