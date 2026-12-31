// Cuts each relief map's box out of the world-atlas coastline data (Natural Earth 1:10m, TopoJSON) and writes
// longitude/latitude rings for blender/solarstorm/maps.py. Run once, from the project folder, on the desktop:
//   node blender/solarstorm/data/bake_maps.mjs
// Output: blender/solarstorm/data/maps/<name>.json = {box, land: [ring, ...], borders: [line, ...]}, points [lon, lat].
// The boxes are wider than the maps (maps.py uses a conic projection and trims to the frame).
import fs from "node:fs";
import path from "node:path";
import * as topojson from "topojson-client";

const read = (n) => JSON.parse(fs.readFileSync(path.join("node_modules/world-atlas", n), "utf8"));
const landTopo = read("land-10m.json"), ctryTopo = read("countries-10m.json");
const land = topojson.feature(landTopo, landTopo.objects.land);
const borders = topojson.mesh(ctryTopo, ctryTopo.objects.countries, (a, b) => a !== b);

// name: [lon0, lat0, lon1, lat1, smallest step kept (degrees), smallest island kept (degrees across)]
const MAPS = {
  quebec: [-88, 40, -48, 60, 0.012, 0.05],
  nz: [158, -52, 180, -30, 0.012, 0.05],
  usa: [-145, 12, -48, 62, 0.035, 0.12],
  safrica: [8, -40, 42, -16, 0.015, 0.05],
  atlantic: [-105, 14, 30, 78, 0.05, 0.18],
  boston: [-75, 40, -66, 46, 0.002, 0.008],
};

function clipRing(ring, [x0, y0, x1, y1]) {   // Sutherland-Hodgman against the box
  const sides = [[0, x0, 1], [0, x1, -1], [1, y0, 1], [1, y1, -1]];
  let pts = ring.slice(0, -1);
  for (const [ax, v, s] of sides) {
    const out = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const ia = (a[ax] - v) * s >= 0, ib = (b[ax] - v) * s >= 0;
      const t = (v - a[ax]) / (b[ax] - a[ax]);
      const cut = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
      if (ia) out.push(a);
      if (ia !== ib) out.push(cut);
    }
    pts = out;
    if (!pts.length) break;
  }
  return pts;
}
const thin = (pts, step) => {
  const out = [];
  pts.forEach((p, i) => {
    const q = out[out.length - 1];
    if (!q || i === pts.length - 1 || Math.hypot(p[0] - q[0], p[1] - q[1]) >= step) out.push(p);
  });
  return out;
};
const r4 = (p) => [Math.round(p[0] * 1e4) / 1e4, Math.round(p[1] * 1e4) / 1e4];

// Outlines that cross the 180th meridian jump from +180 to -180, which would draw a line across the whole map:
// make them continuous and keep a copy on each side.
function unwrap(ring) {
  let shift = 0, crossed = false;
  const out = ring.map((p, i) => {
    if (i) {
      const d = p[0] - ring[i - 1][0];
      if (Math.abs(d) > 180) { shift -= Math.sign(d) * 360; crossed = true; }
    }
    return [p[0] + shift, p[1]];
  });
  return crossed ? [-360, 0, 360].map((k) => out.map((p) => [p[0] + k, p[1]])) : [out];
}

const polys = land.type === "FeatureCollection" ? land.features.map((f) => f.geometry) : [land.geometry];
const rings = polys.flatMap((g) => (g.type === "Polygon" ? [g.coordinates] : g.coordinates)).flat().flatMap(unwrap);
for (const [name, [x0, y0, x1, y1, step, small]] of Object.entries(MAPS)) {
  const box = [x0, y0, x1, y1], L = [], B = [];
  for (const ring of rings) {
    const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
    const bx = xs.reduce((a, b) => Math.min(a, b)), BX = xs.reduce((a, b) => Math.max(a, b));
    const by = ys.reduce((a, b) => Math.min(a, b)), BY = ys.reduce((a, b) => Math.max(a, b));
    if (BX < x0 || bx > x1 || BY < y0 || by > y1 || Math.max(BX - bx, BY - by) < small) continue;
    const c = thin(clipRing(ring, box), step);
    if (c.length > 2) L.push(c.map(r4));
  }
  for (const line of borders.coordinates) {
    let run = [];
    const flush = () => { if (run.length > 1) B.push(thin(run, step).map(r4)); run = []; };
    for (const p of line) (p[0] >= x0 && p[0] <= x1 && p[1] >= y0 && p[1] <= y1) ? run.push(p) : flush();
    flush();
  }
  const f = `blender/solarstorm/data/maps/${name}.json`;
  fs.writeFileSync(f, JSON.stringify({ box, land: L, borders: B }));
  console.log(name, L.length, "rings", L.reduce((a, r) => a + r.length, 0), "points", B.length, "borders", Math.round(fs.statSync(f).size / 1024), "KB");
}
