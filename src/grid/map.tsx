import { geoAlbers, geoContains } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";

/*
 * The contiguous US on an Albers projection, plus the three interconnections
 * (Western, Texas, Eastern), approximated by hand-drawn seams clipped to the
 * country outline. All paths are in 1920×1080 video pixels.
 */

const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const countries = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features;
const usa = countries.find((c) => c.properties.name === "United States of America")!;
const neighbors = countries.filter((c) => c.properties.name === "Canada" || c.properties.name === "Mexico");

export const projection = geoAlbers()
  .rotate([96, 0])
  .center([-0.6, 38.7])
  .parallels([29.5, 45.5])
  .scale(1650)
  .translate([960, 500]);

export const project = (lon: number, lat: number): [number, number] => projection([lon, lat]) as [number, number];

/** SVG path for a lon/lat ring, projected point by point (no spherical clipping). */
const ringPath = (ring: [number, number][]) =>
  ring.map(([lon, lat], i) => `${i ? "L" : "M"}${project(lon, lat).map((v) => v.toFixed(1)).join(",")}`).join("") + "Z";

const featurePath = (f: Feature) => {
  const g = f.geometry;
  const polys = g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : [];
  return polys
    .filter((p) => {
      // keep the lower 48 (drop Alaska, Hawaii and far islands)
      const [lon, lat] = p[0][0] as [number, number];
      return lon > -128 && lon < -60 && lat > 23 && lat < 52;
    })
    .map((p) => p.map((r) => ringPath(r as [number, number][])).join(""))
    .join("");
};

export const US_PATH = featurePath(usa);
export const NEIGHBOR_PATHS = neighbors.map((n) => {
  const g = n.geometry;
  const polys = g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : [];
  return polys.map((p) => p.map((r) => ringPath(r as [number, number][])).join("")).join("");
});

/** Western interconnection: everything west of this seam (approximate). */
export const WEST_PATH = ringPath([
  [-104.0, 50],
  [-104.0, 48.5],
  [-103.6, 45.5],
  [-102.0, 41.0],
  [-102.0, 37.0],
  [-103.0, 36.5],
  [-103.0, 32.2],
  [-104.2, 31.0],
  [-106.6, 31.6],
  [-107.0, 24],
  [-130, 24],
  [-130, 50],
]);

/** ERCOT, most of Texas (approximate). */
export const TEXAS_PATH = ringPath([
  [-103.0, 31.3],
  [-102.2, 33.4],
  [-100.0, 34.4],
  [-97.6, 33.9],
  [-95.6, 33.5],
  [-94.4, 32.4],
  [-94.0, 30.2],
  [-93.6, 28.5],
  [-96.0, 25.0],
  [-99.5, 26.0],
  [-101.4, 28.5],
  [-103.3, 28.4],
  [-104.6, 29.6],
  [-104.2, 30.8],
]);

export const PLACES: Record<string, [number, number]> = {
  Chicago: [-87.63, 41.88],
  Atlanta: [-84.39, 33.75],
  "New York": [-74.0, 40.71],
  Ohio: [-82.9, 40.0],
  Texas: [-97.7, 31.0],
  Tennessee: [-86.6, 35.9],
  Carolinas: [-80.0, 35.3],
  Denver: [-104.99, 39.74],
};

/** Deterministic pseudo-random numbers. */
export const rand = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
};

// Population centers [lon, lat, weight] for the night lights.
const CENTERS: [number, number, number][] = [
  [-74.0, 40.7, 9], [-87.6, 41.9, 6], [-118.2, 34.05, 7], [-95.4, 29.8, 4], [-96.8, 32.8, 4], [-75.2, 39.95, 4],
  [-77.0, 38.9, 4], [-84.4, 33.75, 4], [-80.2, 25.8, 4], [-71.06, 42.36, 4], [-122.4, 37.8, 4], [-83.0, 42.3, 3],
  [-112.1, 33.4, 3], [-122.3, 47.6, 3], [-93.3, 44.98, 3], [-90.2, 38.6, 2], [-117.2, 32.7, 2], [-82.5, 28.0, 2],
  [-104.99, 39.74, 2], [-76.6, 39.3, 2], [-80.0, 40.44, 2], [-81.7, 41.5, 2], [-84.5, 39.1, 2], [-86.2, 39.8, 2],
  [-94.6, 39.1, 2], [-98.5, 29.4, 2], [-97.7, 30.3, 2], [-86.8, 36.2, 2], [-80.8, 35.2, 2], [-78.6, 35.8, 1],
  [-90.1, 29.95, 1], [-85.8, 38.25, 1], [-87.9, 43.0, 1], [-115.1, 36.2, 2], [-111.9, 40.8, 1], [-122.7, 45.5, 2],
  [-121.5, 38.6, 1], [-81.4, 28.5, 1], [-73.8, 42.7, 1], [-78.9, 42.9, 1], [-77.6, 43.2, 1], [-72.7, 41.8, 1],
  [-97.5, 35.5, 1], [-95.9, 36.2, 1], [-92.3, 34.7, 1], [-90.0, 35.1, 1], [-86.8, 33.5, 1], [-82.0, 33.5, 1],
  [-81.0, 34.0, 1], [-79.9, 32.8, 1], [-76.3, 36.9, 1], [-83.9, 35.96, 1], [-85.3, 35.0, 1], [-89.4, 43.07, 1],
  [-91.5, 41.6, 1], [-96.0, 41.25, 1], [-106.6, 35.1, 1], [-110.97, 32.2, 1], [-119.8, 36.7, 1], [-116.2, 43.6, 1],
  [-100.0, 40.0, 0.6], [-99.0, 44.0, 0.4], [-108.0, 44.0, 0.3], [-89.0, 32.0, 0.8], [-85.0, 44.0, 0.8], [-75.0, 44.0, 0.5],
];

export type Light = { x: number; y: number; r: number; lon: number; lat: number; grid: "west" | "texas" | "east" };

const westRing: [number, number][] = [
  [-104.0, 50], [-104.0, 48.5], [-103.6, 45.5], [-102.0, 41.0], [-102.0, 37.0], [-103.0, 36.5], [-103.0, 32.2], [-104.2, 31.0], [-106.6, 31.6], [-107.0, 24], [-130, 24], [-130, 50],
];
const texasRing: [number, number][] = [
  [-103.0, 31.3], [-102.2, 33.4], [-100.0, 34.4], [-97.6, 33.9], [-95.6, 33.5], [-94.4, 32.4], [-94.0, 30.2], [-93.6, 28.5], [-96.0, 25.0], [-99.5, 26.0], [-101.4, 28.5], [-103.3, 28.4], [-104.6, 29.6], [-104.2, 30.8],
];
const inRing = (ring: [number, number][], lon: number, lat: number) => {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
};
export const gridOf = (lon: number, lat: number): Light["grid"] =>
  inRing(texasRing, lon, lat) ? "texas" : inRing(westRing, lon, lat) ? "west" : "east";

/** City lights scattered around population centers, inside the US only. */
export const LIGHTS: Light[] = (() => {
  const r = rand(7);
  const out: Light[] = [];
  const total = CENTERS.reduce((s, c) => s + c[2], 0);
  let guard = 0;
  while (out.length < 1400 && guard++ < 20000) {
    // pick a center by weight, or a uniform rural point
    let lon: number;
    let lat: number;
    if (r() < 0.82) {
      let k = r() * total;
      let c = CENTERS[0];
      for (const cc of CENTERS) {
        k -= cc[2];
        if (k <= 0) {
          c = cc;
          break;
        }
      }
      const spread = 0.35 + 0.5 * Math.sqrt(c[2]) * r();
      const a = r() * Math.PI * 2;
      const d = spread * Math.sqrt(-2 * Math.log(1 - r() * 0.999)) * 0.6;
      lon = c[0] + Math.cos(a) * d * 1.3;
      lat = c[1] + Math.sin(a) * d;
    } else {
      lon = -124 + r() * 57;
      lat = 25 + r() * 24;
    }
    if (!geoContains(usa, [lon, lat])) continue;
    const [x, y] = project(lon, lat);
    out.push({ x, y, lon, lat, r: 1 + r() * 2.2, grid: gridOf(lon, lat) });
  }
  return out;
})();
