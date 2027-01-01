// The tower in three.js. 1 unit = 100 mm, y up, sizes from src/parts.py and src/skin.py. No page code in here.
import * as THREE from 'three';
const { PI, sin, cos, tan, sqrt, abs, min, max, floor } = Math, D2R = PI / 180, V = (x, y, z) => new THREE.Vector3(x, y, z);
const Z0 = 2.31, H = 1.6, RV = .873, WALL = .017, POCKET = { r: 1.27, y: 1.13, rad: .45, foot: .66 }, CROWN = Z0 + 4 * H, SHOWER = CROWN - .09, WEDGE = 62 * D2R;
export const pocketTheta = (lv, k) => (60 + 60 * lv + 120 * k) * D2R;
export const HOLES = []; for (let a = 0; a < 360; a += 60) [-19.25, -13.75, -8.25, -2.75, 2.75, 8.25, 13.75, 19.25].forEach((o, i) => HOLES.push({ t: (a + o) * D2R, r: i % 2 ? .695 : .635, i }));
const ORDER = [0, 5, 2, 7, 3, 1, 6, 4];                                            // which hole of each group of eight to keep first
export const openHoles = n => { const per = n / 6; return HOLES.filter(h => ORDER.indexOf(h.i) < per); };
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(7);

export function createTower() {
  const root = new THREE.Group(), tower = new THREE.Group(); root.add(tower);
  const base = [new THREE.Plane(V(cos(WEDGE), 0, -sin(WEDGE)), 0), new THREE.Plane(V(-cos(WEDGE), 0, -sin(WEDGE)), 0)], clip = base.map(p => p.clone());
  const shells = [], mk = (o, cut = true) => { const m = new THREE.MeshStandardMaterial({ roughness: .62, metalness: 0, side: THREE.DoubleSide, ...o }); if (cut) { m.clippingPlanes = clip; m.clipIntersection = true; m.clipShadows = true; } return m; };
  const white = mk({ color: 0xf6f5ef, vertexColors: true }), plain = mk({ color: 0xf1f0ea }), inner = mk({ color: 0xcfd6d0 }), basketM = mk({ color: 0xe3e6dd }, false), dark = mk({ color: 0x23302b, roughness: .45 }, false), pvc = mk({ color: 0xaeb9b8, roughness: .4 }, false);
  shells.push(white, plain, inner);
  const add = (g, m, p = tower, o = {}) => { const x = new THREE.Mesh(g, m); x.castShadow = o.cast !== false; x.receiveShadow = true; Object.assign(x, { name: o.name || '' }); if (o.y) x.position.y = o.y; p.add(x); return x; };
  const lathe = (pts, n = 96) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n);
  const parts = {}; for (const n of ['tank', 'lid', 't0', 't1', 't2', 't3', 'crown', 'shower', 'cap']) { parts[n] = new THREE.Group(); tower.add(parts[n]); }

  // ---- ribbed skin, one level: a surface r(angle, height) with the ribs parting round three pockets
  const wrap = a => abs(((a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI);
  function skin(pockets, h = H) {
    const nt = 432, nz = 44, pos = [], col = [], idx = [], P = pockets ? [0, 1, 2].map(k => (60 + 120 * k) * D2R) : [];
    const inside = (x, y, z) => P.reduce((m, a) => { const lx = x * sin(a) + z * cos(a), ly = x * cos(a) - z * sin(a), px = lx - POCKET.r, py = y - POCKET.y, u = (-px + py) * Math.SQRT1_2; return lx < .2 ? m : min(m, sqrt(u * u + ly * ly)); }, 9);
    for (const layer of [0, 1]) for (let j = 0; j <= nz; j++) for (let i = 0; i < nt; i++) {
      const t = i / nt * 2 * PI, y = j / nz * h, z = y / H, c = .5 - .5 * cos(2 * PI * z), ph = 60 * D2R * (z - .72 / 2 / PI * sin(2 * PI * z)); let r = RV + .027 * c;
      const d = inside(r * sin(t), y, r * cos(t)), f = min(max((d - .465) / .1, 0), 1), fade = f * f * (3 - 2 * f), rib = .5 + .5 * cos(72 * (t + ph));
      r += layer ? -.045 : .03 * rib * fade; pos.push(r * sin(t), y, r * cos(t)); const s = layer ? .78 : .86 + .14 * (fade ? rib : 1); col.push(s, s, s);
    }
    const n1 = nt * (nz + 1), cut = k => pockets && inside(pos[3 * k], pos[3 * k + 1], pos[3 * k + 2]) < .435;
    for (const layer of [0, 1]) for (let j = 0; j < nz; j++) for (let i = 0; i < nt; i++) { const a = layer * n1 + j * nt + i, b = layer * n1 + j * nt + (i + 1) % nt, c = a + nt, d = b + nt; if (cut(a) && cut(b) && cut(c) && cut(d)) continue; layer ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c); }
    for (const j of [0, nz]) for (let i = 0; i < nt; i++) { const a = j * nt + i, b = j * nt + (i + 1) % nt; idx.push(a, a + n1, b, b, a + n1, b + n1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  }
  function pocketTube() {                                                          // tilted cup; the part inside the column is left out
    const g = lathe([[.42, -1.05], [.425, -.12], [.436, -.02], [.45, 0], [.462, -.02], [.462, -1.2]], 64), p = g.attributes.position, m = new THREE.Matrix4().makeRotationX(PI / 4), v = V();
    m.setPosition(0, POCKET.y, POCKET.r); g.applyMatrix4(m); const I = g.index.array, keep = []; for (let k = 0; k < I.length; k += 3) { let out = false; for (let q = 0; q < 3; q++) { v.fromBufferAttribute(p, I[k + q]); if (sqrt(v.x * v.x + v.z * v.z) > RV - .01 && v.z > 0) out = true; } if (out) keep.push(I[k], I[k + 1], I[k + 2]); }
    g.setIndex(keep); const c = new Float32Array(p.count * 3).fill(.97); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.computeVertexNormals(); return g;
  }
  const gSkin = skin(true), gTube = pocketTube(), pick = [];
  for (let i = 0; i < 4; i++) { const g = parts['t' + i]; g.userData.y = Z0 + i * H; add(gSkin, white, g).rotation.y = pocketTheta(i, 0) - 60 * D2R; for (let k = 0; k < 3; k++) add(gTube, white, g).rotation.y = pocketTheta(i, k); }
  parts.crown.userData.y = CROWN; add(skin(false), white, parts.crown);
  parts.cap.userData.y = CROWN + H; add(lathe([[0, .12], [.9, .12], [.915, .1], [.915, .02], [.8, -.1], [.8, -.2], [.77, -.2], [.77, 0], [0, .06]]), plain, parts.cap);
  // ---- cut edges, so the thin wall reads as solid where it is opened
  const edgeM = new THREE.MeshBasicMaterial({ color: 0xc2255c }), edges = [];
  for (let i = 0; i < 5; i++) for (const s of [-1, 1]) { const g = i < 4 ? parts['t' + i] : parts.crown, m = add(new THREE.BoxGeometry(.01, H, .05), edgeM, g, { cast: false }); m.position.set(sin(s * WEDGE) * (RV - .005), H / 2, cos(s * WEDGE) * (RV - .005)); m.rotation.y = s * WEDGE; edges.push(m); if (i < 4 && i % 2 === 0) { m.scale.y = .42; m.position.y = .32; const n = m.clone(); n.scale.y = .1; n.position.y = 1.52; g.add(n); edges.push(n); } }
  // ---- tank and lid
  const sq = (L, R) => { const s = new THREE.Shape(), a = L / 2, r = R; s.moveTo(-a + r, -a); s.lineTo(a - r, -a); s.absarc(a - r, -a + r, r, -PI / 2, 0); s.lineTo(a, a - r); s.absarc(a - r, a - r, r, 0, PI / 2); s.lineTo(-a + r, a); s.absarc(-a + r, a - r, r, PI / 2, PI); s.lineTo(-a, -a + r); s.absarc(-a + r, -a + r, r, PI, 1.5 * PI); return s; };
  const slab = (s, h, y) => { const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 10 }); g.rotateX(-PI / 2); g.translate(0, y, 0); return g; }, ring = (s, i) => { s.holes.push(i); return s; };
  parts.tank.userData.y = 0; parts.lid.userData.y = 0; const TY = PI / 12 * 0;
  add(slab(ring(sq(3.08, .18), sq(3.03, .155)), 2.23, .03), plain, parts.tank).rotation.y = TY; add(slab(sq(3.08, .18), .031, 0), plain, parts.tank).rotation.y = TY;
  const hole = new THREE.Path(); hole.absarc(0, 0, .81, 0, 2 * PI, true); const lidS = sq(3.08, .18); lidS.holes.push(hole); add(slab(lidS, .05, 2.26), plain, parts.lid).rotation.y = TY; add(lathe([[.81, 2.31], [.81, 2.05], [.876, 2.05], [.876, 2.26]]), inner, parts.lid);
  for (const [x, z] of [[1.26, -1.26], [-1.26, -1.26], [-1.26, 1.26]]) add(new THREE.CylinderGeometry(.045, .045, .02, 20), dark, parts.lid, { y: 2.315 }).position.set(x, 2.315, z);
  // ---- shower with 48 holes, jet cap
  parts.shower.userData.y = SHOWER; const showerG = new THREE.Group(); parts.shower.add(showerG);
  add(lathe([[.136, .37], [.136, .0], [.745, .0], [.745, .34], [.728, .34], [.728, .024], [.56, .024], [.136, .05]]), inner, showerG);
  const holeM = new THREE.MeshBasicMaterial({ color: 0x10302a }), holeMesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(.024, .024, .004, 12), holeM, 48), mt = new THREE.Matrix4(); HOLES.forEach((h, i) => { mt.makeTranslation(h.r * sin(h.t), .027, h.r * cos(h.t)); holeMesh.setMatrixAt(i, mt); }); showerG.add(holeMesh);
  add(lathe([[0, .5], [.194, .5], [.204, .49], [.204, .22], [.186, .22], [.186, .48], [0, .48]], 48), mk({ color: 0xe9ebe4 }), showerG);
  // ---- pump, pipe, cable
  const pump = new THREE.Group(); tower.add(pump); const body = add(new THREE.BoxGeometry(1.3, 1.02, .9, 1, 1, 1), dark, pump, { y: .56 }); for (let i = 0; i < 9; i++) add(new THREE.BoxGeometry(.05, .74, .02), pvc, pump).position.set(-.52 + i * .13, .54, .455); add(new THREE.CylinderGeometry(.15, .17, .14, 24), dark, pump, { y: 1.13 });
  const heatM = new THREE.MeshBasicMaterial({ color: 0xff5a6e, transparent: true, opacity: 0, depthWrite: false }), glow = add(new THREE.BoxGeometry(1.36, 1.08, .96), heatM, pump, { y: .56, cast: false });
  const foam = new THREE.Mesh(new THREE.BoxGeometry(1.62, 1.2, 1.22, 14, 10, 10), new THREE.MeshStandardMaterial({ color: 0xff9a1f, roughness: 1 })); { const P = foam.geometry.attributes.position; for (let i = 0; i < P.count; i++) { const k = 1 + .025 * sin(P.getX(i) * 31 + P.getY(i) * 47) * cos(P.getZ(i) * 39); P.setXYZ(i, P.getX(i) * k, P.getY(i) * k, P.getZ(i) * k); } foam.geometry.computeVertexNormals(); } foam.position.y = .64; foam.castShadow = true; tower.add(foam);
  const discs = new THREE.Group(); { const red = new THREE.MeshStandardMaterial({ color: 0xc7332f, roughness: .5 }); for (let i = 0; i < 9; i++) add(new THREE.CylinderGeometry(.3, .3, .045, 28), red, discs).position.y = 1.62 + i * .062; add(new THREE.CylinderGeometry(.35, .35, .07, 28), dark, discs, { y: 1.55 }); add(new THREE.CylinderGeometry(.35, .35, .07, 28), dark, discs, { y: 2.19 }); } tower.add(discs);
  const box = new THREE.Group(), pmp = new THREE.Group(); tower.add(box, pmp); add(new THREE.CylinderGeometry(.62, .62, 1.9, 36), dark, box, { y: .97 }); add(new THREE.CylinderGeometry(.68, .68, .24, 36), pvc, box, { y: 1.98 }); box.position.set(2.75, 0, .3);
  add(new THREE.BoxGeometry(1.1, .7, .7), dark, pmp, { y: .37 }); add(new THREE.CylinderGeometry(.26, .26, .9, 24).rotateZ(PI / 2), pvc, pmp).position.set(-.05, .98, 0); pmp.position.set(-2.75, 0, .35);
  const hose = (pts, m, g) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V(...p))), 40, .07, 10), m, g); hose([[-.3, 2, .1], [-.7, 2.7, .1], [-1.5, 2.6, 0], [-2, 1.9, 0], [-2.75, 1.25, 0]], pvc, box); hose([[.3, 2, -.1], [-.2, 2.95, -.4], [-1.5, 2.75, -.5], [-2.6, 1.5, -.35], [-2.75, 1.2, -.3]], pvc, box); hose([[.3, 1, 0], [.9, 2.4, 0], [1.5, 2.65, 0], [2.3, 1.9, -.1], [2.75, 1.2, -.3]], pvc, pmp); hose([[.3, .5, .2], [.8, 1.6, .5], [1.2, 2.5, .6], [1.7, 1.8, .5], [2, .3, .3]], pvc, pmp);
  const stone = add(new THREE.CylinderGeometry(.14, .14, .3, 16), pvc, tower, { y: .25 });
  const pipeTop = SHOWER + .36, pipeM = new THREE.MeshStandardMaterial({ color: 0xdbe6e4, roughness: .15, transparent: true, opacity: .32, side: THREE.DoubleSide, depthWrite: false }); add(new THREE.CylinderGeometry(.107, .107, pipeTop - 1.2, 28, 1, true), pipeM, tower, { cast: false }).position.y = (pipeTop + 1.2) / 2;
  const cable = new THREE.CatmullRomCurve3([V(-.4, .9, -.45), V(-.62, 1.6, -1.0), V(-.7, 2.33, -1.5), V(-.72, 2.2, -1.72), V(-.9, .6, -2.0), V(-1.4, .05, -2.5), V(-3.2, .04, -2.9)]); add(new THREE.TubeGeometry(cable, 60, .035, 8), dark, tower);
  // ---- water you can see
  const wMat = (o, op) => new THREE.MeshStandardMaterial({ color: 0x1f9bff, emissive: 0x0b4f9c, emissiveIntensity: .35, roughness: .12, transparent: true, opacity: op, depthWrite: false, side: THREE.DoubleSide, ...o });
  const pool = new THREE.Mesh(new THREE.BoxGeometry(2.93, 1, 2.93, 10, 1, 10), wMat({}, .36)); pool.renderOrder = 2; tower.add(pool); const poolBase = pool.geometry.attributes.position.array.slice();
  const puddle = new THREE.Mesh(new THREE.CircleGeometry(1, 48).rotateX(-PI / 2), wMat({}, .6)); puddle.position.set(4.4, .015, .4); puddle.renderOrder = 1; root.add(puddle);
  const column = new THREE.Mesh(new THREE.CylinderGeometry(.084, .084, 1, 20), wMat({}, .85)); tower.add(column);
  const dish = new THREE.Mesh(new THREE.RingGeometry(.14, .726, 64, 1), wMat({ clippingPlanes: null }, .72)); dish.rotation.x = -PI / 2; showerG.add(dish);
  const dropG = new THREE.CapsuleGeometry(.5, 1, 2, 6), dropM = new THREE.MeshStandardMaterial({ color: 0x3fb2ff, emissive: 0x0d5fb8, emissiveIntensity: .5, roughness: .1 }), ND = 1800, drops = new THREE.InstancedMesh(dropG, dropM, ND); drops.frustumCulled = false; tower.add(drops);
  const DR = Array.from({ length: ND }, () => ({ on: false })); const NP = 90, rise = new THREE.InstancedMesh(new THREE.SphereGeometry(.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xd9f1ff }), NP); rise.frustumCulled = false; tower.add(rise); const RI = Array.from({ length: NP }, (_, i) => ({ s: i / NP, a: rnd() * 6.28, r: sqrt(rnd()) * .06 }));
  const ringsM = new THREE.MeshBasicMaterial({ color: 0xe6f7ff, transparent: true, opacity: .5, side: THREE.DoubleSide, depthWrite: false }), rings = new THREE.InstancedMesh(new THREE.RingGeometry(.8, 1, 24).rotateX(-PI / 2), ringsM, 40); rings.frustumCulled = false; tower.add(rings); const RG = Array.from({ length: 40 }, () => ({ t: 9, x: 0, z: 0 })); let rgi = 0;

  // ---- plants
  // one leaf blade per crop: w = half width along the leaf, ruffle = wavy edge, cup = how far it curls up, stalk = bare stem share
  function blade({ w, ruffle = .05, cup = .3, stalk = 0, notch = 0, nu = 12, nv = 18, turn = 0, tip = V(0, 0, 0), size = 1 }) {
    const p = [], c = [], id = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const v = j / nv, u = i / nu * 2 - 1, b = max(0, (v - stalk) / (1 - stalk)), hw = v < stalk ? .025 : max(.02, w(b) * (1 - notch * (.5 + .5 * cos(b * 62)))), e = u * u * b;
      let x = u * hw, y = v * (1 - .2 * e), z = cup * v * v + .16 * u * u * (1 - .5 * v) * (v < stalk ? 0 : 1) + (e * ruffle * 1.4 + ruffle * .6 * v * v * v) * sin(v * 13 + u * 5) * (v < stalk ? 0 : 1);
      const ct = cos(turn), sn = sin(turn), X = (x * ct + y * sn) * size, Y = (y * ct - x * sn) * size; p.push(X + tip.x, Y + tip.y, z * size + tip.z); const mid = abs(u) < .13, k = mid ? 1.25 : .78 + .34 * v + .08 * sin(v * 26); c.push(k, k, k * (mid ? 1.1 : .95));
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; id.push(a, a + 1, a + nu + 1, a + 1, a + nu + 2, a + nu + 1); } return { p, c, id };
  }
  const weld = L => { const g = new THREE.BufferGeometry(), p = [], c = [], id = []; for (const l of L) { const o = p.length / 3; p.push(...l.p); c.push(...l.c); id.push(...l.id.map(x => x + o)); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setIndex(id); g.computeVertexNormals(); return g; };
  const oval = (a, pow = .6, skew = 1) => b => a * Math.pow(max(sin(PI * Math.pow(min(b * .93 + .03, 1), skew)), 0), pow);
  const LOOK = {                                                                  // colours, leaf count, spread, size against weight
    lettuce: { g: weld([blade({ w: b => oval(.5, .6, 1.25)(b) * (.35 + .65 * b) + .05, ruffle: .05 })]), a: 0x5cae2f, b: 0x2f7f35, red: 0x9b2f4b, n: 26, size: 1, spread: 1 },
    spinach: { g: weld([blade({ w: oval(.27, .8, .85), ruffle: .015, cup: .22, stalk: .38 })]), a: 0x2c7d2e, b: 0x1c5e2a, n: 18, size: 1.12, spread: .9 },
    cabbage: { g: weld([blade({ w: oval(.56, .5, 1.05), ruffle: .03, cup: .55, stalk: .06 })]), a: 0x9ccc62, b: 0x5f9f4a, n: 24, size: .86, spread: .78, ball: 1 },
    kale: { g: weld([blade({ w: oval(.24, .7, 1), ruffle: .12, cup: .2, stalk: .25, notch: .3, nu: 10, nv: 26 })]), a: 0x3d7f5c, b: 0x2a5f49, n: 18, size: 1.05, spread: .95 },
    basil: { g: weld([blade({ w: oval(.2, .7, .9), ruffle: .01, cup: .16, stalk: .5 }), blade({ w: oval(.2, .75, .9), ruffle: .01, cup: .2, stalk: .1, size: .46, turn: 1.1, tip: V(0, .3, .03) }), blade({ w: oval(.2, .75, .9), ruffle: .01, cup: .2, stalk: .1, size: .46, turn: -1.1, tip: V(0, .36, .03) })]), a: 0x4fa83a, b: 0x3a8c33, n: 15, size: 1.1, spread: .55 },
    strawberry: { g: weld([blade({ w: oval(.3, .6, .9), ruffle: .02, cup: .2, stalk: .55, notch: .12, nu: 8, nv: 24 }), blade({ w: oval(.36, .6, .9), ruffle: .02, cup: .12, notch: .12, nu: 6, nv: 20, size: .42, turn: 1.25, tip: V(0, .53, .05) }), blade({ w: oval(.36, .6, .9), ruffle: .02, cup: .12, notch: .12, nu: 6, nv: 20, size: .42, turn: -1.25, tip: V(0, .53, .05) })]), a: 0x3f9a3a, b: 0x2b7431, n: 13, size: 1.05, spread: 1.1 }
  };
  const NL = 26, leafM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide }), leaves = new THREE.InstancedMesh(LOOK.lettuce.g, leafM, 12 * NL); leaves.castShadow = true; leaves.receiveShadow = true; leaves.frustumCulled = false; tower.add(leaves);
  // strawberries: fruit on drooping stalks, and flowers before them
  const NB = 6, berryG = new THREE.LatheGeometry([[0, -.17], [.05, -.15], [.105, -.06], [.115, .02], [.08, .08], [0, .095]].map(q => new THREE.Vector2(...q)), 14), berries = new THREE.InstancedMesh(berryG, new THREE.MeshStandardMaterial({ roughness: .35 }), 12 * NB); berries.castShadow = true; berries.frustumCulled = false; tower.add(berries);
  const petals = (() => { const L = []; for (let i = 0; i < 5; i++) { const g = new THREE.CircleGeometry(.06, 10); g.translate(0, .07, 0); g.rotateZ(i * 1.2566); L.push(g); } const p = [], id = []; for (const g of L) { const o = p.length / 3; p.push(...g.attributes.position.array); id.push(...[...g.index.array].map(x => x + o)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(id); g.computeVertexNormals(); return g; })();
  const flowers = new THREE.InstancedMesh(petals, new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: .6 }), 12 * NB), hearts = new THREE.InstancedMesh(new THREE.SphereGeometry(.035, 8, 6), new THREE.MeshStandardMaterial({ color: 0xf6c21c }), 12 * NB), stalks = new THREE.InstancedMesh(new THREE.CylinderGeometry(.012, .012, 1, 5), new THREE.MeshStandardMaterial({ color: 0x5b9a3f }), 12 * NB); for (const m of [flowers, hearts, stalks]) { m.frustumCulled = false; tower.add(m); }
  const strand = s => { const pts = []; let x = 0, z = 0; for (let i = 0; i <= 7; i++) { pts.push(V(x, -i / 7, z)); x += .035 * sin(i * 1.9 + s * 2.1); z += .035 * cos(i * 1.4 + s * 3.3); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, .0085, 4); };
  const NR = 7, rootM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .7 }), roots = [0, 1, 2].map(s => { const m = new THREE.InstancedMesh(strand(s), rootM, 12 * NR); m.frustumCulled = false; m.castShadow = true; tower.add(m); return m; });
  // basket: lip, six posts, two hoops
  const bGroup = []; { const tor = (r, t, y) => { const g = new THREE.TorusGeometry(r, t, 6, 36); g.rotateX(PI / 2); g.translate(0, y, 0); return g; }; const list = [tor(.405, .022, -.01), tor(.31, .012, -.2), tor(.265, .014, -.65)]; for (let i = 0; i < 12; i++) { const g = new THREE.BoxGeometry(.05, .6, .012); g.translate(0, -.36, .3); g.rotateX(0); g.rotateY(i * PI / 6); list.push(g); } list.push(new THREE.CylinderGeometry(.25, .25, .012, 24).translate(0, -.655, 0)); for (const g of list) { const m = new THREE.InstancedMesh(g, basketM, 12); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; tower.add(m); bGroup.push(m); } }
  const plugs = new THREE.InstancedMesh(new THREE.CylinderGeometry(.2, .17, .34, 16), new THREE.MeshStandardMaterial({ color: 0x8b6b4c, roughness: 1 }), 12); plugs.castShadow = true; plugs.frustumCulled = false; tower.add(plugs);
  const tray = new THREE.Group(); root.add(tray); add(new THREE.BoxGeometry(2.3, .22, 1.7), new THREE.MeshStandardMaterial({ color: 0x23302b, roughness: .6 }), tray).position.y = .11; tray.position.set(3.3, 0, 1.5); tray.rotation.y = -.35;
  const crate = new THREE.Group(); root.add(crate); { const w = new THREE.MeshStandardMaterial({ color: 0xc98a4b, roughness: .85 }), b = (x, y, z, X, Y, Z) => add(new THREE.BoxGeometry(X, Y, Z), w, crate).position.set(x, y, z); b(0, .06, 0, 3, .08, 2.3); for (const y of [.26, .56]) for (const k of [-1, 1]) { b(0, y, k * 1.13, 3, .22, .06); b(k * 1.48, y, 0, .06, .22, 2.3); } for (const k of [-1, 1]) for (const j of [-1, 1]) b(k * 1.42, .4, j * 1.07, .12, .72, .12); } crate.position.set(4.1, 0, .9); crate.rotation.y = -.3; crate.visible = false;
  const PL = []; for (let i = 0; i < 4; i++) for (let k = 0; k < 3; k++) { const n = PL.length, a = pocketTheta(i, k); PL.push({ lv: i, a, group: (1 + i + 2 * k) % 6, dir: V(sin(a), 1, cos(a)).normalize(), mouth: V(POCKET.r * sin(a), Z0 + i * H + POCKET.y, POCKET.r * cos(a)), tray: V((n % 4 - 1.5) * .5, .36, (floor(n / 4) - 1) * .48), red: (i + k) % 3 === 1, seed: rnd() * 6.28 }); }

  const S = { cut: 0, cutT: 1, xray: 0, xrayT: 0, ex: 0, exT: 0, on: true, Q: 824, open: openHoles(48), depth: 9.8, spill: 0, litres: 14, lean: 0, leanT: 0, wet: 1, wilt: 0, wiltT: 0, grams: Array(12).fill(80), thirst: Array(12).fill(0), crop: 'lettuce', bloom: 0, fruit: 0, cap: 1, filter: 'sponge', pumpKind: 'spin', clog: 0, place: 1, placeT: 1, picked: 0, pickedT: 0, heat: .2, slow: .16, flowLevel: 1, blocked: new Set() };
  const q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), e = new THREE.Euler(), up = V(0, 1, 0), m4 = new THREE.Matrix4(), sc = V(), pv = V(), tmp = V(), col = new THREE.Color(), cb = new THREE.Color(), DRY = new THREE.Color(0xa8944e);
  const off = n => ({ tank: 0, lid: .35, t0: .9, t1: 1.45, t2: 2, t3: 2.55, shower: 3.6, crown: 4.3, cap: 4.9 })[n] * S.ex;
  let plantKey = '';
  function plants(force) {
    const key = [S.crop, S.bloom.toFixed(2), S.fruit.toFixed(2), S.thirst.map(x => x.toFixed(1)), S.grams.map(x => x.toFixed(1)), S.place.toFixed(3), S.ex.toFixed(3), S.wilt.toFixed(3), S.picked.toFixed(3), S.wet.toFixed(2)].join(); if (key === plantKey && !force) return; plantKey = key;
    root.updateMatrixWorld(true); const inv = tower.matrixWorld.clone().invert(), cm = inv.clone().multiply(crate.matrixWorld), tm = inv.multiply(tray.matrixWorld);
    const K = LOOK[S.crop]; if (leaves.geometry !== K.g) leaves.geometry = K.g;
    PL.forEach((p, n) => {
      const g = S.grams[n], wl = max(S.wilt, S.thirst[n] * .55), d = min(.33 * Math.cbrt(g) * 1.05 * K.size, 2.3), L = d * .58, pl = Math.min(1, Math.max(0, S.place * 1.6 - n * .05)), ez = pl * pl * (3 - 2 * pl);
      const slot = p.mouth.clone().addScaledVector(V(0, 1, 0), off('t' + p.lv)).addScaledVector(p.dir, S.ex * .8), tr = p.tray.clone().applyMatrix4(tm), at = tr.clone().lerp(slot, ez); at.y += sin(PI * ez) * 1.6 * (1 - ez * .3); const ax = V(0, 1, 0).lerp(p.dir, ez).normalize(), leafAx = ax.clone().lerp(up, .45 * ez * min(1, g / 60)).normalize();
      q.setFromUnitVectors(up, ax); const b = ez > .02 ? 1 : .001; m4.compose(at.clone(), q, sc.set(b, b, b)); bGroup.forEach(m => m.setMatrixAt(n, m4)); const ps = max(.001, 1 - S.picked); m4.compose(at.clone().addScaledVector(ax, -.17), q, sc.set(ps, ps, ps)); plugs.setMatrixAt(n, m4);
      q.setFromUnitVectors(up, leafAx); const nl = min(K.n, 2 + floor((K.n - 2) * Math.pow(min(g / 150, 1), .42))), pk = Math.min(1, Math.max(0, S.picked * 1.5 - n * .045)), pe = pk * pk * (3 - 2 * pk), fade = 1 - .3 * pe; tmp.set(((n % 4) - 1.5) * .66, .42 + (n > 7 ? .1 : 0), (floor(n / 4) - 1) * .66).applyMatrix4(cm); const home = V().copy(at).lerp(tmp, pe); home.y += sin(PI * pe) * 1.5; q.slerp(q2.identity(), pe);
      for (let j = 0; j < NL; j++) { const f = nl > 1 ? j / (nl - 1) : 0, on = j < nl, age = 1 - f, pitch = (K.ball && age < .55 ? .1 + .25 * age : .12 + 1.0 * K.spread * Math.pow(age, .9)) * (g < 3 ? .75 : 1) + wl * (.5 + .5 * age) * .95, s = on ? L * (.5 + .5 * Math.pow(age, .5)) * (j > nl - 3 ? .75 : 1) * max(fade, .001) : .0001; e.set(pitch, j * 2.39996 + p.seed, 0, 'YXZ'); q2.setFromEuler(e); m4.compose(home, q2.premultiply(q), sc.set(s * (1 - .25 * wl), s, s)); leaves.setMatrixAt(n * NL + j, m4); const red = K.red && p.red; col.set(red ? K.red : j % 3 ? K.a : K.b); cb.set(red ? K.b : K.a); col.lerp(cb, red ? .25 * f + (g < 4 ? .7 : 0) : f * .5).lerp(DRY, wl * .6); leaves.setColorAt(n * NL + j, col); }
      const foot = at.clone().addScaledVector(ax, -.6), rl = min(.05 + .24 * Math.cbrt(g), 1.45) * (S.picked > .98 ? .001 : 1) * (ez < .5 ? .001 : 1); col.set(0xf4ead2).lerp(cb.set(0x8fd0ff), S.wet * .55 * (1 - S.thirst[n])).lerp(cb.set(0xb08a50), wl * .7);
      roots.forEach((m, s) => { for (let j = 0; j < NR; j++) { const a = (j / NR + s / 21) * 6.283 * 2 + p.seed, r = .19 * sqrt((j + .6) / NR); tmp.copy(foot).add(V(r * sin(a), 0, r * cos(a))); const inn = Math.hypot(tmp.x, tmp.z), lim = .72; if (ez > .9 && S.ex < .05 && inn > lim) { tmp.x *= lim / inn; tmp.z *= lim / inn; } e.set(0, a * 2, 0); const th = ez < .5 ? .001 : 1 + .6 * rl; m4.compose(tmp, q2.setFromEuler(e), sc.set(th, rl * (.6 + .4 * ((j * 37 + s * 11) % 10) / 10), th)); m.setMatrixAt(n * NR + j, m4); m.setColorAt(n * NR + j, col); } });
      for (let j = 0; j < NB; j++) {                                              // out over the pocket's lip, then hanging
        const id = n * NB + j, sp = (j / (NB - 1) - .5) * 1.5, out = L * .75 + .16 + (j % 2) * .1, show = K === LOOK.strawberry && ez > .9 && S.picked < .5, ripe = min(1, max(0, S.fruit * 1.25 - j * .1)), bl = min(1, max(0, S.bloom * 1.5 - j * .1)) * (ripe > .15 ? 0 : 1), k = 1 - .5 * S.thirst[n], ox = sin(p.a + sp * .55), oz = cos(p.a + sp * .55);
        tmp.copy(at).add(V(ox * out, .1 - ripe * (.32 + (j % 3) * .12), oz * out)); const s = show ? ripe * k * (1 + .25 * (j % 2)) : 0; m4.compose(tmp, q2.identity(), sc.set(max(s, .0001), max(s, .0001), max(s, .0001))); berries.setMatrixAt(id, m4); berries.setColorAt(id, col.set(0xd8e2a0).lerp(cb.set(0xd3122e), min(1, max(0, ripe * 1.6 - .5))));
        const f = show ? bl : 0; q2.setFromUnitVectors(V(0, 0, 1), pv.set(ox, .35, oz).normalize()); m4.compose(tmp, q2, sc.set(max(f, .0001) * 1.2, max(f, .0001) * 1.2, max(f, .0001))); flowers.setMatrixAt(id, m4); m4.makeScale(max(f, .0001), max(f, .0001), max(f, .0001)); m4.setPosition(tmp.x + ox * .012, tmp.y + .004, tmp.z + oz * .012); hearts.setMatrixAt(id, m4);
        const ln = tmp.distanceTo(at), st = max(s, f) > .02 ? 1 : .0001; q2.setFromUnitVectors(up, pv.copy(tmp).sub(at).normalize()); m4.compose(pv.copy(tmp).add(at).multiplyScalar(.5), q2, sc.set(st, st * ln, st)); stalks.setMatrixAt(id, m4);
      }
    });
    for (const m of [leaves, plugs, ...roots, ...bGroup, berries, flowers, hearts, stalks]) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
  }
  // ---- falling water: real gravity, slowed for the eye by S.slow
  const rootZone = PL.map(p => ({ a: p.a, y: Z0 + p.lv * H + POCKET.y - POCKET.foot * .75, lv: p.lv, n: PL.indexOf(p) }));
  function spawn(d, spill) { const h = S.open[floor(Math.random() * S.open.length)]; if (!h && !spill) return; d.on = true; d.fall = 1; d.v = 1; if (spill) { const t = Math.random() * 6.283; d.x = .775 * sin(t); d.z = .775 * cos(t); d.y = SHOWER + .3; d.t = t; d.wall = 1; } else { d.x = h.r * sin(h.t); d.z = h.r * cos(h.t); d.y = SHOWER - .02 - Math.random() * .1; d.t = h.t; d.wall = 0; } d.lx = d.x; d.lz = d.z; d.s = .75 + Math.random() * .6; }
  let debt = 0, sdebt = 0;
  function waterStep(dt) {
    const T = dt * S.slow, live = S.on && S.flowLevel > .97, surf = .031 + S.litres / 9.17, lean = tan(S.lean * D2R);
    const rate = live ? S.Q / 3600 * 2600 : 0; debt = min(debt + rate * T, 90); sdebt = live && S.spill > 1 ? min(sdebt + S.spill / 3600 * 1600 * T, 40) : 0;
    let i = 0; for (const d of DR) {
      if (!d.on) { if (debt >= 1) { debt--; spawn(d, false); } else if (sdebt >= 1) { sdebt--; spawn(d, true); } }
      if (d.on) {
        let near = 0; if (!d.wall && S.ex < .1) for (const r of rootZone) { if (d.y < r.y && d.y > r.y - min(1.3, .2 + .22 * Math.cbrt(S.grams[r.n])) && wrap(d.t - r.a) < .42) { near = 1; break; } }
        const vt = d.wall ? 7 : near ? 5.5 : 60; d.v += (98.1 * (1 - d.v / vt)) * T; if (d.v > vt && near) d.v += (vt - d.v) * min(1, T * 60); d.y -= d.v * T; if (near) { d.x += (Math.random() - .5) * .9 * T * 6; d.z += (Math.random() - .5) * .9 * T * 6; } d.x += lean * d.v * T * .9;
        const rr = Math.hypot(d.x, d.z); if (rr > .8) { d.x *= .8 / rr; d.z *= .8 / rr; d.wall = 1; }
        if (d.y < surf + lean * d.x) { d.on = false; if (Math.random() < .25) { const r = RG[rgi = (rgi + 1) % 40]; r.t = 0; r.x = d.x; r.z = d.z; } }
      }
      const show = d.on && S.ex < .15, len = show ? min(.05 + d.v * .012, .26) : 0, w = show ? .03 * d.s : 0; m4.makeScale(w, len || .0001, w); m4.setPosition(d.x || 0, d.y || 0, d.z || 0); drops.setMatrixAt(i++, m4);
    } drops.instanceMatrix.needsUpdate = true;
    const vp = S.on ? S.Q / 3.6e6 / 2.35e-4 * 10 : 0, len = pipeTop + .1 - 1.2; RI.forEach((p, k) => { p.s += vp * T / len; if (p.s > 1) p.s -= 1; const y = 1.2 + p.s * len, s = S.on && p.s < S.flowLevel && S.ex < .15 ? 1 : .0001; m4.makeScale(s, s * 1.7, s); m4.setPosition(p.r * sin(p.a), y, p.r * cos(p.a)); rise.setMatrixAt(k, m4); }); rise.instanceMatrix.needsUpdate = true;
    RG.forEach((r, k) => { r.t += dt * 1.6; const s = r.t < 1 ? .03 + r.t * .13 : .0001; m4.makeScale(s, 1, s); m4.setPosition(r.x, surf + .012 + lean * r.x, r.z); rings.setMatrixAt(k, m4); }); rings.instanceMatrix.needsUpdate = true;
  }
  const ap = (k, dt, r = 5) => { const t = S[k + 'T']; S[k] += (t - S[k]) * (1 - Math.exp(-r * dt)); if (abs(t - S[k]) < .0008) S[k] = t; };
  function update(dt) {
    ap('cut', dt); ap('xray', dt); ap('ex', dt, 3.2); ap('wilt', dt, 2); ap('place', dt, 1.5); ap('picked', dt, .9); ap('lean', dt, S.leanT > 60 ? 2.2 : 6);
    S.flowLevel += ((S.on ? S.cap : 0) - S.flowLevel) * (1 - Math.exp(-(S.on ? 3 : 2) * dt)); if (S.on && S.cap === 1 && S.flowLevel > .985) S.flowLevel = 1;
    const phi = max(S.cut, .0001) * WEDGE, open = S.cut > .01; base[0].normal.set(cos(phi), 0, -sin(phi)); base[1].normal.set(-cos(phi), 0, -sin(phi));
    const L = S.lean * D2R; tower.rotation.z = -L; tower.position.set(1.54 - 1.54 * cos(L), 1.54 * sin(L), 0); root.updateMatrixWorld(true); clip.forEach((c, i) => c.copy(base[i]).applyMatrix4(tower.matrixWorld));
    for (const m of shells) { m.transparent = S.xray > .02; m.opacity = 1 - .84 * S.xray; m.depthWrite = S.xray < .3; m.clippingPlanes = open ? clip : null; }
    for (const s of edges) s.visible = S.cut > .97 && S.xray < .3;
    for (const n in parts) parts[n].position.y = parts[n].userData.y + off(n);
    const full = min(S.litres, 18), y0 = .034, y1 = .031 + full / 9.17, P = pool.geometry.attributes.position, sl = tan(min(S.lean, 45) * D2R); for (let i = 0; i < P.count; i++) { const x = poolBase[3 * i], top = poolBase[3 * i + 1] > 0, z = poolBase[3 * i + 2]; P.array[3 * i + 1] = top ? max(y0, y1 + sl * x + (S.on ? .008 * sin(x * 7 + time * 5) * cos(z * 6 + time * 4) : 0)) : y0; } P.needsUpdate = true; pool.visible = full > .3 && S.lean < 60; const pd = min(max((S.lean - 62) / 28, 0), 1); puddle.visible = pd > .02; puddle.scale.set(max(.01, 4.6 * pd), 1, max(.01, 3 * pd));
    const ch = max(.01, (pipeTop - 1.2) * S.flowLevel); column.scale.y = ch; column.position.y = 1.2 + ch / 2; column.visible = S.flowLevel > .02 && S.ex < .15;
    const dh = S.flowLevel > .9 ? S.depth / 100 : 0; dish.position.y = .026 + dh; dish.visible = dh > .004; HOLES.forEach((h, i) => { const k = S.blocked.has(i) ? 1.5 : S.open.includes(h) || S.allOpen?.includes(h) ? 1 : .001; mt.makeScale(k, 1, k); mt.setPosition(h.r * sin(h.t), .027, h.r * cos(h.t)); holeMesh.setMatrixAt(i, mt); }); holeMesh.instanceMatrix.needsUpdate = true;
    const sub = S.pumpKind === 'spin'; pump.visible = sub; foam.visible = S.filter === 'sponge' && sub; foam.material.color.set(0xff9a1f).lerp(cb.set(0x5a3a22), S.clog * .85); discs.visible = S.filter === 'disc' && S.ex < .2; box.visible = S.filter === 'can' && S.ex < .2; pmp.visible = !sub && S.ex < .2; stone.visible = S.pumpKind === 'air';
    heatM.opacity = S.on && sub ? S.heat * (.75 + .25 * sin(time * 3)) : 0; time += dt; tray.visible = S.place < .75; crate.visible = S.pickedT > 0 && S.ex < .2; plants(); waterStep(dt);
  }
  let time = 0; const loc = (p, n) => V(...p).add(V(0, n ? off(n) : 0, 0)).applyMatrix4(tower.matrixWorld);
  return { root, tower, S, update, loc, parts, PL, pump, plants, allHoles: HOLES };
}
export function lights(scene) {
  scene.add(new THREE.HemisphereLight(0xffffff, 0xf0c4ac, 1.75)); const k = new THREE.DirectionalLight(0xfff0d8, 2.9); k.position.set(-7, 13, 9); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -9, right: 9, top: 14, bottom: -5, near: 1, far: 42 }); k.shadow.normalBias = .04; k.shadow.bias = -.0004; scene.add(k); const r = new THREE.DirectionalLight(0xffd9c4, 1.1); r.position.set(8, 6, -7); scene.add(r); const f = new THREE.DirectionalLight(0xffffff, .55); f.position.set(3, 4, 10); scene.add(f);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 48).rotateX(-PI / 2), new THREE.ShadowMaterial({ color: 0x5b1f12, opacity: .34 })); floor.receiveShadow = true; scene.add(floor); return { floor };
}
