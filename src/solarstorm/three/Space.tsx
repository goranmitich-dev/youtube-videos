import { Line } from "@react-three/drei";
import { geoEquirectangular, geoPath } from "d3-geo";
import React, { useMemo } from "react";
import * as THREE from "three";
import { feature } from "topojson-client";
import land110 from "world-atlas/land-110m.json";
import { Dots, rng, SpaceCanvas, Stars } from "../../orbit/three/Space";
import { colors } from "../theme";

/*
 * Space scenes for the solar superstorm video: the Sun (toon sphere with a sunspot group and a white
 * flash patch), the cloud (a gold shell with a looped field inside and a field arrow), a real-coastline
 * low-poly Earth with a day/night line, field lines that can shake, aurora rings and city lights,
 * and the spacecraft (no logos, no names).
 */

export { SpaceCanvas, Stars, Dots, rng };
export type V3 = [number, number, number];
export const R = 10;
const D2R = Math.PI / 180;

/** Unit-sphere position of a longitude/latitude (degrees), times r. North is +Y; lon 0 faces +X; east is toward -Z. */
export const ll = (lon: number, lat: number, r = R): V3 => [r * Math.cos(lat * D2R) * Math.cos(lon * D2R), r * Math.sin(lat * D2R), -r * Math.cos(lat * D2R) * Math.sin(lon * D2R)];
export const norm = (v: V3): V3 => {
  const n = Math.hypot(...v) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
};
export const mul = (v: V3, k: number): V3 => [v[0] * k, v[1] * k, v[2] * k];
export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const mix = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

// =====================================================================
// The Sun
// =====================================================================

const sunMaterial = () =>
  new THREE.ShaderMaterial({
    uniforms: { t: { value: 0 }, flash: { value: 0 }, spots: { value: 1 }, spot2: { value: 0 }, quiet: { value: 0 } },
    vertexShader: `varying vec3 vP; varying vec3 vN;
      void main(){ vP = normalize(position); vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float t; uniform float flash; uniform float spots; uniform float spot2; uniform float quiet; varying vec3 vP; varying vec3 vN;
      float spot(vec3 c, float r){ return smoothstep(r*1.9, r*1.35, distance(vP, normalize(c))); }
      float core(vec3 c, float r){ return step(distance(vP, normalize(c)), r); }
      void main(){
        float limb = max(vN.z, 0.0);
        float tone = 0.72 + 0.28*smoothstep(0.0, 0.75, limb);
        float cells = sin(vP.x*34.0 + t*0.9 + sin(vP.y*9.0)*2.0)*sin(vP.y*41.0 - t*0.6 + sin(vP.z*7.0)*2.0)*sin(vP.z*37.0 + t*0.4 + sin(vP.x*8.0)*2.0);
        float band = sin(vP.y*9.0 + sin(vP.x*3.0 + t*0.15)*1.5);
        vec3 col = vec3(0.98, 0.66, 0.16);
        col = mix(col, vec3(1.0, 0.80, 0.30), step(0.10, cells)*0.4);
        col = mix(col, vec3(0.93, 0.52, 0.10), step(0.55, band)*0.35);
        col *= tone;
        // the sunspot group (object space, so it turns with the Sun)
        vec3 g = vec3(0.30, 0.30, 0.90);
        float pen = max(max(spot(g, 0.055), spot(g + vec3(0.12, -0.03, 0.0), 0.04)), max(spot(g + vec3(-0.09, 0.05, 0.0), 0.03), spot(g + vec3(0.05, 0.09, 0.0), 0.022)));
        float um = max(max(core(g, 0.055), core(g + vec3(0.12, -0.03, 0.0), 0.04)), max(core(g + vec3(-0.09, 0.05, 0.0), 0.03), core(g + vec3(0.05, 0.09, 0.0), 0.022)));
        col = mix(col, vec3(0.62, 0.30, 0.07), pen*spots);
        col = mix(col, vec3(0.20, 0.09, 0.03), um*spots);
        // a second, faint group (the next one turning into view)
        vec3 g2 = vec3(-0.80, -0.22, 0.55);
        float pen2 = max(spot(g2, 0.04), spot(g2 + vec3(0.02, 0.09, 0.05), 0.028));
        float um2 = max(core(g2, 0.04), core(g2 + vec3(0.02, 0.09, 0.05), 0.028));
        col = mix(col, vec3(0.62, 0.30, 0.07), pen2*spot2);
        col = mix(col, vec3(0.22, 0.10, 0.03), um2*spot2);
        // the flare: a white patch beside the group
        vec3 fl = normalize(g + vec3(0.03, 0.02, 0.0));
        float d = distance(vP, fl);
        float f1 = smoothstep(0.11, 0.05, d)*flash;
        float f2 = smoothstep(0.42, 0.0, d)*flash*0.55;
        col = mix(col, vec3(1.0, 0.98, 0.92), clamp(f1, 0.0, 1.0));
        col += vec3(1.0, 0.92, 0.7)*f2;
        col = mix(col, col*vec3(1.0,0.97,0.92), quiet);
        gl_FragColor = vec4(col, 1.0);
      }`,
  });

const glowMaterial = (color: string, power: number, gain: number) =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.BackSide,
    uniforms: { color: { value: new THREE.Color(color) }, k: { value: gain } },
    vertexShader: `varying vec3 vN; void main(){ vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 color; uniform float k; varying vec3 vN; void main(){ float f = pow(max(-vN.z, 0.0), ${power.toFixed(1)}); gl_FragColor = vec4(color*f*k, f*k); }`,
  });

/** The Sun: radius r at the origin. `spin` turns it (radians); `flash` 0..1 lights the white patch by the sunspot group. */
export const Sun: React.FC<{ r?: number; spin?: number; t?: number; flash?: number; spots?: number; spot2?: number; position?: V3; tilt?: number }> = ({ r = 10, spin = 0, t = 0, flash = 0, spots = 1, spot2 = 0, position = [0, 0, 0], tilt = 0.12 }) => {
  const mat = useMemo(sunMaterial, []);
  const glow = useMemo(() => glowMaterial("#ffb040", 2.4, 1.5), []);
  mat.uniforms.t.value = t;
  mat.uniforms.flash.value = flash;
  mat.uniforms.spots.value = spots;
  mat.uniforms.spot2.value = spot2;
  return (
    <group position={position}>
      <group rotation={[0, 0, tilt]}>
        <mesh material={mat} rotation={[0, spin, 0]}>
          <sphereGeometry args={[r, 96, 64]} />
        </mesh>
      </group>
      <mesh material={glow}>
        <sphereGeometry args={[r * 1.32, 64, 48]} />
      </mesh>
    </group>
  );
};

/** World position of the Sun's flare patch for a given spin and tilt (matches the shader). */
export const flareSite = (r = 10, spin = 0, tilt = 0.12): V3 => {
  const v = new THREE.Vector3(0.33, 0.32, 0.9).normalize().multiplyScalar(r);
  v.applyAxisAngle(new THREE.Vector3(0, 1, 0), spin).applyAxisAngle(new THREE.Vector3(0, 0, 1), tilt);
  return [v.x, v.y, v.z];
};

// =====================================================================
// The cloud (coronal mass ejection)
// =====================================================================

const shellMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    uniforms: { color: { value: new THREE.Color(colors.cloud) }, o: { value: 1 }, t: { value: 0 } },
    vertexShader: `varying vec3 vN; varying vec3 vP; void main(){ vP = position; vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 color; uniform float o; uniform float t; varying vec3 vN; varying vec3 vP;
      void main(){ float f = pow(1.0 - abs(vN.z), 1.6); float edge = smoothstep(0.05, 0.45, vP.y); float streak = 0.75 + 0.25*sin(vP.x*14.0 + vP.z*11.0 + t);
        float a = (0.20 + 0.8*f)*edge*streak*o; gl_FragColor = vec4(color*a*1.25, a); }`,
  });

export type CloudDir = "north" | "south" | "undecided" | "none";

/**
 * The cloud in its own frame: it travels along +Z, the shell's nose is at z = +1 (times `scale`).
 * Inside: a looped (twisted) field. `dir` adds a field arrow at the nose; `spin` (radians) turns the
 * undecided arrow.
 */
export const Cloud: React.FC<{ position?: V3; quaternion?: THREE.Quaternion; lookDir?: V3; scale?: number; opacity?: number; t?: number; dir?: CloudDir; spin?: number; loops?: number; arrow?: number; flat?: number }> = ({ position = [0, 0, 0], lookDir = [0, 0, 1], scale = 1, opacity = 1, t = 0, dir = "none", spin = 0, loops = 1, arrow = 1, flat = 1 }) => {
  const shell = useMemo(shellMaterial, []);
  shell.uniforms.o.value = opacity;
  shell.uniforms.t.value = t;
  const q = useMemo(() => new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...lookDir).normalize()), [lookDir[0], lookDir[1], lookDir[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  const helix = useMemo(() => {
    const lines: V3[][] = [];
    for (let s = 0; s < 3; s++) {
      const pts: V3[] = [];
      const n = 220;
      for (let i = 0; i <= n; i++) {
        const u = i / n;
        const a = Math.PI * (0.06 + 0.88 * u);
        const ax: V3 = [-Math.cos(a) * 0.62, 0, Math.sin(a) * 0.6 + 0.08];
        const nrm: V3 = [-Math.cos(a), 0, Math.sin(a)];
        const rr = 0.17 * Math.sin(Math.PI * u) + 0.03;
        const ph = u * Math.PI * 2 * 5 + (s * Math.PI * 2) / 3;
        pts.push([ax[0] + nrm[0] * Math.cos(ph) * rr, ax[1] + Math.sin(ph) * rr, ax[2] + nrm[2] * Math.cos(ph) * rr]);
      }
      lines.push(pts);
    }
    return lines;
  }, []);
  const arrowRot = dir === "south" ? Math.PI : dir === "undecided" ? spin : 0;
  return (
    <group position={position} quaternion={q} scale={scale}>
      <mesh material={shell} rotation={[Math.PI / 2, 0, 0]} scale={[1, 1, flat]}>
        <sphereGeometry args={[1, 64, 32, 0, Math.PI * 2, 0, 1.45]} />
      </mesh>
      <mesh material={shell} rotation={[Math.PI / 2, 0, 0]} scale={[0.8, 0.8, flat * 0.8]}>
        <sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, 1.3]} />
      </mesh>
      {loops > 0.01 ? helix.map((pts, i) => <Line key={i} points={pts} color={i === 0 ? "#fff1b8" : colors.cloud} lineWidth={i === 0 ? 3 : 2.2} transparent opacity={0.85 * loops * opacity} depthWrite={false} />) : null}
      {dir !== "none" && arrow > 0.01 ? (
        <group position={[0, 0, 0.68]} rotation={[0, 0, arrowRot]} scale={arrow * 0.75}>
          <mesh position={[0, 0, 0]}>
            <cylinderGeometry args={[0.035, 0.035, 0.5, 12]} />
            <meshBasicMaterial color={dir === "south" ? "#ff6b4a" : dir === "north" ? "#7fd3ff" : "#ffffff"} />
          </mesh>
          <mesh position={[0, 0.33, 0]}>
            <coneGeometry args={[0.1, 0.2, 16]} />
            <meshBasicMaterial color={dir === "south" ? "#ff6b4a" : dir === "north" ? "#7fd3ff" : "#ffffff"} />
          </mesh>
        </group>
      ) : null}
    </group>
  );
};

// =====================================================================
// Earth (real coastlines, low-poly)
// =====================================================================

let landMask: { data: Uint8ClampedArray; w: number; h: number } | null = null;
const mask = () => {
  if (landMask) return landMask;
  const w = 1440;
  const h = 720;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const ctx = cv.getContext("2d")!;
  const topo = land110 as unknown as Parameters<typeof feature>[0];
  const land = feature(topo, (topo as unknown as { objects: { land: Parameters<typeof feature>[1] } }).objects.land);
  const proj = geoEquirectangular().scale(w / (2 * Math.PI)).translate([w / 2, h / 2]);
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, w, h);
  ctx.fillStyle = "#fff";
  ctx.beginPath();
  geoPath(proj, ctx)(land as never);
  ctx.fill();
  landMask = { data: ctx.getImageData(0, 0, w, h).data, w, h };
  return landMask;
};
/** Is this longitude/latitude on land? */
export const isLand = (lon: number, lat: number) => {
  const m = mask();
  const x = Math.min(m.w - 1, Math.max(0, Math.floor(((lon + 180) / 360) * m.w)));
  const y = Math.min(m.h - 1, Math.max(0, Math.floor(((90 - lat) / 180) * m.h)));
  return m.data[(y * m.w + x) * 4] > 127;
};
const toLL = (x: number, y: number, z: number): [number, number] => [Math.atan2(-z, x) / D2R, Math.asin(Math.max(-1, Math.min(1, y))) / D2R];

const earthGeometry = (() => {
  let g: THREE.BufferGeometry | null = null;
  return () => {
    if (g) return g;
    const base = new THREE.IcosahedronGeometry(R, 40).toNonIndexed();
    const p = base.getAttribute("position");
    const col = new Float32Array(p.count * 3);
    const ocean = new THREE.Color("#1d4f8f");
    const deep = new THREE.Color("#143a72");
    const landC = new THREE.Color("#4f9a55");
    const dry = new THREE.Color("#b9a569");
    const ice = new THREE.Color("#e8f0f6");
    const r = rng(5);
    for (let i = 0; i < p.count; i += 3) {
      let cx = 0, cy = 0, cz = 0;
      for (let k = 0; k < 3; k++) {
        cx += p.getX(i + k) / 3;
        cy += p.getY(i + k) / 3;
        cz += p.getZ(i + k) / 3;
      }
      const n = Math.hypot(cx, cy, cz);
      const [lon, lat] = toLL(cx / n, cy / n, cz / n);
      let c: THREE.Color;
      const j = r();
      if (isLand(lon, lat)) {
        if (lat > 70 || lat < -62 || (lat > 60 && lon > -58 && lon < -18)) c = ice.clone();
        else {
          // drier belts: the Sahara/Arabia, the US Southwest and Mexico, Australia, central Asia
          const dryness = (lat > 14 && lat < 34 && lon > -17 && lon < 60) || (lat > 23 && lat < 40 && lon > -118 && lon < -101) || (lat < -18 && lat > -32 && lon > 115 && lon < 145) || (lat > 35 && lat < 48 && lon > 50 && lon < 105) ? 0.75 : 0.08;
          c = landC.clone().lerp(dry, dryness).multiplyScalar(0.9 + 0.2 * j);
        }
      } else c = lat > 78 ? ice.clone() : ocean.clone().lerp(deep, j * 0.8);
      for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
    }
    base.setAttribute("color", new THREE.BufferAttribute(col, 3));
    base.computeVertexNormals();
    g = base;
    return g;
  };
})();

/** Population centers [lon, lat, weight] for the night-side lights. */
const CITIES: [number, number, number][] = [
  [-74.0, 40.7, 9], [-87.6, 41.9, 6], [-118.2, 34.05, 6], [-95.4, 29.8, 4], [-96.8, 32.8, 4], [-75.2, 39.95, 4], [-77.0, 38.9, 4], [-84.4, 33.75, 4], [-80.2, 25.8, 3], [-71.06, 42.36, 4],
  [-122.4, 37.8, 4], [-83.0, 42.3, 3], [-112.1, 33.4, 2], [-122.3, 47.6, 3], [-93.3, 44.98, 3], [-90.2, 38.6, 2], [-104.99, 39.74, 2], [-80.0, 40.44, 2], [-81.7, 41.5, 2], [-86.2, 39.8, 2],
  [-94.6, 39.1, 2], [-98.5, 29.4, 2], [-86.8, 36.2, 2], [-80.8, 35.2, 2], [-90.1, 29.95, 1], [-79.4, 43.7, 4], [-73.6, 45.5, 3], [-71.2, 46.8, 1], [-75.7, 45.4, 1], [-97.1, 49.9, 1],
  [-114.1, 51.0, 1], [-123.1, 49.3, 2], [-99.1, 19.4, 6], [-103.3, 20.7, 2], [-100.3, 25.7, 2], [-82.4, 23.1, 1], [-66.1, 18.4, 1], [-46.6, -23.5, 6], [-43.2, -22.9, 4], [-58.4, -34.6, 4],
  [-70.6, -33.4, 2], [-77.0, -12.0, 2], [-74.1, 4.7, 2], [-0.1, 51.5, 6], [2.35, 48.85, 5], [4.9, 52.4, 3], [13.4, 52.5, 3], [-3.7, 40.4, 3], [12.5, 41.9, 3], [9.2, 45.5, 3],
  [37.6, 55.75, 5], [28.97, 41.0, 4], [31.2, 30.0, 4], [3.4, 6.5, 3], [28.0, -26.2, 3], [18.4, -33.9, 1], [36.8, -1.3, 1], [51.4, 35.7, 3], [72.9, 19.1, 5], [77.2, 28.6, 5],
  [88.4, 22.6, 3], [90.4, 23.8, 3], [100.5, 13.75, 3], [106.8, -6.2, 4], [103.8, 1.35, 2], [114.1, 22.4, 4], [121.5, 31.2, 6], [116.4, 39.9, 5], [126.98, 37.57, 4], [139.7, 35.7, 7],
  [135.5, 34.7, 3], [151.2, -33.9, 2], [144.96, -37.8, 2], [174.8, -36.85, 1], [18.07, 59.3, 1], [10.75, 59.9, 1], [24.9, 60.2, 1], [30.3, 59.9, 2], [-9.1, 38.7, 1], [21.0, 52.2, 2],
];
const cityDots = (() => {
  let cache: V3[] | null = null;
  return () => {
    if (cache) return cache;
    const r = rng(11);
    const out: V3[] = [];
    for (const [lon, lat, w] of CITIES) {
      const n = Math.round(w * 16);
      for (let i = 0; i < n; i++) {
        const a = r() * Math.PI * 2;
        const d = Math.pow(r(), 0.8) * (1.2 + w * 0.42);
        const lo = lon + (Math.cos(a) * d) / Math.max(0.3, Math.cos(lat * D2R));
        const la = lat + Math.sin(a) * d;
        if (isLand(lo, la)) out.push(ll(lo, la, 1));
      }
    }
    cache = out;
    return out;
  };
})();

const atmoMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.FrontSide,
    uniforms: { color: { value: new THREE.Color("#7fd3ff") }, sun: { value: new THREE.Vector3(1, 0, 0) }, swell: { value: 0 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vW;
      void main(){ vec4 wp = modelMatrix*vec4(position,1.0); vW = normalize(wp.xyz); vN = normalize(normalMatrix*normal); vec4 mv = viewMatrix*wp; vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 color; uniform vec3 sun; uniform float swell; varying vec3 vN; varying vec3 vV; varying vec3 vW;
      void main(){ float f = pow(1.0 - max(dot(vN, vV), 0.0), 3.0 - 1.2*swell); float day = 0.25 + 0.75*smoothstep(-0.35, 0.4, dot(vW, sun)); gl_FragColor = vec4(color*f*day*(1.4 + swell), f*day); }`,
  });

/** Field lines of Earth's dipole (thin blue), in the planet's frame; `shake` 0..1 makes them shiver. */
export const FieldLines: React.FC<{ shake?: number; t?: number; opacity?: number; color?: string; shells?: number[]; n?: number; width?: number }> = ({ shake = 0, t = 0, opacity = 0.5, color = "#63c3ff", shells = [2.3, 3.6], n = 6, width = 1.6 }) => {
  const lines = useMemo(() => {
    const out: V3[][] = [];
    shells.forEach((L, si) => {
      for (let k = 0; k < n; k++) {
        const lon = (k / n) * Math.PI * 2 + si * 0.3;
        const pts: V3[] = [];
        const lam0 = Math.acos(Math.sqrt(1 / L));
        for (let i = 0; i <= 60; i++) {
          const lam = -lam0 + (2 * lam0 * i) / 60;
          const wob = shake * 0.06 * Math.sin(t * 9 + i * 0.7 + k * 1.9 + si) * Math.cos(lam) * L;
          const rr = R * (L * Math.cos(lam) ** 2 + wob);
          pts.push([rr * Math.cos(lam) * Math.cos(lon), rr * Math.sin(lam), rr * Math.cos(lam) * Math.sin(lon)]);
        }
        out.push(pts);
      }
    });
    return out;
  }, [shake > 0 ? t : 0, shake, n, shells.join(",")]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <group rotation={[0, 0, -0.17]}>
      {lines.map((pts, i) => (
        <Line key={i} points={pts} color={color} lineWidth={width} transparent opacity={opacity} depthWrite={false} />
      ))}
    </group>
  );
};

const auroraMaterial = () =>
  new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    uniforms: { o: { value: 1 }, t: { value: 0 }, red: { value: 0.5 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float o; uniform float t; uniform float red; varying vec2 vUv;
      void main(){ float rays = 0.6 + 0.4*sin(vUv.x*160.0 + t*1.7)*sin(vUv.x*43.0 - t); float a = sin(vUv.y*3.14159)*rays*o;
        vec3 c = mix(vec3(0.25, 0.95, 0.5), vec3(0.95, 0.25, 0.25), smoothstep(0.35, 0.95, vUv.y)*red); gl_FragColor = vec4(c*a*2.2, a); }`,
  });

/** An aurora ring around the (tilted) magnetic pole at magnetic latitude `lat` degrees; `south` adds the southern ring. */
export const AuroraRing: React.FC<{ lat: number; o?: number; t?: number; red?: number; south?: boolean; h?: number }> = ({ lat, o = 1, t = 0, red = 0.5, south = true, h = 1.1 }) => {
  const mat = useMemo(auroraMaterial, []);
  mat.uniforms.o.value = o;
  mat.uniforms.t.value = t;
  mat.uniforms.red.value = red;
  if (o < 0.01) return null;
  const rr = R * 1.02 * Math.cos(lat * D2R);
  const y = R * 1.02 * Math.sin(lat * D2R);
  const tilt = (90 - lat) * D2R;
  return (
    // magnetic pole tipped toward North America (about 80° W)
    <group rotation={[0, (80 * Math.PI) / 180 + Math.PI / 2, 0]}>
      <group rotation={[-0.17, 0, 0]}>
        {(south ? [1, -1] : [1]).map((s) => (
          <mesh key={s} position={[0, s * (y + (h / 2) * Math.cos(tilt)), 0]} material={mat} scale={[1, s, 1]}>
            <cylinderGeometry args={[rr + h * Math.sin(tilt) * 0.5 + 0.02, rr, h, 96, 1, true]} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

/**
 * The planet. `spin` turns it about its axis (radians; 0 puts longitude 0 on +X). `sun` is the direction to the Sun.
 * Lights show on the night side. Children are drawn in the planet's rotating frame (use ll()).
 */
export const Earth: React.FC<{ spin?: number; lights?: number; sun?: V3; swell?: number; dark?: (lon: number, lat: number) => number; children?: React.ReactNode }> = ({ spin = 0, lights = 1, sun = [1, 0.1, 0.3], swell = 0, dark, children }) => {
  const geom = earthGeometry();
  const atmo = useMemo(atmoMaterial, []);
  const sunV = useMemo(() => new THREE.Vector3(...sun).normalize(), [sun[0], sun[1], sun[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  atmo.uniforms.sun.value = sunV;
  atmo.uniforms.swell.value = swell;
  const [pos, col] = useMemo(() => {
    const sites = cityDots();
    const pos = new Float32Array(sites.length * 3);
    const col = new Float32Array(sites.length * 3);
    const c = new THREE.Color("#ffc46b");
    sites.forEach((v, i) => {
      const x = v[0] * Math.cos(spin) + v[2] * Math.sin(spin);
      const z = -v[0] * Math.sin(spin) + v[2] * Math.cos(spin);
      const y = v[1];
      pos.set([x * R * 1.004, y * R * 1.004, z * R * 1.004], i * 3);
      const night = Math.max(0, Math.min(1, (-(x * sunV.x + y * sunV.y + z * sunV.z) - 0.05) * 4));
      let b = 1.35 * night * lights * (0.55 + (0.45 * ((i * 37) % 10)) / 10);
      if (dark) {
        const [lon, lat] = toLL(v[0], v[1], v[2]);
        b *= 1 - dark(lon, lat);
      }
      col.set([c.r * b, c.g * b, c.b * b], i * 3);
    });
    return [pos, col];
  }, [spin, lights, sunV, dark]);
  return (
    <group>
      <group rotation={[0, spin, 0]}>
        <mesh geometry={geom}>
          <meshStandardMaterial vertexColors flatShading roughness={0.9} metalness={0} />
        </mesh>
        {children}
      </group>
      {lights > 0 ? <Dots pos={pos} col={col} size={3.6} additive /> : null}
      <mesh material={atmo}>
        <sphereGeometry args={[R * (1.035 + 0.035 * swell), 96, 64]} />
      </mesh>
    </group>
  );
};

/** Spin (radians) that brings a longitude to face a direction in the XZ plane (default: toward +Z, the usual camera side). */
export const spinFor = (lon: number, toward: V3 = [0, 0, 1]) => Math.atan2(toward[0], toward[2]) - Math.atan2(Math.cos(lon * D2R), -Math.sin(lon * D2R));

// =====================================================================
// Satellites in orbit as points (for the "thousands of orbit dots" shots)
// =====================================================================

export type Orb = { r: number; inc: number; raan: number; u: number; k: number };
export const ORBS: Orb[] = (() => {
  const r = rng(21);
  const out: Orb[] = [];
  for (let i = 0; i < 3200; i++) {
    const shell = r();
    out.push({ r: R * (shell < 0.7 ? 1.085 + r() * 0.02 : 1.12 + r() * 0.08), inc: (shell < 0.7 ? 53 : 40 + r() * 58) * D2R, raan: r() * Math.PI * 2, u: r() * Math.PI * 2, k: r() });
  }
  return out;
})();
export const orbPos = (o: Orb, t: number, dr = 0): V3 => {
  const a = o.u + t * 0.11 * Math.pow((R * 1.1) / o.r, 1.5);
  const x = Math.cos(a);
  const y = Math.sin(a);
  const ci = Math.cos(o.inc);
  const si = Math.sin(o.inc);
  const cr = Math.cos(o.raan);
  const sr = Math.sin(o.raan);
  const rr = o.r + dr;
  return [rr * (cr * x - sr * ci * y), rr * (si * y), rr * (-sr * x - cr * ci * y)];
};

/**
 * Orbit dots. `climb` 0..1: the fraction `half` of them brighten (a thruster puff) and rise. `safe` 0..1 dims a share to
 * amber (safe mode); `lost` 0..1 fades a few out.
 */
export const OrbitDots: React.FC<{ t: number; climb?: number; half?: number; puff?: number; safe?: number; lost?: number; size?: number; fill?: number }> = ({ t, climb = 0, half = 0.48, puff = 0, safe = 0, lost = 0, size = 3, fill = 1 }) => {
  const [pos, col] = useMemo(() => {
    const list = ORBS.filter((o) => o.k < fill);
    const pos = new Float32Array(list.length * 3);
    const col = new Float32Array(list.length * 3);
    list.forEach((o, i) => {
      const mover = (i * 0.6180339) % 1 < half;
      const isSafe = (i * 0.3819) % 1 < 0.22;
      const isLost = (i * 0.7548) % 1 < 0.035;
      pos.set(orbPos(o, t, mover ? climb * 0.22 : 0), i * 3);
      let c: V3 = [0.75, 0.85, 1];
      if (mover && puff > 0) c = mix(c, [1.6, 1.3, 0.6], puff);
      if (isSafe && safe > 0) c = mix(c, [0.9, 0.55, 0.15], safe);
      if (isLost && lost > 0) c = mul(c, 1 - lost);
      col.set(c, i * 3);
    });
    return [pos, col];
  }, [t, climb, half, puff, safe, lost, fill]);
  return <Dots pos={pos} col={col} size={size} />;
};

// =====================================================================
// Spacecraft (no logos or names)
// =====================================================================

const Std: React.FC<{ color: string; metal?: number; rough?: number; emissive?: string; ei?: number }> = ({ color, metal = 0.3, rough = 0.5, emissive, ei = 0 }) => <meshStandardMaterial color={color} metalness={metal} roughness={rough} flatShading emissive={emissive ?? "#000"} emissiveIntensity={ei} />;

const Panel: React.FC<{ position: V3; size: [number, number]; rot?: V3; worn?: number }> = ({ position, size, rot = [0, 0, 0], worn = 0 }) => (
  <group position={position} rotation={rot}>
    <mesh>
      <boxGeometry args={[size[0], 0.05, size[1]]} />
      <Std color={worn > 0.5 ? "#2a3f6a" : "#2f6fd6"} metal={0.3} rough={0.35} emissive="#2f6fd6" ei={0.1 * (1 - worn)} />
    </mesh>
    {Array.from({ length: Math.max(1, Math.round(size[0] / 0.6)) - 1 }, (_, i) => (
      <mesh key={i} position={[-size[0] / 2 + (i + 1) * (size[0] / Math.max(1, Math.round(size[0] / 0.6))), 0.03, 0]}>
        <boxGeometry args={[0.03, 0.02, size[1]]} />
        <meshBasicMaterial color="#0d1833" />
      </mesh>
    ))}
  </group>
);

/**
 * A Sun-watching spacecraft with a coronagraph: a tube pointing along +Z with a small disk held in front of it
 * on a boom (the disk hides the Sun so the camera can see the cloud). `worn` 0..1 weathers it (the 30-year-old one).
 */
export const CoronagraphSat: React.FC<{ position?: V3; rotation?: V3; scale?: number; worn?: number; lookDir?: V3 }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, worn = 0, lookDir }) => {
  const q = useMemo(() => (lookDir ? new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...lookDir).normalize()) : undefined), [lookDir?.[0], lookDir?.[1], lookDir?.[2]]); // eslint-disable-line react-hooks/exhaustive-deps
  const foil = worn > 0.5 ? "#9c8450" : "#d2a94e";
  const white = worn > 0.5 ? "#b9b4a6" : "#eceff2";
  return (
    <group position={position} rotation={q ? undefined : rotation} quaternion={q} scale={scale}>
      <mesh>
        <boxGeometry args={[1.5, 1.5, 2.2]} />
        <Std color={foil} metal={0.45} rough={0.45} />
      </mesh>
      <mesh position={[0, 0, 1.35]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.42, 0.5, 1.4, 20]} />
        <Std color={white} metal={0.1} rough={0.7} />
      </mesh>
      <mesh position={[0, 0, 2.06]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.34, 0.34, 0.02, 20]} />
        <meshBasicMaterial color="#05070f" />
      </mesh>
      {/* the occulting disk on its boom */}
      <mesh position={[0.5, 0, 2.6]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.025, 0.025, 1.3, 8]} />
        <Std color="#8a919a" />
      </mesh>
      <mesh position={[0.25, 0, 3.25]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.025, 0.025, 0.5, 8]} />
        <Std color="#8a919a" />
      </mesh>
      <mesh position={[0, 0, 3.25]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.26, 0.26, 0.04, 24]} />
        <Std color="#16181d" metal={0.2} rough={0.8} />
      </mesh>
      <Panel position={[-2.6, 0, 0]} size={[3.4, 1.4]} rot={[0.5, 0, 0]} worn={worn} />
      <Panel position={[2.6, 0, 0]} size={[3.4, 1.4]} rot={[0.5, 0, 0]} worn={worn} />
      <mesh position={[0, 0.95, -0.6]} rotation={[-0.5, 0, 0]}>
        <coneGeometry args={[0.55, 0.35, 16, 1, true]} />
        <meshStandardMaterial color={white} side={THREE.DoubleSide} flatShading />
      </mesh>
      {worn > 0.5
        ? [[0.4, 0.76, 0.3], [-0.5, 0.76, -0.4], [0.76, 0.2, 0.5], [-0.76, -0.3, -0.2]].map((p, i) => (
            <mesh key={i} position={p as V3}>
              <boxGeometry args={[i < 2 ? 0.5 : 0.02, i < 2 ? 0.02 : 0.45, 0.4]} />
              <Std color={i % 2 ? "#6f6448" : "#b9a36a"} rough={0.9} metal={0} />
            </mesh>
          ))
        : null}
    </group>
  );
};

/** A small monitor spacecraft for the lookout point: a drum body with a dish, a boom with a sensor, two short panels. */
export const MonitorSat: React.FC<{ position?: V3; rotation?: V3; scale?: number; hi?: number; variant?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, hi = 0, variant = 0 }) => (
  <group position={position} rotation={rotation} scale={scale}>
    <mesh rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.8, 0.8, variant === 1 ? 0.9 : 1.2, variant === 2 ? 6 : 12]} />
      <Std color={variant === 1 ? "#cfd4da" : "#d2a94e"} metal={0.4} rough={0.45} emissive={colors.gold} ei={0.5 * hi} />
    </mesh>
    <mesh position={[0, 0, 0.85]} rotation={[-Math.PI / 2, 0, 0]}>
      <coneGeometry args={[0.6, 0.3, 20, 1, true]} />
      <meshStandardMaterial color="#eceff2" side={THREE.DoubleSide} flatShading />
    </mesh>
    <mesh position={[0, 1.5, 0]}>
      <cylinderGeometry args={[0.03, 0.03, 2.2, 8]} />
      <Std color="#8a919a" />
    </mesh>
    <mesh position={[0, 2.65, 0]}>
      <boxGeometry args={[0.22, 0.22, 0.22]} />
      <Std color="#eceff2" emissive="#7fd3ff" ei={0.9 * hi} />
    </mesh>
    <Panel position={[-1.9, 0, 0]} size={[2, 1]} />
    <Panel position={[1.9, 0, 0]} size={[2, 1]} />
  </group>
);

/** A flat-panel satellite: a thin slab with one solar wing. */
export const FlatSat: React.FC<{ position?: V3; rotation?: V3; scale?: number; wing?: number; glow?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, wing = 1, glow = 0 }) => (
  <group position={position} rotation={rotation} scale={scale}>
    <mesh>
      <boxGeometry args={[2.8, 0.11, 1.4]} />
      <Std color="#cfd4da" metal={0.5} rough={0.4} emissive="#ff8a3a" ei={glow} />
    </mesh>
    <mesh position={[0, 0.065, 0]}>
      <boxGeometry args={[2.5, 0.02, 1.1]} />
      <Std color="#3a3f4a" />
    </mesh>
    {wing > 0.02 ? <Panel position={[0, 0.1 + 1.6 * wing, -0.6]} size={[2.6, 3.2 * wing]} rot={[Math.PI / 2, 0, 0]} /> : null}
  </group>
);

/** A stack of n flat satellites, as released: `spread` 0..1 fans them out along +X. */
export const FlatStack: React.FC<{ n?: number; spread?: number; position?: V3; rotation?: V3; scale?: number; drop?: (i: number) => { dy: number; glow: number; o: number } }> = ({ n = 49, spread = 0, position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, drop }) => (
  <group position={position} rotation={rotation} scale={scale}>
    {Array.from({ length: n }, (_, i) => {
      const d = drop ? drop(i) : { dy: 0, glow: 0, o: 1 };
      if (d.o < 0.02) return null;
      const y = (i - (n - 1) / 2) * (0.24 + 0.5 * spread) + d.dy;
      const x = spread * Math.sin(i * 2.4) * 3.2;
      const z = spread * Math.cos(i * 1.7) * 2.2;
      return <FlatSat key={i} position={[x, y, z]} rotation={[spread * Math.sin(i) * 0.3, spread * i * 0.21, 0]} wing={0} glow={d.glow} scale={d.o} />;
    })}
  </group>
);

/** A toon space station: a truss with eight solar wings and a row of modules; `hi` 0..1 highlights the shelter module in gold. */
export const Station: React.FC<{ position?: V3; rotation?: V3; scale?: number; hi?: number }> = ({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, hi = 0 }) => (
  <group position={position} rotation={rotation} scale={scale}>
    <mesh>
      <boxGeometry args={[13, 0.4, 0.4]} />
      <Std color="#9aa3ad" />
    </mesh>
    {[-5.4, -3.6, 3.6, 5.4].flatMap((x) =>
      [-1, 1].map((s) => <Panel key={`${x}${s}`} position={[x, 0, s * 2.3]} size={[1.3, 3.6]} />),
    )}
    {[-1.6, 1.6].map((x) => (
      <mesh key={x} position={[x, -0.5, -1.4]} rotation={[0.5, 0, 0]}>
        <boxGeometry args={[1.2, 0.05, 2.2]} />
        <Std color="#e6e0d0" rough={0.8} metal={0} />
      </mesh>
    ))}
    {/* modules along Z under the truss */}
    {[
      { z: 2.6, l: 2.2, c: "#e3e6ea" },
      { z: 0.4, l: 2.0, c: "#d5d9de" },
      { z: -1.8, l: 2.2, c: "#e3e6ea", hi: true },
      { z: -4.0, l: 2.0, c: "#cfd4da" },
    ].map((m) => (
      <mesh key={m.z} position={[0, -0.75, m.z]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.62, 0.62, m.l, 14]} />
        <Std color={m.c} metal={0.2} rough={0.6} emissive={colors.gold} ei={m.hi ? 1.1 * hi : 0} />
      </mesh>
    ))}
    {[-1.6, 1.6].map((x) => (
      <mesh key={x} position={[x, -0.75, 0.4]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.5, 0.5, 1.8, 12]} />
        <Std color="#d5d9de" metal={0.2} rough={0.6} />
      </mesh>
    ))}
    {hi > 0.01 ? (
      <mesh position={[0, -0.75, -1.8]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.8, 0.8, 2.4, 14, 1, true]} />
        <meshBasicMaterial color={colors.gold} transparent opacity={0.28 * hi} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
    ) : null}
  </group>
);
/** Shelter-module center in the station's own frame (for labels). */
export const STATION_SHELTER: V3 = [0, -0.75, -1.8];

/** Thin streaks of air flowing past a satellite (along -X), 0..1. */
export const AirStreaks: React.FC<{ o: number; t: number; position?: V3; n?: number; len?: number; spread?: number }> = ({ o, t, position = [0, 0, 0], n = 26, len = 2.4, spread = 3 }) => {
  const seeds = useMemo(() => {
    const r = rng(3);
    return Array.from({ length: n }, () => [r(), r() * 2 - 1, r() * 2 - 1, 0.5 + r()]);
  }, [n]);
  if (o < 0.01) return null;
  return (
    <group position={position}>
      {seeds.map((s, i) => {
        const x = 7 - ((s[0] * 14 + t * 9 * s[3]) % 14);
        return <Line key={i} points={[[x, s[1] * spread, s[2] * spread], [x + len * s[3], s[1] * spread, s[2] * spread]]} color="#9fd8ff" lineWidth={2} transparent opacity={0.55 * o} depthWrite={false} />;
      })}
    </group>
  );
};
