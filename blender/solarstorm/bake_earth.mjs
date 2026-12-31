// Bakes the maps of the globe from node_modules/world-atlas/land-50m.json and the hand-written tables below:
//   node blender/solarstorm/bake_earth.mjs   ->  blender/solarstorm/data/earth_land.png, earth_biome.png
// earth_biome.png (2048 x 1024, RGB): red = how dry the land is, green = mountains, blue = ice sheet.
// The coastline data has no lakes; the Great Lakes and a few others are outlined by hand here (approximate).
// earth_land.png: 8192 x 4096 grayscale PNG, longitude -180..180 left to right, latitude 90 at the top. Pixel value = the signed distance
// to the coast: 128 at the coast, 255 = 24 px or more inland, 0 = 24 px or more out at sea (smooth coast when enlarged).
import {readFileSync, writeFileSync} from 'node:fs';
import {deflateSync} from 'node:zlib';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {dirname, join} from 'node:path';
const require = createRequire(import.meta.url);
const {feature} = require('topojson-client');
const here = dirname(fileURLToPath(import.meta.url));
const topo = JSON.parse(readFileSync(join(here, '../../node_modules/world-atlas/land-50m.json'), 'utf8'));
const geo = feature(topo, topo.objects.land);
const W = 8192, H = 4096, R = 24;
const rings = [];
for (const f of geo.features ?? [geo]) {
  const g = f.geometry ?? f;
  for (const poly of g.type === 'Polygon' ? [g.coordinates] : g.coordinates) for (const r of poly) {
    // unwrap across the 180th meridian; a ring that goes once around the world (Antarctica) closes over the pole
    const u = [r[0].slice()];
    for (let i = 1; i < r.length; i++) { let d = r[i][0] - r[i - 1][0]; d -= Math.round(d / 360) * 360; u.push([u[i - 1][0] + d, r[i][1]]); }
    const e = u[u.length - 1][0] - u[0][0];
    if (Math.abs(e) > 300) u.push([u[u.length - 1][0], -90], [u[0][0], -90], u[0]);
    for (const o of [-360, 0, 360]) rings.push(u.map(([x, y]) => [x + o, y]));
  }
}
const oval = (lat, lon, a, b) => Array.from({length: 24}, (_, i) => [lon + b * Math.cos(i * Math.PI / 12), lat + a * Math.sin(i * Math.PI / 12)]);
const LAKES = {
  superior: [[-92.1,46.75],[-91.3,47.25],[-90.3,47.75],[-89.6,48.0],[-89.2,48.4],[-88.6,48.3],[-88.3,48.6],[-88.2,48.95],[-87.4,48.8],[-86.4,48.75],[-86.0,48.3],[-85.8,47.98],[-85.0,47.95],[-84.85,47.6],[-84.95,47.3],[-84.6,47.25],[-84.75,46.95],[-84.55,46.5],[-84.95,46.5],[-84.97,46.77],[-85.4,46.68],[-86.1,46.67],[-86.65,46.42],[-87.4,46.52],[-87.7,46.85],[-88.2,46.93],[-88.45,46.8],[-88.2,47.05],[-87.75,47.42],[-88.3,47.38],[-88.9,47.02],[-89.6,46.83],[-90.4,46.57],[-90.85,46.65],[-90.8,46.95],[-91.2,46.87],[-92.0,46.7]],
  michigan: [[-84.78,45.8],[-85.5,46.08],[-86.3,45.93],[-86.6,45.7],[-87.0,45.75],[-87.6,45.1],[-88.0,44.55],[-87.75,44.68],[-87.0,45.28],[-87.5,44.45],[-87.7,43.75],[-87.9,43.05],[-87.8,42.35],[-87.6,41.85],[-87.3,41.62],[-86.9,41.72],[-86.5,42.1],[-86.2,42.7],[-86.3,43.2],[-86.53,43.65],[-86.45,43.95],[-86.25,44.7],[-86.05,44.9],[-85.6,45.15],[-85.6,44.8],[-85.4,45.2],[-85.1,45.37],[-85.05,45.65]],
  huron: [[-84.7,45.78],[-84.2,45.97],[-83.9,46.1],[-83.2,46.2],[-82.0,46.15],[-81.3,45.98],[-80.8,45.9],[-80.3,45.4],[-79.9,44.85],[-80.1,44.5],[-80.6,44.55],[-81.05,44.8],[-81.6,45.25],[-81.3,44.6],[-81.7,44.1],[-81.72,43.4],[-82.0,43.1],[-82.42,43.0],[-82.6,43.8],[-82.95,44.07],[-83.4,43.9],[-83.9,43.65],[-83.4,44.25],[-83.3,44.8],[-83.45,45.2],[-84.1,45.5]],
  manitoulin: [[-83.0,45.85],[-82.3,45.95],[-81.8,45.95],[-81.7,45.6],[-82.3,45.7]],
  stclair: [[-82.85,42.4],[-82.7,42.65],[-82.45,42.55],[-82.5,42.32]],
  erie: [[-83.45,41.72],[-83.1,42.05],[-82.5,41.95],[-81.9,42.25],[-81.2,42.65],[-80.5,42.6],[-80.05,42.56],[-80.35,42.76],[-79.6,42.85],[-78.9,42.88],[-79.1,42.65],[-79.75,42.27],[-80.1,42.15],[-81.0,41.83],[-81.7,41.5],[-82.5,41.4],[-82.75,41.5]],
  ontario: [[-79.8,43.28],[-79.4,43.63],[-78.9,43.85],[-78.0,43.95],[-77.5,43.93],[-77.0,43.9],[-76.5,44.2],[-76.2,44.05],[-76.2,43.55],[-76.6,43.43],[-77.5,43.27],[-78.5,43.37],[-79.1,43.26]],
  winnipeg: [[-96.9,50.4],[-96.3,50.7],[-96.7,51.4],[-97.2,52.0],[-97.8,52.9],[-98.0,53.85],[-98.9,53.8],[-99.2,53.2],[-98.4,52.2],[-97.4,51.6],[-97.0,50.9]],
  slave: [[-116.8,61.0],[-115.6,61.8],[-114.4,62.45],[-112.5,62.3],[-109.5,62.8],[-111.5,61.95],[-113.5,61.1],[-115.5,60.85]],
  bear: [[-124.7,65.1],[-123.2,66.1],[-120.5,66.6],[-118.2,66.3],[-120.8,65.8],[-121.5,65.2],[-123.0,65.4]],
  athabasca: [[-111.0,58.7],[-109.5,59.5],[-106.8,59.35],[-109.0,59.1]],
  baikal: [[103.8,51.5],[105.6,51.7],[108.2,53.0],[109.9,55.6],[109.3,55.8],[107.2,53.5],[104.8,52.0]],
  nipigon: oval(49.85, -88.5, .45, .35), okeechobee: oval(26.95, -80.83, .24, .24), salt: oval(41.2, -112.5, .5, .3), nicaragua: oval(11.55, -85.35, .4, .55),
  victoria: oval(-1.1, 33, 1.3, 1.15), ladoga: oval(60.85, 31.5, .8, .75), onega: oval(61.75, 35.4, .7, .55), titicaca: oval(-15.8, -69.3, .5, .5), tanganyika: oval(-6.2, 29.7, 2.7, .28), malawi: oval(-12, 34.5, 2.2, .3),
};
for (const l of Object.values(LAKES)) rings.push([...l, l[0]]);
// even-odd scanline fill, 4 sub-scanlines per row with exact horizontal coverage
const SS = 4, cov = new Float32Array(W * H), cross = Array.from({length: H * SS}, () => []);
for (const ring of rings) for (let i = 0; i + 1 < ring.length; i++) {
  let [x0, y0] = ring[i], [x1, y1] = ring[i + 1];
  if (y0 === y1) continue;
  const a = (90 - y0) / 180 * H * SS, b = (90 - y1) / 180 * H * SS;
  const px0 = (x0 + 180) / 360 * W, px1 = (x1 + 180) / 360 * W;
  const lo = Math.max(0, Math.ceil(Math.min(a, b) - 0.5)), hi = Math.min(H * SS - 1, Math.ceil(Math.max(a, b) - 0.5) - 1);
  for (let r = lo; r <= hi; r++) cross[r].push(px0 + (px1 - px0) * (r + 0.5 - a) / (b - a));
}
for (let r = 0; r < H * SS; r++) {
  const c = cross[r].sort((p, q) => p - q), row = (r / SS | 0) * W;
  for (let k = 0; k + 1 < c.length; k += 2) {
    const a = Math.max(0, c[k]), b = Math.min(W, c[k + 1]);
    for (let x = Math.floor(a); x < b; x++) cov[row + x] += Math.max(0, Math.min(b, x + 1) - Math.max(a, x)) / SS;
  }
}
// signed distance: two-pass 8SSED on each side
function edt(inside) {
  const dx = new Int16Array(W * H).fill(999), dy = new Int16Array(W * H).fill(999);
  for (let i = 0; i < W * H; i++) if (inside(cov[i])) dx[i] = dy[i] = 0;
  const test = (i, x, y, ox, oy) => {
    const xx = (x + ox + W) % W, yy = y + oy; if (yy < 0 || yy >= H) return;
    const j = yy * W + xx, nx = dx[j] - ox, ny = dy[j] - oy;
    if (nx * nx + ny * ny < dx[i] * dx[i] + dy[i] * dy[i]) { dx[i] = nx; dy[i] = ny; }
  };
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) { const i = y * W + x; test(i, x, y, -1, 0); test(i, x, y, 0, -1); test(i, x, y, -1, -1); test(i, x, y, 1, -1); }
    for (let x = W - 1; x >= 0; x--) test(y * W + x, x, y, 1, 0);
  }
  for (let y = H - 1; y >= 0; y--) {
    for (let x = W - 1; x >= 0; x--) { const i = y * W + x; test(i, x, y, 1, 0); test(i, x, y, 0, 1); test(i, x, y, 1, 1); test(i, x, y, -1, 1); }
    for (let x = 0; x < W; x++) test(y * W + x, x, y, -1, 0);
  }
  return i => Math.hypot(dx[i], dy[i]);
}
const toSea = edt(v => v < 0.5), toLand = edt(v => v >= 0.5);
const raw = Buffer.alloc((W + 1) * H);
let land = 0;
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const i = y * W + x, c = cov[i];
  let d = c >= 0.5 ? toSea(i) - 0.5 : -(toLand(i) - 0.5);
  if (Math.abs(d) <= 0.6) d = c - 0.5;                    // the coast itself: exact coverage
  land += c * Math.cos((0.5 - (y + 0.5) / H) * Math.PI);
  raw[y * (W + 1) + 1 + x] = Math.max(0, Math.min(255, Math.round(128 + d / R * 127)));
}
const table = Uint32Array.from({length: 256}, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const crc = b => { let c = 0xffffffff; for (const v of b) c = table[(c ^ v) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
const chunk = (t, d) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length, 0); o.write(t, 4, 'latin1'); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; };
function png(name, w, h, type, data) {
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = type;
  const b = Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(data, {level: 9})), chunk('IEND', Buffer.alloc(0))]);
  writeFileSync(join(here, 'data', name), b);
  console.log(name, (b.length / 1e6).toFixed(2), 'MB');
}
png('earth_land.png', W, H, 0, raw);
console.log('land share', (land / (W * H * 2 / Math.PI)).toFixed(3), '(real: 0.29)');

// ---- biome map: soft ellipses [lat, lon, half height, half width, amount] and ridge lines
const DRY = [[22,5,9,24,1],[22,25,9,12,1],[23,46,9,9,1],[32,56,6,9,.8],[28,68,5,6,.8],[39,83,4,9,.95],[43,105,4,10,.85],[43,60,6,10,.8],[-25,132,8,16,.92],[-23,19,6,6,.8],
  [-22,-69,8,2,.95],[-44,-69,8,3,.65],[34,-113,4.5,6,.88],[40,-116,4,4.5,.68],[28,-104,5,4.5,.75],[28,-113,4,2,.9],[40,-102,10,4.5,.46],[32,-101,4,4,.5],[51,-108,3,7,.38],[41.5,-92,4.5,7,.27],
  [13,10,3,25,.55],[7,46,5,5,.75],[39,-3,3,4,.45],[39,34,2.5,6,.5],[49,68,4,14,.5],[48,38,3,10,.3],[-9,-41,5,4,.5],[-14,-48,7,6,.3],[-34,-63,5,4,.35],[18,76,6,4,.5],[-2,36,6,4,.4],[-30,23,4,5,.6],
  [-19,27,5,6,.35],[33,88,4,10,.72],[37,112,4,6,.4],[-21,45,4,2,.4],[24,-102,3,3,.55],[45,-108,4,5,.5],[33,-90.5,3,1.5,.2],[36,-119.7,2.5,1.2,.45],[33,36,3,3,.8]];
const ICE = [[73,-41,11,14,1],[66,-45,5,4,1],[79,-45,5,22,1],[64.6,-17.5,.7,2,.7],[80,20,2,8,.8],[80,-78,3,8,.8],[78,60,4,5,.7],[80,95,2,6,.7]];
const RIDGES = [[1,2.2,[62,-150],[61,-140],[58,-134],[54,-128],[50,-122]],[1,2.4,[58,-126],[53,-119],[49,-114.5],[45,-111],[41,-107],[37,-106],[34,-107]],[.8,1.1,[49,-121.5],[45,-122],[41,-121.5],[38.5,-120],[36,-118.3]],
  [.5,1.0,[34,-85.5],[36,-82.5],[38,-80],[40.5,-77],[42.5,-74],[44.3,-71.5],[46,-69]],[.7,1.5,[31,-108],[27,-106.5],[23,-104.5],[19.5,-101]],[.6,1.2,[26,-100.5],[22,-99.5],[19,-97.5],[17,-96]],[.6,1,[16,-92],[14.5,-90],[10,-84]],
  [1,1.8,[10,-73],[3,-76],[-5,-78.5],[-13,-73],[-20,-67.5],[-30,-69.5],[-40,-71.5],[-50,-73.5]],[1,1.4,[44,7],[46,8],[47,12],[46.5,14]],[.7,.8,[42.7,-1],[42.5,2]],[.7,1,[60,7],[64,13],[68,18]],[.5,1.2,[49,20],[47,25],[45.5,25]],
  [.9,1,[43.5,41],[42,46]],[1,2.6,[36,73],[33,78],[29.5,84],[28,90],[29,96]],[.9,2.5,[37,72],[41,76],[43,82]],[.7,2.5,[49,88],[51,96],[53,104]],[.7,1.5,[33,48],[29,53]],[.5,2,[66,60],[58,59]],[.5,1.5,[12,38],[8,38]],
  [.6,1,[-43.5,170],[-41,173]],[.4,1.5,[-37,148],[-30,152],[-22,148]],[.5,2.5,[62,130],[66,140],[63,150]],[.5,1.5,[33,-6],[36,3]],[.5,1,[36,138],[37,139]]];
const BW = 2048, BH = 1024, rgb = Buffer.alloc((BW * 3 + 1) * BH);
const wrap = d => d - Math.round(d / 360) * 360;
for (let y = 0; y < BH; y++) for (let x = 0; x < BW; x++) {
  const lat = 90 - (y + .5) / BH * 180, lon = (x + .5) / BW * 360 - 180;
  const soft = L => { let k = 1; for (const [a, o, h, w, m] of L) { const q = ((lat - a) / h) ** 2 + (wrap(lon - o) / w) ** 2; if (q < 6) k *= 1 - m * Math.exp(-(q ** 1.4) * .8); } return 1 - k; };
  let mt = 0;
  for (const [m, w, ...p] of RIDGES) for (let i = 0; i + 1 < p.length; i++) {
    const c = Math.cos(lat * Math.PI / 180), bx = wrap(p[i + 1][1] - p[i][1]) * c, by = p[i + 1][0] - p[i][0], px = wrap(lon - p[i][1]) * c, py = lat - p[i][0];
    const t = Math.max(0, Math.min(1, (px * bx + py * by) / (bx * bx + by * by)));
    mt = Math.max(mt, m * Math.exp(-((px - t * bx) ** 2 + (py - t * by) ** 2) / (w * w)));
  }
  const ice = Math.max(soft(ICE), lat < -61 ? 1 : 0), o = y * (BW * 3 + 1) + 1 + x * 3;
  rgb[o] = soft(DRY) * 255; rgb[o + 1] = mt * 255; rgb[o + 2] = ice * 255;
}
png('earth_biome.png', BW, BH, 2, rgb);
