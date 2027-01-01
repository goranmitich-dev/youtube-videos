// Cuts maxmaps.py's relief maps out of world-atlas (Natural Earth, TopoJSON). Run once, from the project folder:
//   node blender/max737/data/bake_maxmaps.mjs
// java.json, ethiopia.json (1:10m) = {box, land: [ring], borders: [line], focus: [ring]}, points [lon, lat] (as bake_gpsmaps.mjs).
// world.json (1:50m) = {countries: [{name, group, c: [lon, lat], rings}], coast: [line], borders: [line]}; longitudes run from
// -169.5 to 190.5 (the far east of Russia is moved past +180); Antarctica is left out. group = CHINA EUROPE USA CANADA REST.
import fs from "node:fs";
import * as topojson from "topojson-client";

const read = (n) => JSON.parse(fs.readFileSync(`node_modules/world-atlas/${n}`, "utf8"));
const OUT = "blender/max737/data/maps";
const r3 = (p) => p.map((v) => Math.round(v * 1e3) / 1e3);
const thin = (pts, step) => {
  const out = [];
  pts.forEach((p, i) => { const q = out[out.length - 1]; if (!q || i === pts.length - 1 || Math.hypot(p[0] - q[0], p[1] - q[1]) >= step) out.push(p); });
  return out;
};
const ringsOf = (g) => (g.type === "Polygon" ? [g.coordinates] : g.coordinates).flat();
const span = (r) => { let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const [x, y] of r) { a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); } return [a, c, b, d]; };
const save = (name, o, note) => { const f = `${OUT}/${name}.json`; fs.writeFileSync(f, JSON.stringify(o)); console.log(name, note, Math.round(fs.statSync(f).size / 1024), "KB"); };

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

// ---- the two regional maps: [lon0, lat0, lon1, lat1, smallest step, smallest island (degrees), highlighted country id]
const land10 = read("land-10m.json"), ctry10 = read("countries-10m.json");
const land = topojson.feature(land10, land10.objects.land), geoms = land.type === "FeatureCollection" ? land.features.map((f) => f.geometry) : [land.geometry];
const all = geoms.flatMap(ringsOf);
const borders = topojson.mesh(ctry10, ctry10.objects.countries, (a, b) => a !== b);
const c10 = topojson.feature(ctry10, ctry10.objects.countries).features;
const cut = (rings, box, step, small) => rings.flatMap((r) => {
  const [bx, by, BX, BY] = span(r);
  if (BX < box[0] || bx > box[2] || BY < box[1] || by > box[3] || Math.max(BX - bx, BY - by) < small) return [];
  const c = thin(clip(r, box), step);
  return c.length > 2 ? [c.map(r3)] : [];
});
for (const [name, [x0, y0, x1, y1, step, small, id]] of Object.entries({ java: [103, -11.5, 118.5, 0, 0.008, 0.03, null], ethiopia: [31, 3, 48, 15, 0.008, 0.04, "231"] })) {
  const box = [x0, y0, x1, y1], B = [];
  for (const line of borders.coordinates) {
    let run = [];
    const flush = () => { if (run.length > 1) B.push(thin(run, step).map(r3)); run = []; };
    for (const p of line) (p[0] >= x0 && p[0] <= x1 && p[1] >= y0 && p[1] <= y1) ? run.push(p) : flush();
    flush();
  }
  const c = id && c10.find((f) => String(f.id) === id);
  const o = { box, land: cut(all, box, step, small), borders: B, focus: c ? cut(ringsOf(c.geometry), box, step, 0.25) : [] };
  save(name, o, `${o.land.length} land ${B.length} borders ${o.focus.length} focus`);
}

// ---- the world
const EUROPE = new Set(["Albania", "Austria", "Belgium", "Bosnia and Herz.", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Iceland",
  "Ireland", "Italy", "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg", "Macedonia", "North Macedonia", "Malta", "Moldova", "Montenegro", "Netherlands", "Norway", "Poland", "Portugal", "Romania",
  "Serbia", "Slovakia", "Slovenia", "Spain", "Sweden", "Switzerland", "United Kingdom", "Andorra", "Monaco", "San Marino", "Vatican", "N. Cyprus", "Faeroe Is.", "Isle of Man", "Jersey", "Guernsey", "Åland"]);
const w = read("countries-50m.json"), W0 = -169.5, STEP = 0.14, SMALL = 0.45;
const move = (r) => {          // a whole ring moves past +180 if its middle lies west of W0 (islands in the Bering Strait straddle it)
  const [a, , b] = span(r), wrap = b - a > 300, west = (a + b) / 2 < W0;
  return wrap ? r.map(([x, y]) => (x < -100 ? [x + 360, y] : [x, y])) : west ? r.map(([x, y]) => [x + 360, y]) : r;
};
const countries = topojson.feature(w, w.objects.countries).features.filter((f) => f.properties.name !== "Antarctica" && f.geometry).map((f) => {
  const n = f.properties.name, rings = ringsOf(f.geometry).map(move).filter((r) => { const [a, b, c, d] = span(r); return Math.max(c - a, d - b) >= SMALL; }).map((r) => thin(r, STEP).map(r3)).filter((r) => r.length > 3);
  const big = rings.slice().sort((p, q) => { const s = (r) => { const [a, b, c, d] = span(r); return (c - a) * (d - b); }; return s(q) - s(p); })[0];
  const s = big && span(big);
  const group = n === "China" ? "CHINA" : n === "United States of America" ? "USA" : n === "Canada" ? "CANADA" : EUROPE.has(n) ? "EUROPE" : "REST";
  return { name: n, group, c: s && r3([(s[0] + s[2]) / 2, (s[1] + s[3]) / 2]), rings };
}).filter((c) => c.rings.length);
const lw = topojson.feature(w, w.objects.land), lg = lw.type === "FeatureCollection" ? lw.features.map((f) => f.geometry) : [lw.geometry];
const coast = [];
for (const ring of lg.flatMap(ringsOf)) {
  const r = move(ring), [a, b, c, d] = span(r);
  if (d < -60 || Math.max(c - a, d - b) < SMALL) continue;
  let run = [];
  const flush = () => { if (run.length > 1) coast.push(thin(run, STEP).map(r3)); run = []; };
  r.forEach((p, i) => { const q = r[i - 1]; if (q && Math.abs(p[0] - 180) < 0.01 && Math.abs(q[0] - 180) < 0.01) flush(); run.push(p); });
  flush();
}
const mesh = topojson.mesh(w, w.objects.countries, (a, b) => a !== b).coordinates.map((l) => thin(move(l), STEP).map(r3));
save("world", { countries, coast, borders: mesh }, `${countries.length} countries ${coast.length} coast ${mesh.length} borders; Europe ${countries.filter((c) => c.group === "EUROPE").length}; ` + countries.filter((c) => c.group !== "EUROPE" && c.group !== "REST").map((c) => c.name));
console.log("not found:", [...EUROPE].filter((n) => !countries.some((c) => c.name === n)).join(", "));
