import { geoConicConformal, geoPath } from "d3-geo";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import React from "react";
import { AbsoluteFill } from "remotion";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";
import world from "world-atlas/countries-50m.json";
import { colors, fonts } from "./theme";

/*
 * Parchment-style Baltic map. Modern borders are merged into 1620s blocs
 * (approximate): Sweden held Finland and Estonia; Poland–Lithuania covered
 * today's Poland, Lithuania and Belarus.
 */

const topo = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>;
const countries = (feature(topo, topo.objects.countries) as FeatureCollection<Geometry, { name: string }>)
  .features;

export const MAP_W = 1920;
export const MAP_H = 1080;

const frame: Feature = {
  type: "Feature",
  properties: {},
  geometry: {
    type: "MultiPoint",
    coordinates: [
      [8.5, 53.2],
      [31.5, 53.2],
      [31.5, 65.8],
      [8.5, 65.8],
    ],
  },
};

const projection = geoConicConformal()
  .parallels([55, 63])
  .rotate([-19, 0])
  .fitExtent(
    [
      [60, 60],
      [MAP_W - 60, MAP_H - 60],
    ],
    frame,
  );
const path = geoPath(projection);

/** Project [lon, lat] to map pixels. */
export const project = (lon: number, lat: number): [number, number] =>
  projection([lon, lat]) as [number, number];

const SWEDEN = ["Sweden", "Finland", "Estonia"];
const POLAND_LITHUANIA = ["Poland", "Lithuania", "Belarus"];

const shapes = countries
  .filter((c) => {
    const b = path.bounds(c);
    return b[1][0] > -200 && b[0][0] < MAP_W + 200 && b[1][1] > -200 && b[0][1] < MAP_H + 200;
  })
  .map((c) => ({
    name: c.properties.name,
    d: path(c) ?? "",
    bloc: SWEDEN.includes(c.properties.name)
      ? ("sweden" as const)
      : POLAND_LITHUANIA.includes(c.properties.name)
        ? ("poland" as const)
        : null,
  }));

export const PLACES = {
  stockholm: project(18.07, 59.33),
  riga: project(24.1, 56.95),
  gulfOfRiga: project(23.3, 57.7),
  pillau: project(19.9, 54.65),
  danzig: project(18.65, 54.35),
  balticCenter: project(19.6, 57.2),
};

export const BLOC_COLORS = {
  sweden: colors.swedenBlue,
  poland: colors.red,
};

/**
 * The map itself. `light` (0..1 per bloc) fades the bloc colors in.
 * `view` zooms: scale around a map point.
 */
export const BalticMap: React.FC<{
  light?: { sweden?: number; poland?: number };
  view?: { cx: number; cy: number; scale: number };
  children?: React.ReactNode;
  showLabels?: boolean;
}> = ({ light = {}, view, children, showLabels = true }) => {
  const v = view ?? { cx: MAP_W / 2, cy: MAP_H / 2, scale: 1 };
  const transform = `translate(${MAP_W / 2} ${MAP_H / 2}) scale(${v.scale}) translate(${-v.cx} ${-v.cy})`;
  const s = (n: number) => n / v.scale; // keep strokes and text a constant size on screen
  return (
    <AbsoluteFill style={{ background: "#9fb4b3" }}>
      <svg width={MAP_W} height={MAP_H} viewBox={`0 0 ${MAP_W} ${MAP_H}`}>
        <defs>
          <pattern id="sea-lines" width="24" height="24" patternUnits="userSpaceOnUse">
            <path d="M0 12 Q6 8 12 12 T24 12" fill="none" stroke="#8aa3a2" strokeWidth={1.2} />
          </pattern>
        </defs>
        <rect width={MAP_W} height={MAP_H} fill="#a3b8b6" />
        <rect width={MAP_W} height={MAP_H} fill="url(#sea-lines)" opacity={0.6} />
        <g transform={transform}>
          {shapes.map((c) => (
            <path key={c.name} d={c.d} fill={colors.parchment} stroke="#8c7f5f" strokeWidth={s(1.2)} />
          ))}
          {shapes
            .filter((c) => c.bloc)
            .map((c) => (
              <path
                key={`${c.name}-bloc`}
                d={c.d}
                fill={BLOC_COLORS[c.bloc!]}
                opacity={0.55 * (light[c.bloc!] ?? 0)}
                stroke={BLOC_COLORS[c.bloc!]}
                strokeWidth={s(2)}
              />
            ))}
          {showLabels ? (
            <g fontFamily={fonts.serif} fill={colors.ink} textAnchor="middle">
              <text x={project(15.5, 62.3)[0]} y={project(15.5, 62.3)[1]} fontSize={s(46)} fontWeight={700} letterSpacing={s(8)} opacity={0.35 + 0.65 * (light.sweden ?? 0)}>
                SWEDEN
              </text>
              <text x={project(26.5, 55.4)[0]} y={project(26.5, 55.4)[1]} fontSize={s(40)} fontWeight={700} letterSpacing={s(6)} opacity={0.35 + 0.65 * (light.poland ?? 0)}>
                POLAND–LITHUANIA
              </text>
              <text x={PLACES.balticCenter[0]} y={PLACES.balticCenter[1]} fontSize={s(34)} fontStyle="italic" fontWeight={500} letterSpacing={s(6)} fill="#3d5b63">
                BALTIC SEA
              </text>
            </g>
          ) : null}
          {children}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** City dot with a serif name. Sizes are divided by `scale` so they stay constant on screen. */
export const City: React.FC<{ at: [number, number]; name: string; scale?: number; dx?: number; dy?: number; opacity?: number }> = ({
  at,
  name,
  scale = 1,
  dx = 16,
  dy = -12,
  opacity = 1,
}) => (
  <g opacity={opacity}>
    <circle cx={at[0]} cy={at[1]} r={9 / scale} fill={colors.ink} stroke={colors.parchment} strokeWidth={3 / scale} />
    <text x={at[0] + dx / scale} y={at[1] + dy / scale} fontFamily={fonts.serif} fontWeight={700} fontSize={30 / scale} fill={colors.ink}>
      {name}
    </text>
  </g>
);

/** Little ship icon (side view), centered on (0,0), about 40 px wide at scale 1. */
export const ShipIcon: React.FC<{ x: number; y: number; size?: number; color?: string; rotate?: number; opacity?: number }> = ({
  x,
  y,
  size = 1,
  color = colors.ink,
  rotate = 0,
  opacity = 1,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rotate}) scale(${size})`} opacity={opacity}>
    <path d="M-20 2 L20 2 L14 10 L-16 10 Z" fill={color} />
    <path d="M-2 0 L-2 -22 L12 -4 Z" fill={colors.white} stroke={color} strokeWidth={1.5} />
    <path d="M-5 0 L-5 -18 L-16 -3 Z" fill={colors.white} stroke={color} strokeWidth={1.5} />
  </g>
);
