// Cuts the boxes of gpsmaps.py's relief maps out of world-atlas (Natural Earth 1:10m, TopoJSON). Run once, from the
// project folder:   node blender/gpsdown/data/bake_gpsmaps.mjs
// Output: blender/gpsdown/data/maps/<name>.json = {box, land: [ring], borders: [line], focus: [ring]}, points [lon, lat].
// focus = the outline of the country a map is about. COLORADO has no coast and world-atlas has no states: its lines are
// the legal parallels and meridians, written out below. (The USA map uses blender/solarstorm/data/maps/usa.json.)
import fs from "node:fs";
import * as topojson from "topojson-client";

const read = (n) => JSON.parse(fs.readFileSync(`node_modules/world-atlas/${n}`, "utf8"));
const landTopo = read("land-10m.json"), ctryTopo = read("countries-10m.json");
const land = topojson.feature(landTopo, landTopo.objects.land);
const borders = topojson.mesh(ctryTopo, ctryTopo.objects.countries, (a, b) => a !== b);
const countries = topojson.feature(ctryTopo, ctryTopo.objects.countries).features;
// name: [lon0, lat0, lon1, lat1, smallest step kept, smallest island kept (degrees), focus country id]
const MAPS = {
  europe: [-45, 22, 75, 78, 0.035, 0.12, null],
  baltic: [15, 55, 36, 63, 0.006, 0.02, "233"],
  britain: [-30, 46, 16, 64, 0.012, 0.05, "826"],
};
function clip(ring, [x0, y0, x1, y1]) {
  let pts = ring.slice(0, -1);
  for (const [ax, v, s] of [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]]) {
    const out = [];
    pts.forEach((a, i) => {
      const b = pts[(i + 1) % pts.length], ia = (a[ax] - v) * s >= 0, ib = (b[ax] - v) * s >= 0;
      if (ia) out.push(a);
      if (ia !== ib) { const t = (v - a[ax]) / (b[ax] - a[ax]); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    });
    pts = out;
    if (!pts.length) break;
  }
  return pts;
}
const thin = (pts, step) => {
  const out = [];
  pts.forEach((p, i) => { const q = out[out.length - 1]; if (!q || i === pts.length - 1 || Math.hypot(p[0] - q[0], p[1] - q[1]) >= step) out.push(p); });
  return out;
};
const r4 = (p) => p.map((v) => Math.round(v * 1e4) / 1e4);
const ringsOf = (g) => (g.type === "Polygon" ? [g.coordinates] : g.coordinates).flat();
const cut = (rings, box, step, small) => rings.flatMap((ring) => {
  // no ring near these boxes crosses the 180th meridian except Eurasia's far east: move those points past +180
  const r = ring.some((p) => p[0] > 100) ? ring.map((p) => (p[0] < -100 ? [p[0] + 360, p[1]] : p)) : ring;
  let bx = 1e9, BX = -1e9, by = 1e9, BY = -1e9;
  for (const [x, y] of r) { bx = Math.min(bx, x); BX = Math.max(BX, x); by = Math.min(by, y); BY = Math.max(BY, y); }
  if (BX < box[0] || bx > box[2] || BY < box[1] || by > box[3] || Math.max(BX - bx, BY - by) < small) return [];
  const c = thin(clip(r, box), step);
  return c.length > 2 ? [c.map(r4)] : [];
});
const write = (name, o) => {
  const f = `blender/gpsdown/data/maps/${name}.json`;
  fs.writeFileSync(f, JSON.stringify(o));
  console.log(name, o.land.length, "land", o.borders.length, "borders", o.focus.length, "focus", Math.round(fs.statSync(f).size / 1024), "KB");
};
const geoms = land.type === "FeatureCollection" ? land.features.map((f) => f.geometry) : [land.geometry];
const all = geoms.flatMap(ringsOf);
for (const [name, [x0, y0, x1, y1, step, small, id]] of Object.entries(MAPS)) {
  const box = [x0, y0, x1, y1], B = [];
  for (const line of borders.coordinates) {
    let run = [];
    const flush = () => { if (run.length > 1) B.push(thin(run, step).map(r4)); run = []; };
    for (const p of line) (p[0] >= x0 && p[0] <= x1 && p[1] >= y0 && p[1] <= y1) ? run.push(p) : flush();
    flush();
  }
  const c = id && countries.find((f) => String(f.id) === id);
  write(name, { box, land: cut(all, box, step, small), borders: B, focus: c ? cut(ringsOf(c.geometry), box, step, 0.25) : [] });
}
const W = -109.05, E = -102.05;
write("colorado", {
  box: [-120, 30, -92, 48], land: [[[-120, 30], [-92, 30], [-92, 48], [-120, 48]]],
  borders: [[[W, 37], [E, 37]], [[W, 41], [E, 41]], [[W, 37], [W, 41]], [[E, 37], [E, 41]], [[-114.05, 37], [W, 37]], [[-111.05, 41], [W, 41]],
    [[W, 37], [W, 31.4]], [[-111.05, 41], [-111.05, 45]], [[-104.05, 41], [-104.05, 45]], [[E, 40], [-95.3, 40]], [[E, 37], [-94.6, 37]],
    [[-103, 37], [-103, 36.5], [-103.04, 32]], [[-103, 36.5], [-100, 36.5]]],
  focus: [[[W, 37], [E, 37], [E, 41], [W, 41]]],
});
