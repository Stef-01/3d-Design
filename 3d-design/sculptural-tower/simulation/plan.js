// The diary's thinking, with no page code: which day it is, what to do, and how the real plants compare with the simulation.
import * as M from './model.js';
const DAY = 864e5, utc = s => Date.parse(s + 'T00:00:00Z');
export const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const plus = (s, n) => new Date(utc(s) + n * DAY).toISOString().slice(0, 10), gap = (a, b) => Math.round((utc(b) - utc(a)) / DAY);
export const nice = (s, o = { weekday: 'short', day: 'numeric', month: 'short' }) => new Date(utc(s)).toLocaleDateString('en-AU', { ...o, timeZone: 'UTC' });
export const LUX = { window: 4, shade: 9, sun: 16 };
export const crop = p => M.CROPS[p.setup.crop], offset = p => p.from === 'seedling' ? crop(p).move : 0;
export const run = p => M.season({ ...p.setup, dli: LUX[p.setup.light] });
export const dayNo = (p, date) => gap(p.start, date) + offset(p), dateOf = (p, day) => plus(p.start, day - offset(p));
const span = s => { const n = s.match(/[\d.]+/g).map(Number); return n.length > 1 ? [n[0], n[1]] : [n[0] - .3, n[0] + .3]; };
export function range(c, k) { return k === 'ph' ? span(c.ph) : k === 'ec' ? span(c.ec) : [c.cold, Math.round(c.warm[0] + .5)]; }
export function judge(c, k, v) {                                                 // is one reading in range, and what to do if not
  const [lo, hi] = range(c, k); if (v >= lo - .001 && v <= hi + .001) return { ok: true, say: 'Good' }; const slack = { ph: .3, ec: .25, temp: 1 }[k] + .001; if (v >= lo - slack && v <= hi + slack) return { ok: true, say: 'Close enough' };
  const up = v > hi; return { ok: false, up, say: { ph: up ? 'High. Add pH down a little at a time, wait 15 minutes, test again.' : 'Low. Add pH up a little at a time, wait 15 minutes, test again.', ec: up ? 'Strong. Add plain water.' : 'Weak. Add plant food.', temp: up ? 'Warm. Shade the tank and use shorter rests.' : 'Cold. Move it somewhere warmer.' }[k] };
}
const DAILY = new Set(['look', 'mist']);
export function jobs(p, log, S, date) {                                         // log = this crop's entries in date order; done ones on this date stay listed
  const c = crop(p), d = dayNo(p, date), t = d - c.move, here = log.find(e => e.date === date) ?? {}, before = log.filter(e => e.date < date), last = id => before.findLast(e => e['j_' + id])?.date ?? null, weighed = before.some(e => e.grams), out = [], day0 = dateOf(p, c.move), inTower = last('move') ?? last('plant') ?? (date > day0 ? day0 : date);
  const add = (id, title, how, due = true) => { if (due || here['j_' + id]) out.push({ id, title, how, done: !!here['j_' + id], daily: DAILY.has(id) }); };
  if (gap(p.start, date) < 0) { add('kit', 'Get plugs, plant food and a pH kit', 'A cheap food strength meter helps too.', !last('kit')); add('leak', 'Fill the tank and look for drips', 'Run the pump for an hour with no plants and check every joint.', !last('leak')); add('timer', 'Set the timer', `${M.TIMERS[p.setup.timer][0]}.`, !last('timer')); return out; }
  if (c.fruit) add('plant', 'Put the young plants in their pockets', 'Keep the crown above the plug, or it rots.', t <= 7 && !last('plant'));
  else {
    if (p.from !== 'seedling') { add('sow', 'Sow the seeds', 'One or two seeds in each damp plug.', !last('sow') && d <= 5); add('mist', 'Keep the plugs damp and in the light', d < 5 ? 'No plant food yet.' : 'Weak plant food once the first true leaf shows.', d > 0 && t < 0); add('empty', 'Run the tower empty for a day', `Fill the tank, set it to pH ${c.ph} and look for drips.`, t >= -2 && t <= 1 && !last('empty') && !last('move')); }
    add('move', 'Move them into the tower', 'Drop each plug into its pocket, roots hanging inside.', t >= 0 && t <= 7 && !last('move') && !weighed);
  }
  if (t < 0) return out;
  const since = id => gap(last(id) && last(id) > inTower ? last(id) : inTower, date), from = last('top') && last('top') > inTower ? last('top') : inTower; let used = 0; for (let x = Math.max(0, dayNo(p, from)); x < d; x++) used += S.days[Math.min(x, S.days.length - 1)].use;
  add('look', 'Look and listen', 'Water falling, leaves upright, no drips.');
  if (d > c.move || last('move') || last('plant')) {
    add('top', used > 12 ? 'Fill the tank back up' : `Top up about ${Math.round(used)} litres`, 'Fill to the double line, then test the water.', used > 5.5);
    add('check', 'Test the water', `Aim for pH ${c.ph} and food strength ${c.ec}.`, since('check') >= 3 || (since('check') === t && t >= 1 && !last('check')));
    const every = p.setup.rinse > 28 ? 14 : p.setup.rinse; add('rinse', p.setup.filter === 'none' ? 'Wipe the shower holes' : 'Rinse the filter', p.setup.filter === 'none' ? 'With no filter, bits collect there.' : 'Under a tap, then wipe the shower holes.', since('rinse') >= every);
    if (c.fruit) { add('brush', 'Brush the open flowers', 'A soft brush, every day or two, so the fruit sets.', t >= c.bloom && t < c.last - 30 && since('brush') >= 2); add('pick', 'Pick the ripe berries', 'Red all over. Write down the weight below.', t >= c.first && since('pick') >= 3); }
    else { add('weigh', 'Weigh one middle plant', 'Lift its basket out, let it drip and weigh it. Then subtract what an empty basket with a wet plug weighs.', t >= 7 && since('weigh') >= 7); add('harvest', 'Harvest time', 'Cut whole heads, or pick outer leaves.', d >= status(p, log, S, date).ready); }
  }
  return out;
}
export function ahead(p, log, S, date, n = 7) {                                   // the week to come, if each day's jobs get done
  let L = log.map(e => ({ ...e })); const tick = day => { const J = jobs(p, L, S, day); let e = L.find(x => x.date === day); if (!e) { e = { date: day }; L.push(e); L.sort((a, b) => a.date < b.date ? -1 : 1); } for (const j of J) e['j_' + j.id] = true; return J; }; tick(date);
  const out = []; for (let i = 1; i < n; i++) { const day = plus(date, i), J = tick(day).filter(j => !j.daily); if (J.length) out.push([day, J.map(j => j.title)]); } return out;
}
export function status(p, log, S, date) {
  const c = crop(p), d = dayNo(p, date), t = d - c.move, past = log.filter(e => e.date <= date), lastOf = (k, n) => past.findLast(e => typeof e[k] === 'number' && gap(e.date, date) <= n), bad = ['temp', 'ph', 'ec'].map(k => [k, lastOf(k, 5)]).filter(([k, e]) => e && !judge(c, k, e[k]).ok).map(([k, e]) => ({ temp: `the water was ${judge(c, k, e[k]).up ? 'warm' : 'cold'} at ${e[k]} C`, ph: `pH was ${e[k]}`, ec: `food strength was ${e[k]}` })[k]);
  const plan = c.fruit ? c.first : S.ready ?? c.last, r = { level: 'none', title: 'Going to plan so far', text: '', ready: plan, expect: S.days[Math.min(Math.max(d, 0), S.days.length - 1)] };
  if (gap(p.start, date) < 0) { const n = gap(date, p.start); return { ...r, level: 'soon', title: `Starts in ${n} ${n === 1 ? 'day' : 'days'}`, text: 'Get the tower ready now, so the first day is easy.' }; }
  const why = bad.length ? ` Most likely cause: ${bad[0]}.` : ' Check light first, then food strength.', doubt = ' It could also be my simulation, which no real tower has tested yet.';
  let got, want, on;
  if (c.fruit) { const sum = past.reduce((a, e) => a + (e.picked || 0), 0); if (t < c.first + 14) { r.text = bad.length ? `One thing to fix: ${bad[0]}.` : t < c.bloom ? `Flowers are due around ${nice(dateOf(p, c.bloom + c.move))}.` : `First ripe berries are due around ${nice(dateOf(p, c.first + c.move))}.`; if (bad.length) { r.level = 'watch'; r.title = 'Something to fix'; } return r; } if (!past.some(e => e.picked)) { r.text = 'Write down the weight each time you pick, and I can compare it with the simulation.'; return r; } got = sum; want = r.expect.berries * 12; on = `You have picked ${Math.round(sum)} g. The simulation expected about ${Math.round(want)} g by now.`; }
  else { const e = lastOf('grams', 10), x = e && S.days[Math.min(Math.max(dayNo(p, e.date), 0), S.days.length - 1)]; if (!e || dayNo(p, e.date) < c.move + 5) { r.text = bad.length ? `One thing to fix: ${bad[0]}.` : t < 7 ? 'There is nothing to compare yet. The first weigh-in comes a week after they move into the tower.' : 'Weigh one middle plant and I can tell you if they are on track.'; if (bad.length) { r.level = 'watch'; r.title = 'Something to fix'; } return r; }
    got = e.grams; want = x.avg; on = `Your plant weighed ${Math.round(got)} g on day ${x.d}. The simulation expected about ${Math.round(want)} g.`;
    const tau = g => c.T0 - Math.log(Math.max(1e-6, c.A / Math.min(g, c.A * .985) - 1)) / c.K, tm = tau(got), pace = tm / Math.max(1, x.d - c.move); r.ready = pace > 0 ? Math.min(c.last + 40, Math.max(d, Math.round(x.d + Math.max(0, tau(c.ready) - tm) / pace))) : c.last + 40; }
  const q = got / Math.max(want, 1); [r.level, r.title] = q >= 1.2 ? ['ahead', 'Ahead of plan'] : q >= .8 ? ['ok', 'On track'] : q >= .55 ? ['watch', 'A little behind'] : ['behind', 'Well behind'];
  r.q = q; r.text = on + (q < .8 ? why + doubt : bad.length ? ` One thing to fix: ${bad[0]}.` : ''); return r;
}
