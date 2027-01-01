import * as M from '/mnt/project-files/3d-design/sculptural-tower/simulation/model.js';
import fs from 'fs';
const D='/mnt/project-files/3d-design/sculptural-tower/checks/',P=JSON.parse(fs.readFileSync(D+'sim_system.json')),S=JSON.parse(fs.readFileSync(D+'stability.json')).find(x=>x.levels==4),B=JSON.parse(fs.readFileSync(D+'compare_pumps.json'));
const rows=[];const c=(n,a,b,t=.02)=>rows.push([Math.abs(a-b)<=Math.max(Math.abs(b)*t,.06)?'PASS':'FAIL',n,a.toFixed(2),b]);
const w1=M.water({pump:'rp15',holes:48}),w2=M.water({pump:'rp24',holes:48});
c('20 W flow',w1.Q,P.power['20 W pump'].flow_L_h);c('40 W flow',w2.Q,P.power['40 W pump'].flow_L_h);c('40 W lifting',w2.lifting,P.power['40 W pump'].lifting_W);c('20 W heat',w1.heat,P.power['20 W pump'].lost_as_heat_in_pump_W);
c('Moray flow',M.water({pump:'moray',holes:48}).Q,B['Moray 2300, line'].at_top);
c('start depth',M.START,6.1);for(const n of[48,36,24,12]){c(n+' holes need',M.qAt(M.START,n),P.shower[n+' holes of 4.8 mm'].needs_L_h);c(n+' holes spill',M.qAt(34,n),P.shower[n+' holes of 4.8 mm'].spills_over_at_L_h)}
for(const[k,v]of Object.entries(P.growth_g_at_day_7_14_21_28_35)){const[,d,t]=k.match(/light (\d+), water (\d+)/);[7,14,21,28,35].forEach((x,i)=>c(k+' day '+x,M.LV.reduce((s,l)=>s+M.grow(+d,+t,x,l),0)/4,v[i],.03))}
for(const[k,v]of Object.entries(P.minutes_until_roots_dry)){const[,m,t]=k.match(/(\d+) g head, (\d+)/);c('dry '+k,M.dryMinutes(+m,+t),v,.03)}
c('peak 40 W always',Math.max(...M.heatDay(40,1,25).map(x=>x[1])),P.tank_peak_C_on_a_21_to_29_day['40 W, always on']);c('peak 20 W 15/45',Math.max(...M.heatDay(20,.25,25).map(x=>x[1])),P.tank_peak_C_on_a_21_to_29_day['20 W, 15 on 45 off']);
for(const[k,L]of[['nearly_empty',3],['at_low_line',9.6],['full',15.8]])for(const[n,p]of[['leafy',.25],['heavy',.6]])c('tips '+n+' '+k,M.tipping(L,p).deg,S[n+'_'+k].tips_at_deg);
console.log(rows.map(r=>r.join('  ')).join('\n'));console.log(rows.filter(r=>r[0]=='PASS').length+' of '+rows.length+' match');
const s=M.season({dli:16,air:24,pump:'rp15',timer:'q15'});console.log(s.ready,s.tw,s.days.filter(x=>x.top).map(x=>[x.d,x.top.toFixed(1)]),s.days[42],M.water({pump:'rp15',holes:36}));
for(const[d,a]of[[16,30],[14,22],[6,22],[2,22]])console.log(d,a,M.season({dli:d,air:a,pump:'rp15',timer:'q15'}).ready);
