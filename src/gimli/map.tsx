import { geoConicConformal, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import React, { useMemo } from "react";
import { AbsoluteFill } from "remotion";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";
import { colors } from "./theme";

/*
 * Parchment-style maps of Canada on the navy grid. `useCanadaMap(extent)` fits
 * a Lambert conformal conic projection to a lon/lat box, so the same code draws
 * the whole country (route maps) or a close-up of Manitoba (the glide map).
 */

const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const countries = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>).features;

export const MAP_W = 1920;
export const MAP_H = 1080;

export type Extent = { west: number; east: number; south: number; north: number; pad?: number };

/** Cities and places used in the video: [lon, lat]. */
export const PLACES: Record<string, [number, number]> = {
  Montreal: [-73.57, 45.5],
  Ottawa: [-75.7, 45.42],
  Edmonton: [-113.49, 53.55],
  Winnipeg: [-97.14, 49.9],
  Gimli: [-96.99, 50.63],
  "Red Lake": [-93.83, 51.02],
  Toronto: [-79.38, 43.65],
  Vancouver: [-123.12, 49.28],
};

export const useCanadaMap = (extent: Extent) =>
  useMemo(() => {
    const pad = extent.pad ?? 60;
    const box: Feature = {
      type: "Feature",
      properties: {},
      geometry: {
        type: "MultiPoint",
        // Densified edges: the conic projection bows the parallels, so corners alone undershoot.
        coordinates: Array.from({ length: 21 }, (_, i) => {
          const lon = extent.west + ((extent.east - extent.west) * i) / 20;
          return [
            [lon, extent.south],
            [lon, extent.north],
          ];
        }).flat(),
      },
    };
    const mid = (extent.west + extent.east) / 2;
    const projection = geoConicConformal()
      .parallels([49, 77])
      .rotate([-mid, 0])
      .fitExtent(
        [
          [pad, pad],
          [MAP_W - pad, MAP_H - pad],
        ],
        box,
      );
    const path = geoPath(projection);
    const shapes = countries
      .filter((c) => {
        const b = path.bounds(c);
        return b[1][0] > -400 && b[0][0] < MAP_W + 400 && b[1][1] > -400 && b[0][1] < MAP_H + 400;
      })
      .map((c) => ({ name: c.properties.name, d: path(c) ?? "" }));
    const project = (lon: number, lat: number) => projection([lon, lat]) as [number, number];
    return { shapes, project };
  }, [extent.west, extent.east, extent.south, extent.north, extent.pad]);

/** The land: Canada in parchment, its neighbors darker. Children are drawn on top in map pixels. */
export const CanadaMap: React.FC<{
  extent: Extent;
  children?: React.ReactNode;
  /** Scale and translate the whole map (for slow push-ins). */
  zoom?: number;
  focus?: [number, number];
  canadaColor?: string;
}> = ({ extent, children, zoom = 1, focus = [MAP_W / 2, MAP_H / 2], canadaColor = colors.parchment }) => {
  const { shapes } = useCanadaMap(extent);
  const tx = MAP_W / 2 - focus[0] * zoom;
  const ty = MAP_H / 2 - focus[1] * zoom;
  return (
    <AbsoluteFill>
      <svg width={MAP_W} height={MAP_H} viewBox={`0 0 ${MAP_W} ${MAP_H}`}>
        <g transform={`translate(${tx} ${ty}) scale(${zoom})`}>
          {shapes.map((s, i) => (
            <path
              key={i}
              d={s.d}
              fill={s.name === "Canada" ? canadaColor : "#8f8a76"}
              stroke={colors.ink}
              strokeWidth={1.6 / zoom}
              opacity={s.name === "Canada" ? 1 : 0.55}
            />
          ))}
          {children}
        </g>
      </svg>
    </AbsoluteFill>
  );
};
