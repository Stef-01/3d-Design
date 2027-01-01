// Add a printable surface texture to an STL with CNC Kitchen's BumpMesh engine (AGPL-3.0), headless.
// node texture_stl.mjs in.stl texture.png out.stl [--tile 12] [--depth 0.4] [--mode 5] [--res 0.5] [--max 200000] [--keep-top 1]
// mode: 0-2 planar, 3 cylinder, 4 sphere, 5 triplanar (default), 6 cube. Texture must be an 8-bit PNG.
import { readFileSync, writeFileSync } from 'fs';
import { pathToFileURL } from 'url';
const B = process.env.BUMPMESH || '/opt/3d/bumpmesh';
const imp = p => import(pathToFileURL(`${B}/${p}`).href);
const THREE = await imp('node_modules/three/build/three.module.js');
const { unzlibSync } = await imp('node_modules/fflate/esm/index.mjs');
const { runExportPipeline } = await imp('js/exportPipeline.js');
const { buildFaceWeights } = await imp('js/exclusion.js');
const [inp, tex, out, ...rest] = process.argv.slice(2);
const opt = { tile: 12, depth: 0.4, mode: 5, res: 0.5, max: 200000, 'keep-top': 0 };
for (let i = 0; i < rest.length; i += 2) opt[rest[i].slice(2)] = +rest[i + 1];
function loadSTL(p) {
  const b = readFileSync(p), n = b.readUInt32LE(80), pos = new Float32Array(n * 9);
  if (b.length !== 84 + n * 50) throw new Error('need a binary STL');
  for (let i = 0, o = 84; i < n; i++, o += 50) for (let v = 0; v < 9; v++) pos[i * 9 + v] = b.readFloatLE(o + 12 + v * 4);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
function png(path) {
  const d = readFileSync(path); let p = 8, w, h, ct, bd; const idat = [];
  while (p < d.length) { const len = d.readUInt32BE(p), t = d.toString('ascii', p + 4, p + 8), s = p + 8;
    if (t === 'IHDR') { w = d.readUInt32BE(s); h = d.readUInt32BE(s + 4); bd = d[s + 8]; ct = d[s + 9]; } else if (t === 'IDAT') idat.push(d.subarray(s, s + len)); p = s + len + 4; }
  const ch = { 0: 1, 2: 3, 4: 2, 6: 4 }[ct]; if (bd !== 8 || !ch) throw new Error('save the texture as an 8-bit grey or RGB PNG first');
  const raw = unzlibSync(Buffer.concat(idat)), st = w * ch, px = new Uint8ClampedArray(w * h * 4); let prev = new Uint8Array(st), r = 0;
  const pa = (a, b, c) => { const q = a + b - c, x = Math.abs(q - a), y = Math.abs(q - b), z = Math.abs(q - c); return x <= y && x <= z ? a : y <= z ? b : c; };
  for (let y = 0; y < h; y++) { const f = raw[r++], cur = new Uint8Array(st);
    for (let x = 0; x < st; x++) { const a = x >= ch ? cur[x - ch] : 0, b = prev[x], c = x >= ch ? prev[x - ch] : 0;
      cur[x] = raw[r++] + [0, a, b, (a + b) >> 1, pa(a, b, c)][f]; }
    for (let x = 0; x < w; x++) { const s = x * ch, t = (y * w + x) * 4, g = ch < 3; px[t] = cur[s]; px[t + 1] = cur[g ? s : s + 1]; px[t + 2] = cur[g ? s : s + 2]; px[t + 3] = 255; }
    prev = cur; }
  return { data: px, width: w, height: h };
}
const geo = loadSTL(inp); geo.computeBoundingBox(); const bb = geo.boundingBox;
const bounds = { min: bb.min.clone(), max: bb.max.clone(), size: new THREE.Vector3().subVectors(bb.max, bb.min), center: new THREE.Vector3().addVectors(bb.min, bb.max).multiplyScalar(0.5) };
const small = Math.min(bounds.size.x, bounds.size.y, bounds.size.z);
if (opt.depth > 0.1 * small) console.error(`warning: depth ${opt.depth} mm is over 10% of the smallest side (${small.toFixed(1)} mm)`);
const settings = { mappingMode: opt.mode, scaleU: opt.tile, scaleV: opt.tile, amplitude: opt.depth, textureHeight: opt.depth, invertDisplacement: false, offsetU: 0, offsetV: 0, rotation: 0,
  refineLength: opt.res, maxTriangles: opt.max, lockScale: true, bottomAngleLimit: 5, topAngleLimit: opt['keep-top'] ? 5 : 0, mappingBlend: 1, seamBandWidth: 0.5, textureSmoothing: 0, blendNormalSmoothing: 32,
  capAngle: 20, boundaryFalloff: 0, symmetricDisplacement: true, noDownwardZ: false, smoothBottom: true, harvestFlatFaces: true, harvestTol: 0.005, snapSeamlessWrap: true, cylinderCenterX: null, cylinderCenterY: null,
  cylinderRadius: null, regularizeEnabled: true, regularizeAspectThreshold: 5, regularizeSlack: 3, regularizeAggressiveSlack: 8, regularizeExtremeAspect: 8, regularizeNormalDeg: 15, regularizeAggressiveNormalDeg: 25, regularizeSecondPassMul: 1.1 };
const w = buildFaceWeights(geo, new Set(), false), P = geo.attributes.position.array;
for (let t = 0; t < P.length / 9; t++) { // leave the bed face (and optionally the top) flat
  const a = P.subarray(t * 9, t * 9 + 9), ux = a[3] - a[0], uy = a[4] - a[1], uz = a[5] - a[2], vx = a[6] - a[0], vy = a[7] - a[1], vz = a[8] - a[2];
  const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, L = Math.hypot(nx, ny, nz); if (L < 1e-12) continue;
  if (nz / L < -Math.cos(5 * Math.PI / 180) || (opt['keep-top'] && nz / L > Math.cos(5 * Math.PI / 180))) w[t * 3] = w[t * 3 + 1] = w[t * 3 + 2] = 1;
}
const img = png(tex), c = d => Math.cos(d * Math.PI / 180);
const res = await runExportPipeline({ positions: P, faceWeights: w, imageData: img, imgWidth: img.width, imgHeight: img.height, settings, bounds, mode: 'export',
  regularizeOpts: { aspectThreshold: 5, slack: 3, aggressiveSlack: 8, extremeSliverAspect: 8, maxNormalDeltaCos: c(15), aggressiveNormalDeltaCos: c(25) } });
const q = res.positions || res.geometry.attributes.position.array, n = q.length / 9, buf = Buffer.alloc(84 + n * 50); buf.writeUInt32LE(n, 80);
for (let i = 0; i < n; i++) for (let v = 0; v < 9; v++) buf.writeFloatLE(q[i * 9 + v], 84 + i * 50 + 12 + v * 4);
writeFileSync(out, buf); console.log(JSON.stringify({ triangles: n, repair: res.repairStats ?? null }));
