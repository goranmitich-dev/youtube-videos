import React from "react";
import { cueFrame, shotByNumber } from "../data";
import { CloudSpec, DebrisCloud, Flash, SHELL_HIGH, SHELL_LOW, Trail, V3, cloudAt, cloudCenter } from "./Space";

const nrm = (v: V3): V3 => {
  const l = Math.hypot(...v);
  return [v[0] / l, v[1] / l, v[2] / l];
};

/** The attack, seen from one camera: launch site and the four targets (all on the visible side). */
export const ATTACK_CAM = { position: [26, 18, 32] as V3, target: [1, 1, 0] as V3, fov: 42 };
export const LAUNCH: V3 = nrm([0.62, 0.32, 0.72]).map((x) => x * 10.02) as V3;
export const HITS: CloudSpec[] = [
  cloudAt([0.15, 0.78, 0.6], SHELL_HIGH, 1.5, 41, 1500),
  cloudAt([0.95, 0.05, 0.3], SHELL_HIGH, 1.7, 42, 1500),
  cloudAt([0.35, 0.12, 0.93], SHELL_LOW, 0.95, 43, 1300),
  cloudAt([0.8, 0.55, 0.22], SHELL_LOW, 1.2, 44, 1300),
];
/** Orbital drift of the clouds is slowed so they stay in frame. */
export const DRIFT = 0.2;

/** Attack timing in frames from the start of shot 40 (the trails). */
export const attackTimes = () => {
  const s40 = shotByNumber(40).from;
  const hitHigh = cueFrame("S67:hit") + 6 - s40;
  const hitLow = cueFrame("S68:hit") + 6 - s40;
  return { s40, hitHigh, hitLow, hit: [hitHigh, hitHigh + 8, hitLow, hitLow + 8] };
};

/** Trails, flashes and new clouds at frame g (from the start of shot 40). */
export const AttackLayer: React.FC<{ g: number; t: number; spreadAfter?: number }> = ({ g, t, spreadAfter = 0 }) => {
  const { hit } = attackTimes();
  return (
    <>
      {HITS.map((c, i) => {
        const h = hit[i];
        const start = i * 5;
        const p = Math.min(1, Math.max(0, (g - start) / (h - start)));
        const at = cloudCenter(c, (h / 30) * DRIFT);
        const dt = (g - h) / 30;
        return (
          <React.Fragment key={i}>
            <Trail from={LAUNCH} to={at} p={p} opacity={g < h ? 1 : Math.max(0, 1 - (g - h) / 60)} />
            <Flash at={at} p={(g - h) / 26} scale={3.6} />
            {g > h ? <DebrisCloud c={c} t={(t * 0 + (h / 30 + dt)) * DRIFT} burst={Math.min(1, dt / 1.2)} spread={Math.min(0.12, dt * 0.012) + spreadAfter} heat={1} /> : null}
          </React.Fragment>
        );
      })}
    </>
  );
};
