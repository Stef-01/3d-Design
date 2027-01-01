// "My tower": the diary for the real plants. Entries live in the page's own database (owner only); without one they stay in this browser.
import * as M from './model.js';
import * as P from './plan.js';
const n0 = x => Math.round(x).toLocaleString('en-AU'), n1 = x => x.toFixed(1), KEY = 'grow-tower-diary';
const el = (t, cls, text) => { const e = document.createElement(t); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };

// ---------- saving. Edits show at once, wait in `pend`, and go out one write at a time per document
function createStore(changed) {
  const s = { where: 'loading', note: '', plantings: new Map(), entries: new Map() }, server = { plantings: new Map(), entries: new Map() }, pend = new Map(), busy = new Set(); let db = null, timer;
  const show = coll => { s[coll] = new Map(server[coll]); for (const [k, v] of pend) { const [c, id] = k.split('/'); if (c === coll) s[coll].set(id, { ...s[coll].get(id), ...v }); } };
  const local = { read() { try { return JSON.parse(localStorage.getItem(KEY)) ?? {}; } catch { return {}; } }, write() { try { localStorage.setItem(KEY, JSON.stringify({ plantings: [...server.plantings], entries: [...server.entries] })); return true; } catch { return false; } } };
  const say = note => { s.note = note; changed(); };
  function useLocal() { clearTimeout(timer); const d = local.read(); server.plantings = new Map(d.plantings); server.entries = new Map(d.entries); show('plantings'); show('entries'); s.where = 'local'; for (const k of [...pend.keys()]) flush(k); changed(); }
  async function flush(k, again) {
    if (s.where === 'loading' || busy.has(k) || !pend.has(k)) return; const [coll, id] = k.split('/'), patch = pend.get(k); busy.add(k); pend.delete(k); const full = { ...server[coll].get(id), ...patch };
    try {
      if (s.where === 'local') { server[coll].set(id, full); if (!local.write()) throw { code: 'local' }; }
      else { if (s.note !== 'Saving') say('Saving'); const ref = db.doc(k); server[coll].has(id) ? await ref.update(patch) : await ref.set(full); server[coll].set(id, full); }
      busy.delete(k); if (pend.has(k)) return flush(k); if (!busy.size) say('Saved');
    } catch (e) {
      busy.delete(k); pend.set(k, { ...patch, ...pend.get(k) }); if (e?.code === 'unavailable' && !again) return setTimeout(() => flush(k, true), 1500);
      say(e?.code === 'invalid_argument' ? 'Not saved. Only the owner of this page can write here.' : e?.code === 'quota_exceeded' ? 'Not saved. This page is out of space.' : 'Not saved yet. Your changes are still on this screen.');
    }
  }
  s.retry = () => { for (const k of [...pend.keys()]) flush(k); };
  s.unsaved = () => pend.size + busy.size > 0;
  s.save = (coll, id, patch) => { const k = `${coll}/${id}`; pend.set(k, { ...pend.get(k), ...patch }); show(coll); flush(k); changed(); };
  s.remove = async (pid) => { const ids = [...server.entries].filter(([, e]) => e.pid === pid).map(([id]) => id); try { if (s.where === 'db') { for (const id of ids) await db.doc('entries/' + id).delete(); await db.doc('plantings/' + pid).delete(); } for (const id of ids) { server.entries.delete(id); pend.delete('entries/' + id); } server.plantings.delete(pid); pend.delete('plantings/' + pid); if (s.where === 'local') local.write(); show('plantings'); show('entries'); say('Deleted'); } catch { say('It could not be deleted just now. Try again.'); } };
  (async () => {
    await null; let got; try { got = window.claude?.use ? await window.claude.use('db') : null; } catch { got = null; } if (!got) return useLocal(); db = got; const seen = new Set();
    timer = setTimeout(() => { if (s.where === 'loading') say('Still opening your diary. Check your connection.'); }, 10000);
    for (const coll of ['plantings', 'entries']) db.collection(coll).limit(1000).onSnapshot(q => {
      const m = new Map(q.docs.map(d => [d.id, { ...d.data() }])); for (const k of busy) { const [c, id] = k.split('/'); if (c === coll && server[coll].has(id) && !m.has(id)) m.set(id, server[coll].get(id)); } server[coll] = m; show(coll);
      if (!q.metadata.fromCache) { seen.add(coll); if (seen.size === 2 && s.where === 'loading') { clearTimeout(timer); s.where = 'db'; s.note = ''; const d = local.read(); let moved = false; for (const c of ['plantings', 'entries']) for (const [id, v] of d[c] ?? []) if (!server[c].has(id)) { pend.set(`${c}/${id}`, v); show(c); moved = true; } for (const k of [...pend.keys()]) flush(k); if (moved) try { localStorage.removeItem(KEY); } catch {} } }
      changed();
    }, () => { clearTimeout(timer); say(s.where === 'loading' ? 'Your diary can\'t be opened right now. Reload to try again.' : 'Lost touch with your diary. Reload before you add more.'); });
  })();
  return s;
}

const FIELDS = { ph: { name: 'pH', step: '0.1', min: 3, max: 10 }, ec: { name: 'Food strength', unit: 'mS/cm', step: '0.1', min: 0, max: 10 }, temp: { name: 'Water', unit: 'C', step: '0.5', min: 0, max: 50 }, grams: { name: 'One middle plant', unit: 'g', step: '1', min: 0, max: 3000 }, picked: { name: 'Picked today', unit: 'g', step: '1', min: 0, max: 20000 } };
export function createDiary({ root, picks, setup, draw, aim, lights }) {
  const ui = { crop: 'lettuce', from: 'seed', start: P.iso(new Date()), date: null, edit: false, sure: false, harvest: false }, store = createStore(() => { if (on) { render(); draw(); } }); let on = false, form = null, formKey = '', cache = {}, today = P.iso(new Date());
  const live = () => { let b = null; for (const [id, p] of store.plantings) if (!p.ended && p.start && p.setup?.crop in M.CROPS && (!b || (p.made ?? 0) > (b.made ?? 0))) b = { id, ...p }; return b; };
  const S = p => { const k = JSON.stringify(p.setup); if (cache.k !== k) cache = { k, s: P.run(p) }; return cache.s; };
  const log = p => [...store.entries].filter(([, e]) => e.pid === p.id && e.date).map(([, e]) => e).sort((a, b) => a.date < b.date ? -1 : 1);
  const day = () => ui.date && ui.date < today ? ui.date : today;
  const put = (p, patch) => store.save('entries', `${p.id}_${day()}`, { pid: p.id, date: day(), ...patch });
  const field = (label, input) => { const l = el('label', 'fl'); l.append(el('span', '', label), input); return l; }, dateIn = (id, v, on, o = {}) => { const i = el('input'); Object.assign(i, { type: 'date', id, ...o }); i.value = v; i.onchange = () => i.value && on(i.value); return i; };
  const btn = (text, cls, on) => { const b = el('button', cls, text); b.type = 'button'; b.onclick = on; return b; };
  const words = s => `${M.PUMPS[s.pump].name}, ${M.FILTERS[s.filter].name.toLowerCase()}, ${lights[s.light][0].toLowerCase()}, about ${s.air} C`;

  function begin() {                                                              // no crop growing yet
    const c = M.CROPS[ui.crop], box = el('div'), wait = store.where === 'loading', past = [...store.plantings].filter(([, p]) => p.ended).sort((a, b) => a[1].start < b[1].start ? 1 : -1);
    box.append(el('h2', '', past.length ? 'Start the next crop' : 'Track your real tower'), el('p', 'lead2', 'Pick what you\'re growing and the day you start. You get each day\'s jobs, and I compare your plants with the simulation.'));
    box.append(el('p', 'lab', 'Growing'), picks(Object.keys(M.CROPS).map(k => [k, M.CROPS[k].name]), () => ui.crop, k => { ui.crop = k; render(); draw(); }, { cls: 'three' }));
    if (!c.fruit) box.append(el('p', 'lab', 'Starting from'), picks([['seed', 'Seeds'], ['seedling', 'Bought seedlings']], () => ui.from, k => { ui.from = k; render(); }, { cls: 'row' }));
    box.append(field(c.fruit ? 'Day the young plants go in' : ui.from === 'seed' ? 'Day you sow the seeds' : 'Day they go into the tower', dateIn('d-start', ui.start, v => { ui.start = v; render(); })));
    const p = { start: ui.start, from: c.fruit ? 'seed' : ui.from, setup: { ...setup(), crop: ui.crop } }, s = P.run(p); box.append(el('p', 'note', `Your setup: ${words(p.setup)}. Change it in Build, then come back. ${s.kg < .1 ? 'Nothing much grows with this setup.' : c.fruit ? `First berries around ${P.nice(P.dateOf(p, c.first))}.` : s.ready === null ? 'With this setup they stay small.' : `Ready around ${P.nice(P.dateOf(p, s.ready))}.`}`));
    const go = btn(wait ? 'Opening your diary' : 'Start the diary', 'btn', () => { ui.date = null; store.save('plantings', 'p' + Date.now().toString(36), { start: ui.start, from: p.from, setup: p.setup, made: Date.now(), ended: null }); sync(); }); go.disabled = wait; go.id = 'd-go'; const nav = el('div', 'nav'); nav.append(go); box.append(nav);
    if (past.length) { box.append(el('h3', '', 'Earlier crops')); const ul = el('ul', 'days'); for (const [, q] of past) { const li = el('li'); li.append(el('b', '', `${M.CROPS[q.setup.crop].name}, ${P.nice(q.start, { day: 'numeric', month: 'short', year: 'numeric' })}`), el('span', '', q.kg ? `${n1(q.kg)} kg. The simulation said ${n1(q.plan ?? 0)} kg.` : 'No harvest written down.')); ul.append(li); } box.append(ul); }
    return [box];
  }
  function inputs(p) {                                                            // built once per day so typing is never interrupted
    const k = p.id + day(); if (form && formKey === k) { const e = store.entries.get(`${p.id}_${day()}`) ?? {}; for (const i of form.querySelectorAll('input,textarea')) { if (i === document.activeElement) continue; const v = e[i.name] ?? ''; if (i.value !== String(v)) i.value = v; } hints(p); return form; }
    formKey = k; form = el('div', 'reads'); const e = store.entries.get(`${p.id}_${day()}`) ?? {}, c = P.crop(p);
    for (const [k2, f] of Object.entries(FIELDS)) { if (P.dayNo(p, day()) < c.move - 2) break; if (k2 === 'picked' && !c.fruit) continue; if (k2 === 'grams' && c.fruit) continue; const row = el('div', 'rd'), i = el('input'), h = el('p', 'hint'); h.id = 'h-r-' + k2; Object.assign(i, { type: 'number', inputMode: 'decimal', step: f.step, min: f.min, max: f.max, id: 'r-' + k2, name: k2 }); i.setAttribute('aria-describedby', h.id); i.value = e[k2] ?? '';
      i.onchange = () => { let v = i.value === '' ? null : parseFloat(i.value); if (k2 === 'ec' && v > 100) { v = Math.round(v / 10) / 100; i.value = v; } if (v !== null && (!(v >= f.min) || v > f.max)) { h.textContent = `That looks off. It should be ${f.min} to ${f.max}.`; h.className = 'hint bad'; return; } put(p, { [k2]: v, ...(k2 === 'ph' || k2 === 'ec' ? v === null ? {} : { j_check: true } : k2 === 'grams' && v ? { j_weigh: true } : k2 === 'picked' && v ? { j_pick: true } : {}) }); };
      const l = el('label', '', f.name); l.htmlFor = i.id; row.append(l, i, el('span', 'u', f.unit ?? '')); form.append(row, h); }
    const ta = el('textarea'); Object.assign(ta, { name: 'note', id: 'r-note', rows: 2, maxLength: 2000, placeholder: 'Anything you noticed' }); ta.value = e.note ?? ''; ta.onchange = () => put(p, { note: ta.value.trim() }); form.append(field('Note', ta)); hints(p); return form;
  }
  function hints(p) { const e = store.entries.get(`${p.id}_${day()}`) ?? {}, c = P.crop(p); for (const k of ['ph', 'ec', 'temp']) { const h = form.querySelector('#h-r-' + k), r = P.range(c, k); if (!h) return; if (typeof e[k] === 'number') { const j = P.judge(c, k, e[k]); h.textContent = j.say; h.className = 'hint ' + (j.ok ? 'ok' : 'bad'); } else { h.textContent = `Aim for ${r[0]} to ${r[1]}`; h.className = 'hint'; } } for (const k of ['grams', 'picked']) { const h = form.querySelector('#h-r-' + k); if (h) { h.textContent = k === 'grams' ? 'Without its basket and a wet plug' : 'All plants together'; h.className = 'hint'; } } }
  function chart(p, s, L) {
    const c = P.crop(p), W = root.querySelector('#d-chart')?.clientWidth || 360, end = s.end, x = z => 8 + z / end * (W - 16), val = z => c.fruit ? z.berries * 12 : z.avg, now = Math.min(Math.max(P.dayNo(p, today), 0), end); let sum = 0; const dots = L.map(e => { const d = Math.min(P.dayNo(p, e.date), end); if (c.fruit) { sum += e.picked || 0; return e.picked ? [d, sum] : null; } return typeof e.grams === 'number' ? [d, e.grams] : null; }).filter(Boolean), top = Math.max(val(s.days[end]) * 1.22, ...dots.map(q => q[1]), 1), y = z => 126 - Math.min(z, top) / top * 100, dd = s.days.slice(0, end + 1), path = f => dd.map(z => `${n1(x(z.d))},${n1(y(val(z) * f))}`);
    const ns = 'http://www.w3.org/2000/svg', g = document.createElementNS(ns, 'svg'); g.id = 'd-chart'; g.setAttribute('viewBox', `0 0 ${W} 150`); g.setAttribute('role', 'img'); g.setAttribute('aria-label', `Expected weight by day, with your ${dots.length} weights as dots`);
    g.innerHTML = `<path d="M${path(1.2).join('L')}L${path(.8).reverse().join('L')}Z" fill="#cfe8c4"/><path d="M${path(1).join('L')}" fill="none" stroke="#27762c" stroke-width="3"/><path d="M${n1(x(now))},20V126" stroke="#2a120c" stroke-width="2"/>${dots.map(q => `<circle cx="${n1(x(q[0]))}" cy="${n1(y(q[1]))}" r="6" fill="#0b63d6" stroke="#fff" stroke-width="2"/>`).join('')}<text x="8" y="14" fill="#27762c">Expected ${n0(val(s.days[now]))} g ${c.fruit ? 'in all' : 'a plant'}</text><text x="${W - 8}" y="14" text-anchor="end" fill="#0b63d6">${dots.length ? 'Yours in blue' : 'No weights yet'}</text><text x="8" y="146">Day 0</text><text x="${W - 8}" y="146" text-anchor="end">Day ${end}</text>`; return g;
  }
  function grown(p) {
    const s = S(p), c = P.crop(p), L = log(p), d = P.dayNo(p, today), T = P.status(p, L, s, today), D = day(), J = P.jobs(p, L, s, D), left = J.filter(j => !j.done).length, out = [];
    const head = el('div', 'top ' + T.level); head.append(el('p', 'when', d < P.offset(p) ? `${c.name}, from ${P.nice(p.start)}` : `${c.name}, day ${d}`), el('h2', '', T.title), el('p', 'why', T.text)); if (d >= P.offset(p) && !(c.fruit && d >= c.first)) head.append(el('p', 'due', c.fruit ? `First berries around ${P.nice(P.dateOf(p, c.first))}` : T.level === 'none' && s.ready === null ? 'Likely to stay small with this setup' : `Ready around ${P.nice(P.dateOf(p, T.ready))}`)); out.push(head);
    const jh = el('div', 'jh'); jh.append(el('h3', '', D === today ? left ? `Today, ${left} to do` : J.length ? 'All done for today' : 'Nothing to do today' : P.nice(D)), dateIn('d-date', D, v => { ui.date = v >= today ? null : v < p.start ? p.start < today ? p.start : null : v; render(); }, { min: p.start < today ? p.start : today, max: today })); jh.lastChild.setAttribute('aria-label', 'Writing for this day'); out.push(jh);
    const ul = el('ul', 'jobs'); for (const j of J) { const li = el('li'), b = el('button'); b.type = 'button'; b.id = 'j-' + j.id; b.setAttribute('role', 'checkbox'); b.setAttribute('aria-checked', j.done); const t = el('span'); t.append(el('b', '', j.title), el('small', '', j.how)); b.append(el('i'), t); b.onclick = () => put(p, { ['j_' + j.id]: !j.done }); li.append(b); ul.append(li); } out.push(ul);
    if (d >= P.offset(p)) out.push(el('h3', '', 'Write down'), inputs(p));
    const st = el('p', 'saved', store.note || (store.where === 'loading' ? 'Opening your diary' : '')); st.id = 'd-note'; st.setAttribute('role', 'status'); if (store.note.startsWith('Not saved')) st.append(' ', btn('Try again', 'link', store.retry)); out.push(st); if (store.where === 'local') out.push(el('p', 'note', 'Saved in this browser only. Sign in to Claude to see it on your other devices.'));
    const fig = el('figure'), fc = el('figcaption', '', 'Yours against the simulation'); fig.append(fc, chart(p, s, L)); out.push(fig);
    const W = P.ahead(p, L, s, today); if (W.length) { out.push(el('h3', '', 'Coming up')); const u = el('ul', 'days'); for (const [q, t] of W) { const li = el('li'); li.append(el('b', '', P.nice(q)), el('span', '', t.join(', '))); u.append(li); } out.push(u); }
    const old = L.filter(e => e.date < today).reverse().map(e => [e, [typeof e.grams === 'number' && `${n0(e.grams)} g`, typeof e.picked === 'number' && `${n0(e.picked)} g picked`, typeof e.ph === 'number' && `pH ${e.ph}`, typeof e.ec === 'number' && `food ${e.ec}`, typeof e.temp === 'number' && `${e.temp} C`, e.note].filter(Boolean)]).filter(q => q[1].length).slice(0, 14); if (old.length) { out.push(el('h3', '', 'Earlier')); const u = el('ul', 'days'); for (const [e, t] of old) { const li = el('li'); li.append(el('b', '', P.nice(e.date)), el('span', '', t.join(', '))); u.append(li); } out.push(u); }
    if (ui.harvest) { const f = el('div', 'fin'), i = el('input'); Object.assign(i, { type: 'number', inputMode: 'decimal', step: '0.1', min: 0, max: 50, id: 'd-kg' }); const picked = L.reduce((a, e) => a + (e.picked || 0), 0) / 1000; if (picked) i.value = n1(picked); f.append(el('h3', '', 'Finish this crop'), field('Whole harvest, in kg', i)); const nav = el('div', 'nav'); nav.append(btn('Finish', 'btn', () => { const kg = parseFloat(i.value); ui.harvest = false; ui.date = null; ui.start = today < P.iso(new Date()) ? P.iso(new Date()) : today; store.save('plantings', p.id, { ended: today, kg: kg >= 0 && kg <= 50 ? kg : null, plan: Math.round(s.kg * 100) / 100 }); sync(); }), btn('Not yet', 'link', () => { ui.harvest = false; render(); })); f.append(nav); out.push(f); }
    if (ui.edit) { const f = el('div', 'fin'); f.append(el('h3', '', 'Change the start day'), field(p.from === 'seedling' || c.fruit ? 'Day they went into the tower' : 'Day you sowed the seeds', dateIn('d-move', p.start, v => { ui.edit = false; ui.date = null; store.save('plantings', p.id, { start: v }); sync(); })), btn('Keep it', 'link', () => { ui.edit = false; render(); })); out.push(f); }
    if (ui.sure) { const f = el('div', 'fin'); f.append(el('h3', '', 'Delete this diary?'), el('p', '', `All ${L.length} days you wrote for this crop go with it. It can't be undone.`)); const nav = el('div', 'nav'); nav.append(btn('Delete it', 'btn del', () => { ui.sure = false; ui.date = null; store.remove(p.id).then(sync); }), btn('Keep it', 'link', () => { ui.sure = false; render(); })); f.append(nav); out.push(f); }
    if (!ui.harvest && !ui.edit && !ui.sure) { const nav = el('div', 'nav'); const only = k => { ui.harvest = ui.edit = ui.sure = false; ui[k] = true; render(); root.querySelector('.fin')?.scrollIntoView?.({ block: 'nearest' }); }; nav.append(btn('Finish this crop', 'btn quiet', () => only('harvest')), btn('Change start day', 'link', () => only('edit')), btn('Delete', 'link', () => only('sure'))); out.push(nav); } return out;
  }
  function render() {
    const f = document.activeElement, id = root.contains(f) ? f.id : '', key = root.contains(f) ? f.dataset?.k : '', typing = id && /^(INPUT|TEXTAREA)$/.test(f.tagName) ? f : null, p = live();
    if (typing && form?.contains(typing)) { patch(p); return; } if (typing && typing.id === 'd-kg') return; root.replaceChildren(...(p ? grown(p) : begin())); (id ? root.querySelector('#' + CSS.escape(id)) : key ? root.querySelector(`[data-k="${key}"]`) : null)?.focus({ preventScroll: true });
  }
  function patch(p) { if (!p) return; hints(p); const fresh = grown(p), old = [...root.children]; fresh.forEach((n, i) => { if (n === form) return; const o = old[i]; if (o && o !== form && fresh.length === old.length) o.replaceWith(n); }); }
  const sync = () => { render(); draw(); aim(); };
  const tick = () => { const n = P.iso(new Date()); if (n !== today) { today = n; if (on) sync(); } }; setInterval(tick, 60000); document.addEventListener('visibilitychange', () => { if (!document.hidden) tick(); });
  addEventListener('pagehide', () => document.activeElement?.blur?.()); document.addEventListener('visibilitychange', () => { if (document.hidden && form?.contains(document.activeElement)) document.activeElement.blur(); });
  addEventListener('beforeunload', e => { if (store.unsaved() && store.where === 'db') e.preventDefault(); });
  return {
    open() { on = true; tick(); render(); }, close() { on = false; }, live, today: () => today,
    setup: () => live()?.setup ?? { ...setup(), crop: ui.crop },
    day() { const p = live(); return p ? Math.max(0, P.dayNo(p, today)) : null; },
    note(d) { const p = live(); if (!p) return ['', '']; const now = Math.max(0, P.dayNo(p, today)); return d === now ? [P.dayNo(p, today) < P.offset(p) ? 'Not started' : 'Today', 'What the simulation expects.'] : [P.nice(P.dateOf(p, d)), d > now ? 'Looking ahead.' : 'Looking back.']; }
  };
}
