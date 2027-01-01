// The numbers behind the page. Same formulas as src/sim_system.py; checks/parity.txt compares the two.
const g = 9.81, SIG = .072, CD = .6, ID = .0173, PI = Math.PI;
export const RIM = 34, HOLE = 4.8, A = 181, K = .202, T0 = 19.6, UA = 6.2;
const HEADS = [0, .25, .5, .75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.4];
const tab = (P, top) => [[0, top], ...HEADS.map((h, i) => [P[i], h]).filter(x => x[0] > 0).reverse()];
const line = (Q, h) => [[0, h], [Q, 0]];
export const PUMPS = {
  kit: { name: '12 V kit', price: '$23', W: 20, curve: line(1100, 5), hose: true, volts: 12, kind: 'spin' },
  rp15: { name: 'Reefe RP1500', price: '$121', W: 20, curve: tab([1500, 1350, 1200, 1000, 850, 700, 500, 250, 0, 0, 0], 2), hose: false, volts: 240, kind: 'spin' },
  moray: { name: 'Aqua One 2300', price: '$70', W: 30, curve: line(2200, 2.2), hose: true, volts: 240, kind: 'spin' },
  rp24: { name: 'Reefe RP2400', price: '$162', W: 40, curve: tab([2300, 2200, 2000, 1750, 1600, 1350, 1150, 850, 600, 300, 0], 2.4), hose: false, volts: 240, kind: 'spin' },
  dia: { name: 'Diaphragm pump', W: 48, fixed: 228, outside: true, kind: 'dia', volts: 12 },        // 3.8 L a minute, 4 A at 12 V
  air: { name: 'Air lift', W: 5, fixed: 0, outside: true, kind: 'air', volts: 240 },               // 125 mm of water under a 774 mm lift: 14% deep, it needs 40% or more
  peri: { name: 'Peristaltic pump', W: 7, fixed: 15.6, outside: true, kind: 'peri', volts: 12 }     // 260 mL a minute
};
export const TIMERS = { always: ['Always on', 1, 0], q15: ['15 on, 45 off', .25, 45], h15: ['15 on, 15 off', .5, 15], t3: ['3 on, 12 off', .2, 12] };
const vel = (q, d) => q / (PI * d * d / 4), fr = (v, d) => .316 / Math.max(v * d / 1e-6, 1) ** .25;
export function need(Q, w, hose) {
  const b = hose ? .013 : .015, L = hose ? .1 : 0, h = .019, q = Q / 3.6e6, top = .231 + .64 + .028, v = vel(q, ID), vb = vel(q, b), vh = vel(q, h);
  return top - w + (fr(v, ID) * top / ID + 1.5) * v * v / 2 / g + 1.5 * vb * vb / 2 / g + fr(vh, h) * L / h * vh * vh / 2 / g;
}
function head(c, Q) { for (let i = 0; i < c.length - 1; i++) { const [q0, h0] = c[i], [q1, h1] = c[i + 1]; if (Q >= q0 && Q <= q1) return h0 + (h1 - h0) * (Q - q0) / (q1 - q0); } return 0; }
// ---- filters: metres of push lost = k Q^2 / (share still open)^2. life = days until 80% clogged, my guess for a tower full of roots
export const FILTERS = {
  none: { name: 'No filter', short: 'none', k: 0, pore: 3, life: 0, block: .3 },
  sponge: { name: 'Sponge on the pump', short: 'sponge', k: .05 / 1e6, pore: .5, life: 42, block: 0 },
  disc: { name: 'Disc filter in the pipe', short: 'disc', k: .42 / 1136 ** 2, pore: .13, life: 14, block: 0 },   // maker's chart: 0.6 psi at 5 gallons a minute
  can: { name: 'Canister filter', short: 'canister', k: 1.1 / 750 ** 2, pore: .05, life: 90, block: 0 }           // halves the 20 W pump at no height, as owners measure
};
export const clog = (f, days) => FILTERS[f].life ? Math.min(.92, .8 * days / FILTERS[f].life) : 0;
export const strain = (f, c) => FILTERS[f].k / (1 - c) ** 2;
export function flow(p, w = .125, k = 0) {
  if ('fixed' in p) return p.fixed;                                              // squeezes a set amount whatever the height
  let lo = 0, hi = p.curve[p.curve.length - 1][0]; for (let i = 0; i < 60; i++) { const Q = (lo + hi) / 2; head(p.curve, Q) > need(Q, w, p.hose) + k * Q * Q ? lo = Q : hi = Q; } return lo;
}
const area = n => n * PI * (HOLE / 2000) ** 2 * CD;
export const START = 4 * SIG / (1000 * g * HOLE / 1000) * 1000;                 // mm of water one hole needs before it drips
export const depth = (Q, n) => 1000 * (Q / 3.6e6 / area(n)) ** 2 / 2 / g;
export const qAt = (mm, n) => 3.6e6 * area(n) * Math.sqrt(2 * g * mm / 1000);
export function water({ pump, holes = 48, blocked = 0, w = .125, filter = 'none', clogged = 0, turn = 1, Q: forced }) {
  const p = PUMPS[pump], kf = strain(filter, clogged), Q = forced ?? flow(p, w, kf) * turn, open = Math.max(1, holes - blocked), d = depth(Q, open), k = g * Q / 3600, lift = .899 - w;
  const running = d >= START ? open : Math.min(open, Math.floor(Q / qAt(START, 1))), spill = d > RIM ? Q - qAt(RIM, open) : 0;
  const lifting = k * lift, moving = k * (need(Q, w, p.hose) + kf * Q * Q - lift);
  return { Q, open, running, depth: Q < 1 ? 0 : Math.max(Math.min(d, RIM), d < START ? START : 0), ideal: d, spill, dry: open - running, per: Q / 12, W: p.W, lifting, moving, heat: Math.max(0, p.W - lifting - moving), warms: p.outside ? 0 : p.W };
}
export const rate = (dli, tw) => Math.min(1.12, (Math.max(dli, .1) / 16) ** .47) * (1 - .011 * Math.max(0, tw - 24.5));
export const grow = (dli, tw, days, lv = 1) => A / (1 + Math.exp(-K * (rate(dli * lv, tw) * days - T0)));
export const LV = [.80, .93, 1.07, 1.20];                                     // light by level, bottom to top
export const drink = (dg, air) => dg * 8 * (1 + .115 * Math.max(0, air - 22)); // mL a plant a day
export const dryMinutes = (gm, air) => (8 + .12 * gm) / (drink(Math.max(.3, K * gm * (1 - gm / A)), air) / 14 * 2.2) * 60;
export function heatDay(W, duty, mean, swing = 4, L = 14) {
  let T = mean; const C = L * 4186, out = [];
  for (let i = 0; i < 5 * 1440; i++) { const a = mean + swing * Math.sin(2 * PI * (i / 1440 - .375)); T += 60 / C * (UA * (a - T) + W * duty); if (i >= 4 * 1440 && i % 20 === 0) out.push([a, T]); }
  return out;
}
// ---- crops. Leafy ones follow a curve A/(1+exp(-K(t-T0))) through published weights; strawberries fruit at a daily rate.
export const CROPS = {
  lettuce: { name: 'Lettuce', A, K, T0, ready: 150, move: 14, last: 70, cap: 1.12, warm: [24.5, .011], cold: 16, ec: '1.2 to 1.8', ph: '5.8 to 6.2', like: '17 to 25 C' },
  spinach: { name: 'Spinach', A: 135, K: .19, T0: 27.1, ready: 70, move: 14, last: 70, cap: 1.12, warm: [24, .05], crash: 28, cold: 14, ec: '1.8 to 2.3', ph: '5.8 to 6.5', like: '18 to 24 C', each: 3 },
  cabbage: { name: 'Cabbage', A: 380, K: .15, T0: 34.2, ready: 250, move: 14, last: 90, cap: 1.12, warm: [26, .02], cold: 14, ec: '2.5 to 3.0', ph: '6.5 to 7.0', like: '15 to 26 C' },
  kale: { name: 'Kale', A: 420, K: .17, T0: 26.3, ready: 200, move: 21, last: 90, cap: 1.12, warm: [24, .02], cold: 12, ec: '1.8 to 2.3', ph: '5.8 to 6.5', like: '15 to 24 C' },
  basil: { name: 'Basil', A: 160, K: .13, T0: 32.4, ready: 55, move: 14, last: 84, cap: 1.25, warm: [30, .03], cold: 21, ec: '1.0 to 1.6', ph: '5.5 to 6.0', like: '21 to 30 C' },
  strawberry: { name: 'Strawberries', fruit: true, A: 95, K: .06, T0: 30, move: 0, last: 180, bloom: 45, first: 75, R: 1.7, cap: 1.12, warm: [22, .03], cold: 10, ec: '1.8 to 2.2', ph: '6.0', like: '15 to 24 C' }
};
export const RINSE = { 7: 'Every week', 14: 'Every 2 weeks', 28: 'Every 4 weeks', 999: 'Never' };
export const temper = (c, tw) => Math.max(.05, 1 - c.warm[1] * Math.max(0, tw - c.warm[0]) - .03 * Math.max(0, c.cold - tw)) * (c.crash && tw > c.crash ? .4 : 1);
export const lightRate = (c, dli) => Math.min(c.cap, (Math.max(dli, .1) / 16) ** .47);
export const PLANTS = []; for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) PLANTS.push({ lv: i, group: (1 + i + 2 * k) % 6 });
// the shower runs from one side when it is short of water, so whole groups of holes go dry. Dry side grows at 30% (my guess); half a group of holes is plenty
export const wetness = (running, holes, group) => Math.min(1, 2 * Math.max(0, Math.min(1, (running - group * holes / 6) / (holes / 6))));
const wt = (c, tau) => c.A / (1 + Math.exp(-c.K * (tau - c.T0)));
export function season(o) {                                                       // one entry a day
  const c = CROPS[o.crop ?? 'lettuce'], holes = o.holes ?? 48, rinse = +(o.rinse ?? 14), filter = o.filter ?? 'none', P = PUMPS[o.pump], duty = TIMERS[o.timer][1], gap = TIMERS[o.timer][2];
  const tw = o.air + (P.outside ? 0 : P.W) * duty / UA, F = temper(c, tw), days = [], tau = PLANTS.map(() => 0), fruit = PLANTS.map(() => 0); let L = 17, tops = 0, ready = null, since = 0;
  for (let d = 0; d <= c.last; d++) {
    const t = d - c.move, rinsed = t > 0 && since >= rinse; if (rinsed) since = 0;
    const cl = clog(filter, since), blocked = Math.min(holes - 1, Math.floor(FILTERS[filter].block * since)), w = water({ pump: o.pump, holes, blocked, filter, clogged: cl, Q: o.Q }), wets = PLANTS.map(p => wetness(w.running, w.open, p.group));
    const g = tau.map(x => t < 0 ? .02 + 3.3 * (d / c.move) ** 3 : wt(c, x)), avg = g.reduce((a, b) => a + b) / 12, dry = dryMinutes(Math.min(150, Math.max(4, avg)), o.air + 4), rest = gap > dry ? Math.max(.45, Math.sqrt(dry / gap)) : 1; let dg = 0;
    if (t >= 0) PLANTS.forEach((p, i) => { const f = w.Q < 1 ? 0 : F * (.3 + .7 * wets[i]) * rest * (w.spill > 0 ? .97 : 1), lv = LV[p.lv]; tau[i] += lightRate(c, o.dli * lv) * f; dg += Math.max(0, wt(c, tau[i]) - g[i]); if (c.fruit && t >= c.first) { const r = c.R * Math.max(0, Math.min(o.dli * lv, 22) - 4) / 14 * f; fruit[i] += r; } });
    const use = t < 0 ? 0 : drink(dg + (c.fruit ? 12 * 9 * Math.min(1, avg / 60) : 0), o.air) / 1000 + .15; let top = 0;
    if (t >= 0) { L -= use; if (L < 11.5) { top = 17 - L; L = 17; tops++; } since++; }
    const berries = fruit.reduce((a, b) => a + b) / 12; if (ready === null && (c.fruit ? t >= c.first : avg >= c.ready)) ready = d;
    days.push({ d, t, g, avg, wets, berries, use, L, top, tops, Q: w.Q, running: w.running, open: w.open, blocked, clog: cl, rinsed, rest, dry, spill: w.spill });
  }
  const end = c.fruit ? c.last : ready ?? c.last, E = days[end];
  return { days, tw, ready, end, c, F, kg: (c.fruit ? E.berries : E.avg) * 12 / 1000, dryPlants: Math.max(...days.slice(0, end + 1).map(x => x.wets.filter(y => y < .5).length)) };
}
// harvest against flow: same crop, light and warmth, flow held steady, weighed on the day a well-watered tower is ready
export function yieldCurve(o, max = 1700, step = 50) { const full = season({ ...o, Q: 900, filter: 'none', rinse: 1 }), out = []; for (let Q = 0; Q <= max; Q += step) { const s = season({ ...o, Q, filter: 'none', rinse: 1 }), E = s.days[full.end]; out.push([Q, (full.c.fruit ? E.berries : E.avg) * 12 / 1000]); } return { pts: out, end: full.end }; }
export function tipping(L, plant) {                                            // same masses as src/tests_stability.py, 4 levels
  const n = 4, H = .16, z = .231, parts = [[1.45, .09], [L, .004 + L / 91.7 / 2], [1, .06], [.43, .21], [.35, z + n * H + .08], [.14, z + n * H + .17], [.12, z + n * H / 2]];
  for (let i = 0; i < n; i++) parts.push([.44 + .084 + .15 + 3 * plant, z + i * H + .1]);
  const M = parts.reduce((s, p) => s + p[0], 0), hc = parts.reduce((s, p) => s + p[0] * p[1], 0) / M;
  return { mass: M, deg: Math.atan(.154 / hc) * 180 / PI };
}
