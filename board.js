'use strict';
const $=id=>document.getElementById(id),icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>',esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const templates=window.DESIGNS, repo='https://github.com/Stef-01/3d-Design/tree/';
const link=([f,label,sub])=>'<a class="file" href="'+esc(f)+'" '+(f.endsWith('pdf')?'target="_blank" rel="noopener"':'download')+'><span>'+esc(label)+'<small>'+esc(sub)+'</small></span>'+icon(f.endsWith('pdf')?'go':'download')+'</a>';
const outside=(url,text)=>'<a class="out" href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(text)+icon('go')+'</a>';
const folder=p=>p.folder?outside(repo+'main/3d-design/'+p.folder,'Design folder and guide'):'';
const credit=p=>p.credit?'<p class="small">'+outside(p.credit[1],p.credit[0])+'</p>':'';
const hold=p=>'<p class="hold">'+icon('warn')+'<span>'+esc(p.hold)+'</span></p>';
function spin(el){
 let n=0,start,initial;
 function rotate(i){n=(i%24+24)%24;el.style.backgroundPosition=(n%6)*20+'% '+Math.floor(n/6)*100/3+'%';el.setAttribute('aria-valuenow',n*15);el.nextElementSibling.querySelector('span').textContent=String(n*15).padStart(3,'0')+'°'}
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);start=e.clientX;initial=n};
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))rotate(initial+Math.round((e.clientX-start)/14))};
 el.onkeydown=e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();rotate(({ArrowLeft:n-1,ArrowRight:n+1,Home:0,End:23})[e.key])}};
 el.nextElementSibling.onclick=()=>rotate(n+1);
}
if(templates.some(p=>p.stage==='Complete'))$('lead').textContent='Times and weights are slicer estimates. Print the test part first.';
$('files').innerHTML='<p>Every print file, straight from the repo. Open them in Bambu Studio. Times and weights are slicer estimates.</p>'+templates.map(p=>'<section class="set"><div><h2>'+esc(p.name)+'</h2><p class="small">'+esc([p.material==='TBD'?'Material not chosen':p.material,p.facts.Time,p.facts.Weight].filter(Boolean).join(', '))+'</p>'+folder(p)+credit(p)+'</div><div>'+(p.hold?hold(p):'')+(p.files.slice(0,2).map(link).join('')||'<p>'+esc(p.about)+'</p>')+(p.files.length>2?'<details><summary>'+(p.files.length-2)+' more files</summary>'+p.files.slice(2).map(link).join('')+'</details>':'')+'</div></section>').join('');
const stages=['Idea','Designing','Ready to print','Printing','Complete'], renamed={Planned:'Idea',Design:'Designing','Fit check':'Ready to print'}, stageOf=s=>renamed[s]||s, priorities=['High','Normal','Low'], storage='a2l.projects.2', prefs='a2l.view.2';
const labels={stage:'Stage',collection:'Collection',material:'Material',priority:'Priority',pinned:'Pinned'};
const two=n=>String(n).padStart(2,'0'), rank=p=>p.done.length/p.tasks.length, next=p=>p.tasks.find((_,i)=>!p.done.includes(i))||'All checks complete';
const fallback=(p,i)=>({collection:p.collection||'Unsorted',material:p.material||'TBD',stage:p.stage||'Idea',priority:'Normal',due:'',pinned:false,serial:i+1,created:i+1});
// What the site published when this browser last saved. A field that still matches it was never edited here, so it follows the site.
const shared=['stage','done','notes','material','collection'], published=t=>Object.fromEntries(shared.map(k=>[k,t[k]])), same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const safe=(s,n=100)=>typeof s==='string'?s.slice(0,n):'';
function decode(s){
 const arr=JSON.parse(s), ids=new Set();if(!Array.isArray(arr)||arr.length>500)throw Error();
 let items=arr.filter(p=>!p?.base||templates.some(t=>t.id===p.id)).map((p,i)=>{
  if(!p||!/^[a-z0-9-]{1,64}$/.test(p.id)||ids.has(p.id)||!Array.isArray(p.tasks)||!p.tasks.length||p.tasks.length>50||!Array.isArray(p.done)||!safe(p.name).trim()||p.tasks.some(t=>!safe(t).trim()))throw Error();
  ids.add(p.id);
  const t=templates.find(x=>x.id===p.id),q=t?structuredClone(t):{name:safe(p.name,60),id:p.id,description:safe(p.description,180),tasks:p.tasks.map(t=>safe(t,150)),rev:'R1',files:[]};
  q.done=[...new Set(p.done.filter(n=>Number.isInteger(n)&&n>=0&&n<q.tasks.length))];
  Object.assign(q,fallback(q,i));q.notes=safe(p.notes,4000);
  if(stages.includes(stageOf(p.stage)))q.stage=stageOf(p.stage);if(priorities.includes(p.priority))q.priority=p.priority;
  for(const key of ['collection','material'])q[key]=safe(p[key],40).trim()||q[key];
  if(/^\d{4}-\d\d-\d\d$/.test(p.due))q.due=p.due;
  if(Number.isSafeInteger(p.serial))q.serial=p.serial;
  if(Number.isSafeInteger(p.created))q.created=p.created;
  q.pinned=p.pinned===true;
  if(t){for(const k of shared)if(p.base&&same(q[k],p.base[k]))q[k]=structuredClone(t[k]);q.base=published(t)}
  return q;
 });
 let last=Math.max(0,...items.map(p=>p.serial));
 for(const p of templates)if(!ids.has(p.id))items.push({...structuredClone(p),...fallback(p,last++),base:published(p)});
 return items;
}
let data=decode('[]'),filters={},mode='workflow',layout='tiles',dir=1,timer;
function alertUser(t){$('toast').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('toast').textContent='',3200)}
function store(){try{localStorage.setItem(storage,JSON.stringify(data));$('save').textContent='Saved in this browser'}catch{$('save').textContent='Storage unavailable. Use Export.'}}
function savePrefs(){try{localStorage.setItem(prefs,JSON.stringify({sort:$('sortBy').value,group:$('group').value,dir,layout,filters}))}catch{}}
try{
 const s=localStorage.getItem(storage)||localStorage.getItem('darkcore:a2l:v1');
 if(s){data=decode(s);store()}
 const v=JSON.parse(localStorage.getItem(prefs)||'{}');
 if(v.sort)$('sortBy').value=v.sort;if(v.group)$('group').value=v.group;
 dir=v.dir===-1?-1:1;layout=v.layout==='list'?'list':'tiles';filters=v.filters||{};if(filters.stage)filters.stage=stageOf(filters.stage)
}catch{$('save').textContent='Storage unavailable. Use Export.'}
const options=(arr,val)=>arr.map(t=>'<option '+(t===val?'selected':'')+' value="'+esc(t)+'">'+esc(t)+'</option>').join('');
const byId=id=>data.find(p=>p.id===id), serial=p=>'P–'+String(p.serial).padStart(3,'0');
const status=p=>'<span class="status s'+stages.indexOf(p.stage)+'">'+esc(p.stage)+'</span>';
const pin=p=>'<button class="pin" data-pin="'+p.id+'" aria-label="'+(p.pinned?'Unpin':'Pin')+' '+esc(p.name)+'" aria-pressed="'+p.pinned+'" title="'+(p.pinned?'Unpin':'Pin to top')+'">'+icon('pin')+'</button>';
const move=p=>'<button class="move" data-move="'+p.id+'" aria-label="Move '+esc(p.name)+' in manual order" title="Drag to reorder, or click to move up">'+icon('move')+'</button>';
const shot=p=>'<img src="assets/designs/'+p.id+'.webp" width="960" height="600" alt="Render of the '+esc(p.name)+'">';
const stuff=p=>p.material==='TBD'?'Material not chosen':p.material;
const quick=p=>[p.facts?.Time,p.facts?.Weight].filter(Boolean).map(esc);
function art(p){
 return '<div class="stage'+(p.folder?' photo':'')+'">'+(p.spin?'<div role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="345" aria-valuenow="0" aria-label="Rotate '+esc(p.name)+' with arrow keys" class="model" style="background-image:url(assets/'+p.id+'.webp)"></div><button class="turn" title="Rotate 15 degrees">'+icon('spin')+'<span>360°</span></button>':p.folder?shot(p):'<strong class="emptyArt">'+serial(p)+'</strong>')+'<span class="tag">'+serial(p)+' &nbsp; / &nbsp; '+esc(p.rev)+'</span>'+pin(p)+'<span class="kind">'+(p.spin||(p.folder?'Render':esc(p.collection)))+'</span></div>';
}
function thumb(p){return '<button class="thumb" data-open="'+p.id+'" tabindex="-1" aria-hidden="true">'+(p.spin?'<span class="still" style="background-image:url(assets/'+p.id+'.webp)"></span>':p.folder?shot(p):'<span class="none">'+serial(p)+'</span>')+'</button>'}
const title=p=>'<button class="name" data-open="'+p.id+'">'+esc(p.name)+'</button>';
function tile(p){return '<article data-id="'+p.id+'">'+art(p)+'<div class="caption"><div class="line"><h2>'+title(p)+'</h2>'+status(p)+'</div><div class="sub">'+esc(p.collection)+' <i></i> '+esc(p.material)+quick(p).map(t=>' <i></i> '+t).join('')+(p.due?' <i></i> '+p.due:'')+'</div><div class="foot">'+move(p)+'<button class="next" data-open="'+p.id+'"><span>'+two(p.done.length)+' / '+two(p.tasks.length)+'</span>'+esc(next(p))+icon('go')+'</button></div></div></article>'}
function table(a){return '<div class="table"><div class="tr headings"><span></span>'+[['name','Project'],['stage','Stage'],['collection','Collection'],['material','Material'],['priority','Priority'],['due','Due date'],['progress','Checks']].map(([k,title])=>'<button data-sort="'+k+'">'+title+($('sortBy').value===k?icon('arrow'):'')+'</button>').join('')+'</div>'+a.map(p=>'<div class="tr" data-id="'+p.id+'">'+move(p)+'<div class="projectName">'+pin(p)+title(p)+'</div>'+status(p)+'<span>'+esc(p.collection)+'</span><span>'+esc(p.material)+'</span><span>'+p.priority+'</span><span>'+(p.due||'—')+'</span><span>'+p.done.length+' / '+p.tasks.length+'</span></div>').join('')+'</div>'}
const empty={Idea:'New ideas start here. Use New project.',Printing:'Move a card here when its print starts.',Complete:'Nothing printed and tested yet.'};
function ticket(p){return '<div class="ticket" draggable="true" data-id="'+p.id+'">'+thumb(p)+'<div class="body"><div class="line">'+title(p)+pin(p)+'</div><p class="facts">'+[esc(stuff(p)),...quick(p)].join(' <i></i> ')+'</p>'+(p.hold?hold(p):'<p>'+(p.tests?'<b>Tests:</b> '+esc(p.tests):p.first?'<b>First:</b> '+esc(p.first):'<b>Next:</b> '+esc(next(p)))+'</p>')+'<select aria-label="Stage of '+esc(p.name)+'" data-stage="'+p.id+'">'+options(stages,p.stage)+'</select></div></div>'}
function workflow(a){
 const rows=stages.map(s=>a.filter(p=>p.stage===s));
 return '<div class="jump" role="navigation" aria-label="Columns">'+stages.map((s,i)=>'<a href="#lane'+i+'">'+s+' <b>'+rows[i].length+'</b></a>').join('')+'</div><div class="lanes" style="--cols:'+rows.map(r=>r.length>4?'minmax(0,2fr)':r.length?'minmax(0,1fr)':'minmax(112px,.5fr)').join(' ')+'">'+stages.map((s,i)=>'<section id="lane'+i+'" data-lane="'+i+'"'+(rows[i].length>4?' class="wide"':rows[i].length?'':' class="bare"')+'><h2 class="status s'+i+'">'+s+'<span>'+rows[i].length+'</span></h2><div class="cards">'+(rows[i].map(ticket).join('')||'<div class="slot">'+(a.length===data.length&&empty[s]||'No projects')+'</div>')+'</div></section>').join('')+'</div><details class="old"><summary>'+REPLACED.length+' replaced designs, don’t print</summary><ul>'+REPLACED.map(([n,why])=>'<li>'+esc(n)+'<span>'+esc(why)+'</span></li>').join('')+'</ul>'+outside(repo+'older-versions','Old files on GitHub')+'</details>'
}
function compare(a,b,k){
 if(k==='manual')return data.indexOf(a)-data.indexOf(b);
 if(k==='progress')return rank(a)-rank(b);
 if(k==='priority')return priorities.indexOf(a.priority)-priorities.indexOf(b.priority);
 if(k==='stage')return stages.indexOf(a.stage)-stages.indexOf(b.stage);
 if(k==='created')return a.created-b.created;
 if(k==='due'&&(!a.due||!b.due))return dir*(!!b.due-!!a.due);
 return String(a[k]).localeCompare(String(b[k]),'en',{numeric:true,sensitivity:'base'})
}
function render(){
 const keys=Object.keys(labels),sort=$('sortBy').value||'manual',group=$('group').value,q=$('query').value.trim().toLowerCase();
 const allowed={stage:stages,priority:priorities,pinned:['Pinned only'],collection:[...new Set(data.map(p=>p.collection))].sort(),material:[...new Set(data.map(p=>p.material))].sort()};
 for(let k of keys)if(!allowed[k].includes(filters[k]))delete filters[k];
 const active=keys.filter(k=>filters[k]);
 $('options').innerHTML=keys.map(k=>'<label>'+labels[k]+'<select data-key="'+k+'"><option value="">All</option>'+options(allowed[k],filters[k])+'</select></label>').join('')+'<button data-reset>Clear all</button>';
 $('active').textContent=active.length||'';$('applied').hidden=!active.length||mode==='library';
 $('applied').innerHTML=active.map(k=>'<button data-clear="'+k+'">'+esc(filters[k])+icon('close')+'</button>').join('')+'<button data-reset>Clear all</button>';
 const a=data.filter(p=>active.every(k=>k==='pinned'?p.pinned:p[k]===filters[k])&&[p.name,serial(p),p.collection,p.description,p.material,p.stage,p.priority,p.notes,...p.tasks].join(' ').toLowerCase().includes(q)).sort((a,b)=>Number(b.pinned)-Number(a.pinned)||dir*compare(a,b,sort));
 $('count').textContent=two(mode==='library'?templates.reduce((n,p)=>n+p.files.length,0):a.length);$('lead').hidden=mode!=='workflow';
 $('reverse').setAttribute('aria-pressed',dir<0);$('reverse').title=dir<0?'Descending · switch to ascending':'Ascending · switch to descending';
 for(const id of ['tiles','list'])$(id).setAttribute('aria-pressed',id===layout);
 document.body.dataset.layout=layout;document.body.dataset.mode=mode;document.body.dataset.reverse=dir<0;
 const html=items=>layout==='tiles'?'<div class="tiles">'+items.map(tile).join('')+'</div>':table(items);
 $('projects').innerHTML=!a.length?'<div class="blank">No projects match this view.<button data-reset>Clear filters</button></div>':mode==='workflow'?workflow(a):group?[...new Set(a.map(p=>p[group]))].sort((x,y)=>compare({[group]:x},{[group]:y},group)).map(g=>'<h3 class="group">'+esc(g)+'</h3>'+html(a.filter(p=>p[group]===g))).join(''):html(a);
 document.querySelectorAll('.model').forEach(spin);
 document.querySelectorAll('.move').forEach(b=>{b.draggable=true});
 savePrefs()
}
function view(id){
 mode=id;for(let k of ['board','library','workflow'])$(k).setAttribute('aria-pressed',id===k);
 document.querySelector('h1').textContent=({board:'Project index',workflow:'Project board',library:'Print files'})[id];
 $('files').hidden=id!=='library';$('tools').hidden=$('projects').hidden=id==='library';
 if(id==='library')toggle(false);render()
}
function toggle(on){$('filter').setAttribute('aria-expanded',on);$('options').hidden=!on}
function reset(){filters={};$('query').value='';render()}
function save(){store();render()}
function order(k){if($('sortBy').value===k)dir*=-1;else{$('sortBy').value=k;dir=1}render()}
function reorder(id,target){if(id===target)return;const p=byId(id),to=data.indexOf(byId(target));if(!p||to<0)return;data.splice(data.indexOf(p),1);data.splice(to,0,p);$('sortBy').value='manual';dir=1;$('group').value='';save()}
function setStage(id,s){if(!byId(id)||!stages.includes(s))return;byId(id).stage=s;save()}
for(let id of ['board','library','workflow'])$(id).onclick=()=>view(id);
$('filter').onclick=()=>toggle($('options').hidden);$('query').oninput=render;
$('options').onchange=e=>{filters[e.target.dataset.key]=e.target.value;render()};
$('group').onchange=render;$('sortBy').onchange=()=>{dir=1;render()};$('reverse').onclick=()=>order($('sortBy').value);
for(const k of ['tiles','list'])$(k).onclick=()=>{layout=k;render()};
document.addEventListener('keydown',e=>{if(e.key==='/'&&!document.querySelector('dialog[open]')&&!['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName)&&mode!=='library'){e.preventDefault();$('query').focus()}});
document.querySelector('main').onclick=e=>{
 const b=e.target.closest('button');if(!b)return;const x=b.dataset;
 if(x.open)openBuild(byId(x.open));if(x.pin){const p=byId(x.pin);p.pinned=!p.pinned;save()}
 if(x.sort)order(x.sort);if(x.clear){delete filters[x.clear];render()}if(b.hasAttribute('data-reset'))reset();
 if(x.move){let a=data.filter(p=>p.pinned===byId(x.move).pinned);let i=a.indexOf(byId(x.move));reorder(x.move,a[(i+a.length-1)%a.length].id)}
};
$('projects').onchange=e=>{if(e.target.dataset.stage)setStage(e.target.dataset.stage,e.target.value)};
let dragged;
$('projects').ondragstart=e=>{const row=e.target.closest('[data-id]');if(!row)return;dragged=row.dataset.id;e.dataTransfer.setData('text/plain',dragged);e.dataTransfer.effectAllowed='move'};
$('projects').ondragover=e=>{if(dragged&&e.target.closest('[data-lane],[data-id]'))e.preventDefault()};
$('projects').ondrop=e=>{e.preventDefault();const lane=e.target.closest('[data-lane]'),target=e.target.closest('[data-id]');if(!dragged)return;if(lane)setStage(dragged,stages[+lane.dataset.lane]);else if(target)reorder(dragged,target.dataset.id);dragged=null};
$('projects').ondragend=()=>dragged=null;
function head(t){return '<div class="line"><h2>'+esc(t)+'</h2><button type="button" class="close" aria-label="Close">'+icon('close')+'</button></div>'}
function show(d){d.querySelector('.close').onclick=()=>d.close();d.setAttribute('aria-label',d.querySelector('h2').textContent);d.showModal();d.scrollTop=0;d.onclose=()=>{if(!d.open)d.innerHTML=''}}
function openBuild(p){
 const d=$('detail');
 d.innerHTML=head(p.name)+'<p>'+esc(p.description)+'</p>'+(p.folder?shot(p):'')+(p.hold?hold(p):'')+(p.facts?'<dl>'+Object.entries({...p.facts,...(p.tests?{'Tests':p.tests}:{'Print first':p.first})}).map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+esc(v)+'</dd></div>').join('')+'</dl>':'')
 +(p.files.length||p.about||p.folder?'<h3>Files</h3>'+(p.about?'<p>'+esc(p.about)+'</p>':'')+p.files.map(link).join('')+folder(p)+credit(p):'')
 +'<h3>Stage</h3><div class="line"><select id="changeStage" aria-label="Stage">'+options(stages,p.stage)+'</select><button id="change" class="btn">Edit details</button></div><p class="small">'+[p.collection,p.material,p.priority+' priority',p.due?'Due '+p.due:''].filter(Boolean).map(t=>esc(t)).join(' &nbsp; / &nbsp; ')+'</p><h3>Checklist</h3>'+p.tasks.map((t,i)=>'<label class="task"><input type="checkbox" value="'+i+'" '+(p.done.includes(i)?'checked':'')+'>'+esc(t)+'</label>').join('')+'<label>Build notes<textarea id="notes" rows="4" maxlength="4000"></textarea></label><small>Notes and edits stay in this browser.</small><div class="actions"><button class="primary" id="done">Done</button></div>';
 $('notes').value=p.notes;$('notes').oninput=()=>{p.notes=$('notes').value;store()};
 $('changeStage').onchange=e=>setStage(p.id,e.target.value);
 d.onchange=e=>{if(e.target.type==='checkbox'){p.done=[...d.querySelectorAll('input:checked')].map(el=>+el.value);if(rank(p)===1)p.stage='Complete';else if(p.stage==='Complete'||(p.done.length&&p.stage==='Idea'))p.stage='Designing';$('changeStage').value=p.stage;save()}};
 $('done').onclick=()=>{render();d.close()};$('change').onclick=()=>{d.close();editor(p)};show(d)
}
function editor(p){
 const d=$('edit'),fixed=templates.some(t=>t.id===p?.id);
 d.innerHTML='<form>'+head(p?'Edit project':'New project')+'<p>Changes are saved in this browser.</p>'+(fixed?'':'<label>Name<input id="projectName" required maxlength="60"></label><label>Description<input id="desc" maxlength="180"></label>')+'<div class="fields"><label>Stage<select id="editStage">'+options(stages,p?.stage||'Idea')+'</select></label><label>Priority<select id="editPriority">'+options(priorities,p?.priority||'Normal')+'</select></label><label>Collection<input id="bucket" maxlength="40" list="collections" placeholder="Unsorted"><datalist id="collections">'+options([...new Set(data.map(t=>t.collection))])+'</datalist></label><label>Material<input id="editMat" maxlength="40" list="materials" placeholder="TBD"><datalist id="materials">'+options(['PLA','PETG','TPU','ABS','ASA'])+'</datalist></label><label>Due date<input type="date" id="due"></label></div>'+(fixed?'':'<label>Checklist, one task per line<textarea id="tasks" rows="5" required></textarea></label>')+'<div class="actions"><button class="primary">Save project</button>'+(p&&!fixed?'<button id="remove" type="button" class="btn">Remove project</button>':'')+'</div></form>';
 if(!fixed){$('projectName').value=p?.name||'';$('desc').value=p?.description||'';$('tasks').value=(p?.tasks||['Design the model','Check A2L fit','Slice and preview','Print the parts','Test the assembly']).join('\n')}
 $('bucket').value=p?.collection||'';$('editMat').value=p?.material||'';$('due').value=p?.due||'';
 if($('remove'))$('remove').onclick=()=>{if(confirm('Remove this project from this browser?')){data=data.filter(t=>t.id!==p.id);save();d.close()}};
 d.querySelector('form').onsubmit=e=>{e.preventDefault();let item=p||{id:crypto.randomUUID(),rev:'R1',notes:'',files:[],created:Date.now(),serial:1+Math.max(0,...data.map(t=>t.serial)),pinned:false};
 if(!fixed){const tasks=$('tasks').value.split('\n').map(s=>s.trim()).filter(Boolean);if(!$('projectName').value.trim()||!tasks.length||tasks.length>50||tasks.some(t=>t.length>150)||new Set(tasks).size!==tasks.length){alert('Enter a name and 1 to 50 unique tasks of up to 150 characters each.');return}
 item.name=$('projectName').value.trim();item.description=$('desc').value.trim();item.done=p?tasks.map((t,i)=>p.done.includes(p.tasks.indexOf(t))?i:-1).filter(i=>i>=0):[];item.tasks=tasks}
 Object.assign(item,{stage:$('editStage').value,priority:$('editPriority').value,material:$('editMat').value.trim()||'TBD',collection:$('bucket').value.trim()||'Unsorted',due:$('due').value});
 if(!p){data.push(item);reset()}d.close();if(mode==='library')view('workflow');save();alertUser('Project saved')};show(d);if(!fixed)$('projectName').focus()
}
$('new').onclick=()=>editor();
$('export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='project-index.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500)};
$('restore').onclick=()=>$('backup').click();
$('backup').onchange=async e=>{let f=e.target.files[0];if(!f)return;try{if(f.size>10000000)throw Error();let imported=decode(await f.text());if(confirm('Replace this browser’s projects with the selected backup?')){data=imported;reset();save();view('workflow');alertUser('Backup restored')}}catch{alertUser('Choose a valid project backup.')}e.target.value=''};
const tabs={'#projects':'board','#files':'library'};
window.onhashchange=()=>{if(tabs[location.hash])view(tabs[location.hash])};
view(tabs[location.hash]||'workflow');
