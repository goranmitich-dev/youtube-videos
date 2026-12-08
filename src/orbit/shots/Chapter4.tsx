import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { RadarScreen } from "../diagrams";
import { ClockIcon } from "../icons";
import { OpsRoom, WarningList } from "../ops";
import { colors, fonts } from "../theme";
import { CLOUDS, CloseUp } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DebrisCloud, Flash, OrbitLine, SHELL_LOW, Station, V3, cloudAt, orbitPoint } from "../three/Space";
import { SpaceBg, TimeTag } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** 49: hour one: a tight swarm moves along its orbit, then starts to smear. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(49);
  const b = beatAt(49, 0);
  const c = cloudAt([0.3, 0.35, 0.9], SHELL_LOW, 0.95, 51, 1500);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={130} from={{ position: [10, 12, 30], target: [2, 3, 6], fov: 40 }} to={{ position: [14, 14, 34], target: [1, 2, 4], fov: 42 }} sats={{ oldDead: 0.8 }}>
        {() => <DebrisCloud c={c} t={(f / 30) * 0.35} spread={ramp(f, b - 10, d, 0.03, 0.3)} heat={0.95} />}
      </OrbitView>
      <TimeTag text="HOUR 1" from={2} />
      <TopTag from={b} size={44}>
        THE SWARM STARTS TO SPREAD
      </TopTag>
    </AbsoluteFill>
  );
};

/** 50: every fragment has a slightly different speed. */
const Shot50: React.FC = () => {
  const f = useCurrentFrame();
  const frags = React.useMemo(
    () =>
      Array.from({ length: 9 }, (_, i) => ({
        y: 260 + i * 70,
        v: [0.55, 1.2, 0.8, 1.6, 0.4, 1.05, 1.4, 0.7, 1.9][i],
      })),
    [],
  );
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {frags.map((p, i) => {
          const x = 560 + f * p.v * 4;
          const len = 90 * p.v;
          return (
            <g key={i}>
              <polygon points={`${x - 14},${p.y - 10} ${x + 10},${p.y - 14} ${x + 16},${p.y + 8} ${x - 6},${p.y + 14}`} fill={i % 2 ? colors.dead : colors.hot} />
              <line x1={x + 24} y1={p.y} x2={x + 24 + len} y2={p.y} stroke={colors.frost} strokeWidth={5} />
              <path d={`M${x + 24 + len} ${p.y - 10} L${x + 40 + len} ${p.y} L${x + 24 + len} ${p.y + 10} Z`} fill={colors.frost} />
            </g>
          );
        })}
      </svg>
      <TopTag from={4} size={48}>
        SLIGHTLY DIFFERENT SPEEDS
      </TopTag>
    </SpaceBg>
  );
};

/** 51: time-lapse: each cloud stretches into a ring around the planet. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(51);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={10} from={{ position: [8, 22, 40], target: [0, 0, 0], fov: 42 }} to={{ position: [4, 26, 46], target: [0, 0, 0], fov: 42 }} sats={{ oldDead: 0.8 }}>
        {(t) => (
          <>
            {CLOUDS.map((c, i) => (
              <DebrisCloud key={i} c={c} t={t * 3} spread={ramp(f, 6, d - 20, 0.05, 1)} heat={0.9} />
            ))}
          </>
        )}
      </OrbitView>
      <TopTag from={6} size={46}>
        CLOUD → RING AROUND THE PLANET
      </TopTag>
      <div style={{ position: "absolute", left: 90, top: 96, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.frost }}>TIME-LAPSE</div>
    </AbsoluteFill>
  );
};

const normal = (inc: number, raan: number): V3 => {
  const a = orbitPoint(1, inc, raan, 0);
  const b = orbitPoint(1, inc, raan, Math.PI / 2);
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
};

/** 52: one satellite's orbit crosses the ring twice every trip. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(52);
  const b = beatAt(52, 0);
  const ring = CLOUDS[2];
  const sat = { inc: 0.35, raan: 1.0 };
  const n1 = normal(ring.inc, ring.raan);
  const n2 = normal(sat.inc, sat.raan);
  const x: V3 = [n1[1] * n2[2] - n1[2] * n2[1], n1[2] * n2[0] - n1[0] * n2[2], n1[0] * n2[1] - n1[1] * n2[0]];
  const L = Math.hypot(...x);
  const P1: V3 = x.map((v) => (v / L) * SHELL_LOW) as V3;
  const P2: V3 = P1.map((v) => -v) as V3;
  const pulse = (k: number) => ((f + k * 30) % 60) / 60;
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={200} from={{ position: [20, 30, 30], target: [0, 0, 0], fov: 44 }} to={{ position: [14, 34, 34], target: [0, 0, 0], fov: 44 }} sats={{ oldDead: 0.6 }}>
        {(t) => (
          <>
            <DebrisCloud c={ring} t={t} spread={1} heat={0.6} />
            <OrbitLine r={SHELL_LOW} inc={sat.inc} raan={sat.raan} color={colors.sat} width={3.5} opacity={ramp(f, 6, 24)} />
            {f > 30 ? <Flash at={P1} p={pulse(0)} scale={2.6} color="#ff6b4a" /> : null}
            {f > 30 ? <Flash at={P2} p={pulse(1)} scale={2.6} color="#ff6b4a" /> : null}
          </>
        )}
      </OrbitView>
      <TopTag from={20} size={44}>
        2 CROSSINGS ON EVERY TRIP AROUND
      </TopTag>
      <Center y={790}>
        <Tag from={b} size={56} color={colors.alert}>
          ~30 TIMES A DAY
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

/** 53: the tracking radars flood with new objects. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(53, 0);
  const blips = interpolate(f, [10, b + 20], [60, 2400], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <OpsRoom blips={blips} warnings={6} red={2}>
      <TimeTag text="HOUR 2" from={2} />
      <Center y={830}>
        <Tag from={b} size={56} color={colors.dead}>
          + THOUSANDS OF NEW OBJECTS
        </Tag>
      </Center>
    </OpsRoom>
  );
};

/** 54: find → track → catalog takes days. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(54, 0);
  const steps = [
    ["FIND", at(54, "S85:found")],
    ["TRACK", at(54, "S85:tracked")],
    ["CATALOG", at(54, "S85:catalog")],
  ] as const;
  return (
    <SpaceBg>
      {steps.map(([label, a], i) => {
        const p = ramp(f, a - 6, a + 8);
        return (
          <React.Fragment key={label}>
            <div style={{ position: "absolute", left: 230 + i * 540, top: 380, width: 380, height: 160, border: `4px solid ${colors.frost}`, background: "rgba(10,20,40,0.85)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: colors.white, opacity: p, scale: String(0.9 + 0.1 * p) }}>{label}</div>
            {i < 2 ? (
              <svg width={160} height={60} style={{ position: "absolute", left: 620 + i * 540, top: 430, opacity: ramp(f, steps[i + 1][1] - 10, steps[i + 1][1]) }}>
                <line x1={10} y1={30} x2={130} y2={30} stroke={colors.gold} strokeWidth={8} />
                <path d="M126 12 L156 30 L126 48 Z" fill={colors.gold} />
              </svg>
            ) : null}
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 860, top: 600, opacity: ramp(f, b - 6, b + 6) }}>
        <ClockIcon size={200} t={f / 20} />
      </div>
      <Center y={150}>
        <Tag from={4} size={44}>
          EACH NEW PIECE
        </Tag>
      </Center>
      <div style={{ position: "absolute", left: 1090, top: 660, opacity: ramp(f, b - 6, b + 6) }}>
        <Tag from={b} size={60} color={colors.gold}>
          = DAYS
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** 55: some pieces are never found. */
const Shot55: React.FC = () => (
  <SpaceBg>
    <RadarScreen blips={2400} lost={0.35} y={570} size={620} />
    <Center y={160}>
      <Tag from={2} size={50} color={colors.alert}>
        SOME NEVER FOUND
      </Tag>
    </Center>
  </SpaceBg>
);

/** 56: collision warnings pour in. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <WarningList rows={interpolate(f, [0, shotLen(56)], [3, 22], { extrapolateRight: "clamp" })} x={460} y={180} w={1000} h={660} seed={5} />
    </SpaceBg>
  );
};

/** 57: notice: days → hours → minutes → nothing. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1, b2] = [0, 1, 2].map((i) => beatAt(57, i));
  const stage = f < b0 ? 0 : f < b1 ? 1 : f < b2 ? 2 : 3;
  const labels = ["3 DAYS", "4 HOURS", "12 MINUTES", "—"];
  const heads = ["NORMAL: DAYS OF NOTICE", "NOW: HOURS", "SOMETIMES: MINUTES", "UNTRACKED PIECES: NO WARNING"];
  const cols = [colors.ok, colors.gold, colors.alert, "#888"];
  const changeAt = [0, b0, b1, b2][stage];
  const pop = ramp(f, changeAt, changeAt + 8);
  const p = useEnter(2);
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 1100, background: "rgba(0,0,0,0.78)", border: `3px solid ${cols[stage]}`, padding: "40px 50px", textAlign: "center", opacity: p }}>
        <div style={{ fontFamily: fonts.mono, fontSize: 34, color: colors.white, letterSpacing: 3, opacity: 0.8 }}>COLLISION WARNING · TIME TO ACT</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 150, color: cols[stage], scale: String(0.9 + 0.1 * pop), marginTop: 10 }}>{labels[stage]}</div>
      </div>
      <Center y={150}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: cols[stage], letterSpacing: 3, background: "rgba(0,0,0,0.6)", padding: "8px 24px", opacity: pop }}>{heads[stage]}</div>
      </Center>
    </SpaceBg>
  );
};

/** 58: the station: shelter order; the capsule lights come on. */
const Shot58: React.FC = () => {
  const d = shotLen(58);
  const b = beatAt(58, 0);
  return (
    <AbsoluteFill>
      <CloseUp d={d} from={[0.25, 0.25, 0.5]} to={[0.2, 0.22, 0.4]} look={[0, -0.06, -0.08]} fov={48}>
        {(A, f) => <Station position={A([0, 0, 0])} rotation={[0.1, 0.5, 0]} scale={0.014} alert={0.5 + 0.5 * Math.sin(f / 5)} capsuleLight={f > b ? 1 : 0} />}
      </CloseUp>
      <TopTag from={6} size={46} color={colors.alert}>
        SHELTER IN YOUR SPACECRAFT
      </TopTag>
      <Center y={790}>
        <Tag from={b + 2} size={46} color={colors.ok}>
          BE READY TO COME HOME
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

export const CH4: Record<number, React.FC> = { 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58 };
