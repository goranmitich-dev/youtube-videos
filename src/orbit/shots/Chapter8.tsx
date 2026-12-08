import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { DecayChart } from "../diagrams";
import { CrossOut, StationIcon, TelescopeIcon } from "../icons";
import { colors } from "../theme";
import { CLOUDS } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DebrisCloud, Flash, Haze, SATS, SHELL_HIGH, Trail, V3, ground, satPos } from "../three/Space";
import { SpaceBg, TimeTag } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** Falling, glowing fragments over the chart (burn-up). */
const BurnUp: React.FC<{ p: number }> = ({ p }) => {
  const f = useCurrentFrame();
  if (p <= 0) return null;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: p }}>
      {Array.from({ length: 24 }, (_, i) => {
        const x = 360 + ((i * 97) % 260);
        const y = 360 + ((f * 6 + i * 53) % 420);
        return (
          <g key={i}>
            <line x1={x} y1={y - 40} x2={x + 6} y2={y} stroke="#ffb347" strokeWidth={4} opacity={0.6} />
            <circle cx={x + 6} cy={y} r={6} fill="#ffe2a8" />
          </g>
        );
      })}
    </svg>
  );
};

/** 90: year one and after: the 340-mile layer is dragged down and heals. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1, b2] = [0, 1, 2].map((i) => beatAt(90, i));
  return (
    <SpaceBg>
      <DecayChart low={ramp(f, b0, b1 + 30)} high={0} />
      <BurnUp p={ramp(f, b1 - 10, b1 + 10) * (1 - ramp(f, b2 + 10, b2 + 30))} />
      <TimeTag text="YEAR 1+" from={2} />
      <TopTag from={b0} size={42} color={colors.shellLow}>
        ~340 MI: THIN AIR DRAGS IT DOWN
      </TopTag>
      <div style={{ position: "absolute", left: 470, top: 640 }}>
        <Tag from={b1} size={38} color={colors.gold}>
          A FEW YEARS
        </Tag>
      </div>
      <Center y={180}>
        <Tag from={b2} size={46} color={colors.ok}>
          THIS LAYER HEALS
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 91: the 500-mile layer doesn't: decades, some for a century. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(91, 0), beatAt(91, 1)];
  return (
    <SpaceBg>
      <DecayChart low={1} high={ramp(f, 10, shotLen(91) - 10)} />
      <TopTag from={4} size={42} color={colors.shellHigh}>
        ~500 MI: IT STAYS
      </TopTag>
      <div style={{ position: "absolute", left: 900, top: 200 }}>
        <Tag from={b0} size={40} color={colors.gold}>
          DECADES
        </Tag>
      </div>
      <div style={{ position: "absolute", left: 1300, top: 200 }}>
        <Tag from={b1} size={40} color={colors.alert}>
          SOME: A CENTURY
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** The high shell filling with old debris (shots 92–94). */
const HighRing: React.FC<{ d: number; f0?: number; thick: number; from: { position: V3; target: V3; fov: number }; to: { position: V3; target: V3; fov: number }; flashes?: boolean }> = ({ d, f0 = 0, thick, from, to, flashes = false }) => (
  <OrbitView d={d} f0={f0} t0={1000} from={from} to={to} sats={{ oldDead: 1, dead: 0.25, lost: 0.6 }}>
    {(t, _c, g) => (
      <>
        {CLOUDS.slice(0, 2).map((c, i) => (
          <DebrisCloud key={i} c={c} t={t} spread={1} heat={0.1} size={2.6} />
        ))}
        <Haze t={t} amount={thick} shells={["high"]} color="#f0a040" count={11000} />
        {flashes
          ? [700, 1010, 1300, 1820, 1900].map((k, i) => <Flash key={k} at={satPos(SATS[k], 1000 + (10 + i * 20) / 30)} p={(g - 10 - i * 20) / 22} scale={2.2} color="#ffb27a" />)
          : null}
      </>
    )}
  </OrbitView>
);

/** 92: the cloud keeps feeding itself. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <HighRing d={shotLen(92)} thick={ramp(f, 0, shotLen(92), 0.5, 1.2)} flashes from={{ position: [18, 14, 34], target: [0, 0, 0], fov: 40 }} to={{ position: [20, 16, 38], target: [0, 0, 0], fov: 40 }} />
      <TopTag from={6} size={46} color={colors.dead}>
        IT KEEPS FEEDING ITSELF
      </TopTag>
    </AbsoluteFill>
  );
};

/** 93: pull far back: the ring wraps the planet. */
const Shot93: React.FC = () => (
  <AbsoluteFill>
    <HighRing d={shotLen(93) + shotLen(94)} thick={1.3} from={{ position: [12, 18, 40], target: [0, 0, 0], fov: 40 }} to={{ position: [10, 26, 64], target: [0, 0, 0], fov: 40 }} />
    <TopTag from={6} size={46} color={colors.dead}>
      THE REAL DISASTER
    </TopTag>
  </AbsoluteFill>
);

/** 94: a layer of sky nobody can use for a generation. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(94, 0), beatAt(94, 1)];
  const icons = ramp(f, b0 - 8, b0 + 6);
  return (
    <AbsoluteFill>
      <HighRing d={shotLen(93) + shotLen(94)} f0={shotLen(93)} thick={1.3} from={{ position: [12, 18, 40], target: [0, 0, 0], fov: 40 }} to={{ position: [10, 26, 64], target: [0, 0, 0], fov: 40 }} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.55)", opacity: icons }} />
      <TopTag from={6} size={44} color={colors.dead}>
        A LAYER OF SKY CLOSED FOR A GENERATION
      </TopTag>
      <div style={{ position: "absolute", left: 480, top: 380, width: 280, height: 280, opacity: icons }}>
        <StationIcon size={280} />
        <CrossOut size={280} p={ramp(f, b0 + 4, b0 + 18)} />
      </div>
      <div style={{ position: "absolute", left: 1160, top: 380, width: 280, height: 280, opacity: ramp(f, b1 - 6, b1 + 4) }}>
        <TelescopeIcon size={280} />
        <CrossOut size={280} p={ramp(f, b1 + 4, b1 + 18)} />
      </div>
      <div style={{ position: "absolute", left: 420, top: 700, width: 400, textAlign: "center" }}>
        <Tag from={b0 + 4} size={36}>
          NO NEW STATIONS
        </Tag>
      </div>
      <div style={{ position: "absolute", left: 1100, top: 700, width: 400, textAlign: "center" }}>
        <Tag from={b1 + 4} size={36}>
          NO TELESCOPES THERE
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 95: every launch to a higher orbit crosses the danger zone. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(95);
  const start = ground(0.36, 0.99, 0, 1.0);
  const end: V3 = [start[0] * 1.45 + 6, start[1] * 1.45 + 3, start[2] * 1.45 - 4];
  const p = ramp(f, 4, d - 10);
  const tip: V3 = [start[0] + (end[0] - start[0]) * p, start[1] + (end[1] - start[1]) * p, start[2] + (end[2] - start[2]) * p];
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={1000} from={{ position: [26, 20, 42], target: [0, 2, 0], fov: 40 }} to={{ position: [28, 21, 44], target: [0, 3, 0], fov: 40 }} sats={{ oldDead: 1, dead: 0.25, lost: 0.6 }}>
        {(t) => (
          <>
            <Haze t={t} amount={1.3} shells={["high"]} color="#f0a040" count={11000} />
            <Trail from={start} to={end} p={p} color="#bfeeff" width={7} />
            <Flash at={tip} p={0.3} scale={1.4} color="#ffffff" />
          </>
        )}
      </OrbitView>
      <TopTag from={6} size={44}>
        EVERY LAUNCH HIGHER HAS TO CROSS IT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 96: the attacker loses its satellites too. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(96, 0), beatAt(96, 1)];
  const theirs = React.useMemo(() => {
    const cam: V3 = [-25, 10.5, 23];
    const n = Math.hypot(...cam);
    const ok = SATS.map((s, k) => ({ s, k })).filter(({ s }) => {
      const q = satPos(s, 1100);
      return !s.big && (q[0] * cam[0] + q[1] * cam[1] + q[2] * cam[2]) / n > 9 && s.r > SHELL_HIGH * 0.95;
    });
    return [0, 1, 2, 3, 4, 5].map((i) => ok[Math.floor((i * ok.length) / 6)].k);
  }, []);
  return (
    <AbsoluteFill>
      <OrbitView d={shotLen(96)} t0={1100} from={{ position: [-24, 10, 24], target: [0, 0, 0], fov: 40 }} to={{ position: [-26, 11, 22], target: [0, 0, 0], fov: 40 }} sats={{ oldDead: 1, dead: 0.2, lost: 0.5 }}>
        {(t, _c, g) => (
          <>
            <Haze t={t} amount={1.2} shells={["high"]} color="#f0a040" count={9000} />
            {theirs.map((k, i) =>
              g < b0 + i * 8 ? <Flash key={k} at={satPos(SATS[k], t)} p={0.3} scale={3.2} color="#d7b8ff" /> : <Flash key={k} at={satPos(SATS[k], 1100 + (b0 + i * 8) / 30)} p={(g - b0 - i * 8) / 22} scale={2.4} color="#ffb27a" />,
            )}
          </>
        )}
      </OrbitView>
      <TopTag from={b0} size={44}>
        THE ATTACKER LOSES ITS SATELLITES TOO
      </TopTag>
      <Center y={790}>
        <Tag from={b1} size={52} color={colors.alert}>
          DEBRIS DOESN’T CHECK FLAGS
        </Tag>
      </Center>
      <div style={{ display: "none" }}>{f}</div>
    </AbsoluteFill>
  );
};

export const CH8: Record<number, React.FC> = { 90: Shot90, 91: Shot91, 92: Shot92, 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96 };
export const _a = at;
