import { geoMercator, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";

/*
 * Real coastlines (Natural Earth 1:50m via world-atlas) for the shipping-route map:
 * the US East Coast and the Caribbean on a Mercator projection, in 1920×1080 pixels.
 */
const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const countries = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features;

const frame: Feature = {
  type: "Feature",
  properties: {},
  geometry: { type: "MultiPoint", coordinates: [[-80, 17.6], [-62, 43.2]] },
};
export const seaProjection = geoMercator().fitExtent([[80, 300], [1840, 860]], frame);
export const seaProject = (lon: number, lat: number) => seaProjection([lon, lat]) as [number, number];
const path = geoPath(seaProjection);

export const SEA_LAND = countries.map((c) => ({ name: c.properties.name, d: path(c) ?? "" })).filter((c) => c.d.length > 0);

/** Caribbean → offshore past Cape Hatteras → around Cape Cod → Boston Harbor (lon, lat). */
const ROUTE: [number, number][] = [
  [-74.0, 20.6],
  [-73.2, 23.5],
  [-73.6, 28],
  [-74.3, 33],
  [-73.2, 37.5],
  [-70.0, 40.4],
  [-69.6, 41.6],
  [-70.15, 42.25],
  [-70.9, 42.34],
];
const pts = ROUTE.map(([a, b]) => seaProject(a, b));
/** Smooth path through the waypoints (Catmull-Rom as cubic Béziers). */
export const ROUTE_PATH = (() => {
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d;
})();
export const BOSTON = seaProject(-71.05, 42.36);
