// Bakes the coastline of Great Britain and its neighbors for opsroom.py's network wall, from Natural Earth 1:10m
// (node_modules/world-atlas): node blender/gpsdown/data/bake_gb.mjs  ->  blender/gpsdown/data/gb.json
// {"gb": [[lon, lat] rings of the United Kingdom], "other": [rings of Ireland and the near continent]}
import {readFileSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {dirname, join} from 'node:path';
const {feature} = createRequire(import.meta.url)('topojson-client');
const here = dirname(fileURLToPath(import.meta.url));
const topo = JSON.parse(readFileSync(join(here, '../../../node_modules/world-atlas/countries-10m.json'), 'utf8'));
const out = {gb: [], other: []}, box = [-11.5, 49, 4.5, 61.2];
for (const f of feature(topo, topo.objects.countries).features) {
  const n = f.properties.name, key = n === 'United Kingdom' ? 'gb' : ['Ireland', 'France', 'Belgium', 'Netherlands', 'Isle of Man'].includes(n) ? 'other' : null;
  if (!key) continue;
  for (const poly of f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates) {
    const r = poly[0], xs = r.map((p) => p[0]), ys = r.map((p) => p[1]);
    const w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
    if (Math.max(...xs) < box[0] || Math.min(...xs) > box[2] || Math.max(...ys) < box[1] || Math.min(...ys) > box[3] || w * h < 0.004) continue;
    out[key].push(r.map((p) => p.map((v) => +v.toFixed(3))));
  }
}
writeFileSync(join(here, 'gb.json'), JSON.stringify(out));
console.log(Object.entries(out).map(([k, v]) => `${k} ${v.length} rings ${v.flat().length} points`));
