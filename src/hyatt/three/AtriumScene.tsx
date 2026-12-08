import React from "react";
import { useCurrentFrame } from "remotion";
import { CameraSpec, Scene3D } from "../../gimli/three/World";
import { Atrium, AtriumProps, moodOf } from "./Atrium";

type V3 = [number, number, number];
const mix = (a: V3, b: V3, t: number): V3 => [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * t) as V3;

/** Camera at frame f of a move from `from` to `to` over d frames (same easing as AtriumShot). */
export const camAt = (from: CameraSpec, to: CameraSpec, d: number, f: number): CameraSpec => {
  const t = Math.min(1, Math.max(0, f / d));
  const e = t * t * (3 - 2 * t) * 0.6 + t * 0.4;
  return { position: mix(from.position, to.position, e), target: mix(from.target, to.target, e), fov: (from.fov ?? 40) + ((to.fov ?? 40) - (from.fov ?? 40)) * e, far: 400 };
};

/** The atrium with a camera that moves from `from` to `to` over `d` frames (smooth, no holds). */
export const AtriumShot: React.FC<AtriumProps & { d: number; from: CameraSpec; to: CameraSpec }> = ({ d, from, to, ...props }) => {
  const f = useCurrentFrame();
  const cam = camAt(from, to, d, f);
  const M = moodOf(props.mood ?? "evening");
  return (
    <Scene3D camera={cam} sky={M.sky} fog={M.fog} fogRange={[60, 220]} sun={M.sun}>
      <Atrium {...props} />
    </Scene3D>
  );
};
