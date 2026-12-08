import React from "react";
import { useCurrentFrame } from "remotion";
import type { CameraSpec } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";
import { CloudSpec, Earth, R, SatModel, Satellites, SatsProps, Shard, SHELL_HIGH, SHELL_LOW, SpaceCanvas, Stars, V3, rng } from "./Space";

/** The four hits in the scenario: two in the high shell (~500 mi), two in the busy low shell (~340 mi). */
export const CLOUDS: CloudSpec[] = [
  { r: SHELL_HIGH, inc: 1.73, raan: 0.6, u0: 0.4, seed: 11, n: 2600 },
  { r: SHELL_HIGH, inc: 1.4, raan: 2.4, u0: 2.2, seed: 12, n: 2600 },
  { r: SHELL_LOW, inc: 0.93, raan: 4.1, u0: 1.2, seed: 13, n: 2200 },
  { r: SHELL_LOW, inc: 1.22, raan: 5.3, u0: 3.6, seed: 14, n: 2200 },
];

const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, s: number): V3 => [a[0] * s, a[1] * s, a[2] * s];
const norm = (a: V3): V3 => mul(a, 1 / Math.hypot(...a));
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** Local frame at a point above the Earth: up (away from Earth), east, north. */
export const localFrame = (A: V3) => {
  const up = norm(A);
  const east = norm(cross([0, 1, 0], up));
  const north = cross(up, east);
  return { up, east, north, at: (o: V3): V3 => add(A, add(add(mul(east, o[0]), mul(up, o[1])), mul(north, o[2]))) };
};

/** A close-up anchor in the low shell over the sunlit side. */
export const ANCHOR: V3 = mul(norm([-0.25, 0.15, 1]), SHELL_LOW);

/**
 * Close-up near a satellite in orbit: the Earth fills the lower frame.
 * Camera offsets are in the local frame (east, up, north) around the anchor, in scene units.
 */
export const CloseUp: React.FC<{
  d: number;
  from: V3;
  to?: V3;
  look?: V3;
  lookTo?: V3;
  fov?: number;
  anchor?: V3;
  spin0?: number;
  sats?: Omit<SatsProps, "t"> | false;
  children?: (at: (o: V3) => V3, f: number) => React.ReactNode;
}> = ({ d, from, to = from, look = [0, 0, 0], lookTo = look, fov = 40, anchor = ANCHOR, spin0 = 0.4, sats = false, children }) => {
  const f = useCurrentFrame();
  const L = localFrame(anchor);
  const c0: CameraSpec = { position: L.at(from), target: L.at(look), fov };
  const up = L.up;
  const c1: CameraSpec = { position: L.at(to), target: L.at(lookTo), fov };
  const cam = { ...camAt(c0, c1, d, f), far: 4000, up };
  const t = f / 30;
  return (
    <SpaceCanvas camera={cam}>
      <Stars />
      <Earth spin={spin0 + t * 0.004} />
      {sats ? <Satellites t={t} {...sats} /> : null}
      {children?.(L.at, f)}
    </SpaceCanvas>
  );
};

/** Shards that fly past (or burst out from) a point in the local frame. */
export const ShardField: React.FC<{ at: (o: V3) => V3; f: number; seed?: number; n?: number; center?: V3; speed?: number; burst?: number; start?: number; scale?: number; color?: string }> = ({ at, f, seed = 3, n = 60, center = [0, 0, 0], speed = 0.004, burst = 0, start = 0, scale = 0.012, color }) => {
  const list = React.useMemo(() => {
    const r = rng(seed);
    return Array.from({ length: n }, () => {
      const dir: V3 = norm([r() - 0.5, (r() - 0.5) * 0.7, r() - 0.5]);
      return { dir, v: 0.4 + r(), off: [(r() - 0.5) * 2, (r() - 0.5) * 0.6, (r() - 0.5) * 2] as V3, rot: [r() * 6, r() * 6, r() * 6] as V3, s: 0.5 + r(), hot: r() };
    });
  }, [seed, n]);
  const g = Math.max(0, f - start);
  if (burst && f < start) return null;
  return (
    <>
      {list.map((p, i) => {
        const o: V3 = burst ? add(center, mul(p.dir, g * speed * p.v)) : add(center, add(p.off, [g * speed * p.v * 6 - 1.5, 0, 0]));
        return <Shard key={i} position={at(o)} rot={[p.rot[0] + g * 0.05, p.rot[1] + g * 0.07, p.rot[2]]} scale={scale * p.s} color={color ?? (burst ? (p.hot > 0.5 ? "#e2452f" : "#d98b3a") : "#8d7a66")} />;
      })}
    </>
  );
};

export { SatModel, R };
