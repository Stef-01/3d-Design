'use strict';
const $=id=>document.getElementById(id),icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>',esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const templates=[
 {id:'dock',name:'MagSafe 3 dock',rev:'R1',description:'Under-desk charging for the 14-inch M3 MacBook Pro.',tasks:['Model the rails and adjustable holder','Check the ejector travel','Slice both A2L plates','Test the unplugged connector fit','Print and assemble the rails','Test the load, release and charging'],done:[0,1,2],spec:'PETG · 2 plates · 363 g estimated',notes:'Print the plug gauge first. Use a bare Mac and check the holder with the adapter unplugged. The magnet and desk mounts need physical testing.',files:[['MagSafe-Dock-A2L.3mf','A2L print project','PETG · Continuous rails'],['gauge.3mf','Plug fit gauge','Single part · 3MF'],['dock-guide.pdf','Assembly guide','PDF · Original split-rail version'],['dock.glb','Installed model','GLB · Assembly reference'],['magsafe-dock-r1.zip','Original R1 package','ZIP · Split rails, mounting template and source']]},
 {id:'desk',name:'DESKÄBILD lap desk',rev:'R2',description:'An IKEA BILLY shelf conversion with cable passages.',tasks:['Measure the original shelf seat','Revise the leg geometry','Slice all five A2L plates','Check the shelf with both gauges','Print two legs and matching trims','Test stability on a flat surface'],done:[0,1,2],spec:'PLA · 5 plates · 1.62 kg estimated',notes:'Illustrative model. Amethyst3D’s source and modified files stay local. The standard build needs two copies of plate 1 plus plates 2 and 3. Verify the 262.4 mm opening before printing.',files:[]}
];
const storage='darkcore:a2l:v1',base=()=>structuredClone(templates),clean=p=>({id:p.id,name:p.name.slice(0,60),description:p.description.slice(0,180),rev:p.rev.slice(0,8),tasks:p.tasks.map(t=>t.slice(0,150)),done:[...new Set(p.done)].filter(i=>Number.isInteger(i)&&i>=0&&i<p.tasks.length),notes:p.notes.slice(0,4000),spec:'Bambu Lab A2L',files:[]});
function decode(s){let data=JSON.parse(s);if(!Array.isArray(data)||data.length>500)throw Error();let unique=new Set(),items=data.map(p=>{if(typeof p.id!=='string'||!/^[a-z0-9-]{1,64}$/.test(p.id)||unique.has(p.id)||!p.tasks.length||p.tasks.length>50||!Array.isArray(p.tasks)||!Array.isArray(p.done)||![p.name,p.description,p.rev,p.notes,...p.tasks].every(x=>typeof x==='string'))throw Error();unique.add(p.id);let q=clean(p),t=templates.find(t=>t.id===q.id);return t?{...t,notes:q.notes,done:q.done}:q});return [...items,...base().filter(p=>!unique.has(p.id))]}
let data=base(),filter='All',timer;
function notify(msg){$('toast').textContent=msg;clearTimeout(timer);timer=setTimeout(()=>$('toast').textContent='',3500)}
try{const s=localStorage.getItem(storage);if(s)data=decode(s)}catch{$('save').textContent='Storage unavailable. Export a copy.'}
function save(){try{localStorage.setItem(storage,JSON.stringify(data));$('save').textContent='Changes saved in this browser'}catch{$('save').textContent='Session only. Export a copy.'}render()}
const stage=p=>p.done.length===p.tasks.length?'Complete':p.done.length?'In progress':'Planned';
const code=p=>'DC–'+String(data.indexOf(p)+1).padStart(3,'0');
const progress=p=>'<div class="info"><span class="status '+(stage(p)==='Complete'?'complete':'')+'">'+stage(p)+'</span><span>'+p.done.length+' / '+p.tasks.length+' checks</span></div><div class="progress">'+p.tasks.map((_,i)=>'<i class="'+(p.done.includes(i)?'on':'')+'"></i>').join('')+'</div>';
const link=([f,label,sub])=>'<a class="file" href="models/'+f+'" '+(f.endsWith('pdf')?'target="_blank" rel="noopener"':'download')+'><span>'+label+'<small>'+sub+'</small></span>'+icon(f.endsWith('pdf')?'go':'download')+'</a>';
function artwork(p){
 const known=templates.some(t=>t.id===p.id);
 return '<div class="stage '+(known?'':'custom')+'">'+(known?'<div role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="345" aria-valuenow="0" aria-label="Rotate '+esc(p.name)+' with arrow keys" class="model" style="background-image:url(assets/'+p.id+'.webp)"></div><button class="turn" title="Rotate by 15 degrees">'+icon('spin')+'<span>360° VIEW</span></button>':'<img alt="" src="assets/core.svg">')+'<span class="tag">'+code(p)+'</span><span class="rev">'+esc(p.rev)+'</span><i class="cross"></i></div>';
}
function spin(el){
 let n=0,start,initial;
 function rotate(i){n=(i%24+24)%24;el.style.backgroundPosition=(n%6)*20+'% '+Math.floor(n/6)*100/3+'%';el.setAttribute('aria-valuenow',n*15);el.nextElementSibling.querySelector('span').textContent=String(n*15).padStart(3,'0')+'°'}
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);start=e.clientX;initial=n};
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))rotate(initial+Math.round((e.clientX-start)/14))};
 el.onkeydown=e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();rotate(({ArrowLeft:n-1,ArrowRight:n+1,Home:0,End:23})[e.key])}};
 el.nextElementSibling.onclick=()=>rotate(n+1);
}
function render(){
 let q=$('query').value.trim().toLowerCase();
 const filtered=data.filter(p=>[p.name,p.description,p.spec,p.rev,code(p)].join(' ').toLowerCase().includes(q));
 document.querySelector('.filters').innerHTML=['All','In progress','Planned','Complete'].map(v=>'<button data-filter="'+v+'" aria-pressed="'+(filter===v)+'">'+v+' <span>'+filtered.filter(p=>v==='All'||stage(p)===v).length+'</span></button>').join('');
 let items=filtered.filter(p=>filter==='All'||stage(p)===filter);
 $('projects').innerHTML=items.map(p=>'<article data-id="'+p.id+'">'+artwork(p)+'<div class="body"><div class="summary"><h2><button data-open>'+esc(p.name)+'</button></h2><button data-open aria-label="Open '+esc(p.name)+'">'+icon('go')+'</button></div><p>'+esc(p.description)+'</p>'+progress(p)+'<div class="meta"><span>'+esc(p.spec)+'</span><button data-open>View build '+icon('go')+'</button></div></div></article>').join('')||'<div class="blank">No matching projects.<button id="clear">Clear filters</button></div>';
 document.querySelectorAll('.model').forEach(spin);
 if($('clear'))$('clear').onclick=reset;
}
function reset(){filter='All';$('query').value='';render()}
function view(isBoard){$('board').setAttribute('aria-pressed',isBoard);$('library').setAttribute('aria-pressed',!isBoard);$('projects').hidden=$('tools').hidden=!isBoard;$('files').hidden=isBoard;document.querySelector('h1').textContent=isBoard?'Project board':'Build files'}
$('files').innerHTML='<h2>MagSafe 3 dock</h2><p>Use the A2L project for the continuous rails. The R1 guide covers assembly. Replace parts 01 to 04 with the two long rails on A2L plate 2.</p>'+templates[0].files.map(link).join('')+'<p>Adapted from <a href="https://www.printables.com/model/254298-laptop-under-desk-dock">mairas’ dock v38</a> under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p><h2>DESKÄBILD lap desk</h2><p>Personal revision of Amethyst3D’s design. The model and print files are kept locally. The preview is an original illustration.</p>';
$('board').onclick=()=>view(true);$('library').onclick=()=>view(false);
$('query').oninput=render;
document.querySelector('.filters').onclick=e=>{let b=e.target.closest('button');if(b){filter=b.dataset.filter;render();document.querySelector('[data-filter="'+filter+'"]').focus()}};
for(const id of ['list','tiles'])$(id).onclick=()=>{$('projects').classList.toggle('rows',id==='list');for(const key of ['list','tiles'])$(key).setAttribute('aria-pressed',key===id)};
$('projects').onclick=e=>{if(e.target.closest('[data-open]'))openBuild(data.find(p=>p.id===e.target.closest('article').dataset.id))};
function head(title){return '<div class="summary"><h2 id="heading">'+esc(title)+'</h2><button class="close" aria-label="Close" type="button">'+icon('close')+'</button></div>'}
function show(d){d.setAttribute('aria-labelledby','heading');d.querySelector('.close').onclick=()=>d.close();d.showModal();d.scrollTop=0;d.onclose=()=>{if(!d.open)d.innerHTML=''}}
function openBuild(p){
 const d=$('detail');d.innerHTML=head(p.name)+'<p>'+esc(p.description)+'</p><div id="measure">'+progress(p)+'</div>'+p.tasks.map((t,i)=>'<label class="task"><input type="checkbox" value="'+i+'" '+(p.done.includes(i)?'checked':'')+'>'+esc(t)+'</label>').join('')+'<label>Build notes<textarea id="notes" rows="4" maxlength="4000"></textarea></label><small id="noteState">Saved in this browser only</small>'+(p.id==='dock'?'<h3>A2L files</h3><p>Use the two continuous rails in place of the four split parts in the guide. Check the slice preview before printing.</p>'+p.files.slice(0,3).map(link).join(''):p.id==='desk'?'<p>Personal revision. The modified print files stay local.</p>':'<button class="btn" id="change">Edit project</button>')+'<div class="actions"><button class="primary" id="done">Done</button></div>';
 $('notes').value=p.notes;$('notes').oninput=()=>{p.notes=$('notes').value;save();$('noteState').textContent=$('save').textContent};
 d.onchange=e=>{if(e.target.type==='checkbox'){p.done=[...d.querySelectorAll(':checked')].map(el=>+el.value);$('measure').innerHTML=progress(p);save()}};
 $('done').onclick=()=>d.close();if($('change'))$('change').onclick=()=>{d.close();editor(p)};show(d);
}
function editor(p){
 const d=$('edit');d.innerHTML='<form>'+head(p?'Edit project':'New project')+'<p>Local to this browser. Export a backup to move your work.</p><label>Project name<input id="projectName" maxlength="60" required pattern=".*\\S.*"></label><label>Description<input id="description" maxlength="180"></label><label>Checklist, one task per line<textarea id="tasks" rows="6" required></textarea></label><div class="actions"><button class="primary">Save project</button>'+(p?'<button id="remove" type="button" class="btn">Remove project</button>':'')+'</div></form>';
 $('projectName').value=p?.name||'';$('description').value=p?.description||'';$('tasks').value=(p?.tasks||['Design the model','Check A2L fit','Slice and preview','Print the parts','Test the assembly']).join('\n');
 if(p)$('remove').onclick=()=>{if(confirm('Remove this project from this browser?')){data=data.filter(t=>t!==p);save();d.close()}};
 d.querySelector('form').onsubmit=e=>{e.preventDefault();const tasks=$('tasks').value.split('\n').map(s=>s.trim()).filter(Boolean);if(!tasks.length||tasks.length>50||tasks.some(t=>t.length>150)||new Set(tasks).size!==tasks.length){alert('Use 1 to 50 unique tasks with up to 150 characters each.');return}
 const item=p||{id:crypto.randomUUID(),spec:'Bambu Lab A2L',rev:'R1',notes:'',files:[]};
 item.name=$('projectName').value.trim();item.description=$('description').value.trim();item.done=p?tasks.map((t,i)=>p.done.includes(p.tasks.indexOf(t))?i:-1).filter(i=>i>=0):[];item.tasks=tasks;if(!p)data.push(item);d.close();view(true);reset();save();notify('Project saved')};show(d);$('projectName').focus();
}
$('new').onclick=()=>editor();
$('export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='darkcore-board.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500)};
$('restore').onclick=()=>$('backup').click();
$('backup').onchange=async e=>{let f=e.target.files[0];if(!f)return;try{if(f.size>10000000)throw Error();let next=decode(await f.text());if(confirm('Replace this browser’s project data with the selected backup?')){data=next;save();view(true);reset();notify('Backup restored')}}catch{notify('Choose a valid Darkcore JSON backup.')}e.target.value=''};
render();
