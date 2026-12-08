import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { MissileIcon, SatIcon, StationIcon } from "../icons";
import { colors, fonts } from "../theme";
import { CLOUDS, CloseUp } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DebrisCloud, Flash, OrbitLine, SatModel, SHELL_LOW, V3, cloudAt, cloudCenter } from "../three/Space";
import { BigStat, HappenedTag, HeadlineCard, SpaceBg } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

export const CAM_WIDE = { position: [0, 9, 44] as V3, target: [0, 0, 0] as V3, fov: 40 };
export const CAM_NIGHT = { position: [26, 5, -30] as V3, target: [0, -1, 0] as V3, fov: 40 };
/** A spot on the night side where the "red point" blinks. */
export const LAUNCH_SITE: V3 = (() => {
  const v: V3 = [0.62, 0.12, -0.78];
  const n = Math.hypot(...v);
  return v.map((x) => (x / n) * 10.05) as V3;
})();

/** Speed bars: bullet vs satellite. */
export const SpeedBars: React.FC<{ from: number }> = ({ from }) => {
  const f = useCurrentFrame();
  const p = useEnter(from);
  const a = ramp(f, from + 4, from + 22);
  const b = ramp(f, from + 14, from + 50);
  const row = (label: string, value: string, w: number, color: string) => (
    <div style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: 18 }}>
      <div style={{ width: 260, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, textAlign: "right" }}>{label}</div>
      <div style={{ width: 1000 * w, height: 38, background: color }} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color }}>{value}</div>
    </div>
  );
  return (
    <div style={{ position: "absolute", left: 160, top: 760, opacity: p, background: "rgba(0,0,0,0.6)", padding: "22px 30px 6px", border: "1px solid rgba(255,255,255,0.2)" }}>
      {row("BULLET", "~1,700 MPH", 0.1 * a, colors.gold)}
      {row("SATELLITE", "~17,000 MPH", Math.max(0.001, 1.0 * b), colors.frost)}
    </div>
  );
};

/** 1: Earth fades up from black; the shell ring appears. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(1) + shotLen(2);
  const b = beatAt(1, 0);
  return (
    <AbsoluteFill>
      <OrbitView d={d} from={{ position: [-4, 6, 56], target: [0, 0, 0], fov: 40 }} to={CAM_WIDE} sats={{ fill: 0.02 }}>
        {() => <OrbitLine r={SHELL_LOW} inc={0.25} raan={0.3} color={colors.shellLow} opacity={0.8 * ramp(f, b - 6, b + 14)} width={2.5} />}
      </OrbitView>
      <AbsoluteFill style={{ background: "#000", opacity: 1 - ramp(f, 0, 30) }} />
      <TopTag from={b + 2} color={colors.shellLow}>
        ~200 MI UP / 320 KM
      </TopTag>
    </AbsoluteFill>
  );
};

/** 2: the shell fills with satellites; the speed comparison. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(1) + shotLen(2);
  return (
    <AbsoluteFill>
      <OrbitView d={d} from={{ position: [-4, 6, 56], target: [0, 0, 0], fov: 40 }} to={CAM_WIDE} f0={shotLen(1)} sats={{ fill: interpolate(f, [0, 70], [0.02, 1], { extrapolateRight: "clamp" }), oldDead: 0 }}>
        {(_t, _c, _ff) => <OrbitLine r={SHELL_LOW} inc={0.25} raan={0.3} color={colors.shellLow} opacity={0.8 * (1 - ramp(f, 20, 60))} width={2.5} />}
      </OrbitView>
      <TopTag from={6} color={colors.white}>
        15,000+ WORKING SATELLITES
      </TopTag>
      <SpeedBars from={beatAt(2, 0) - 4} />
    </AbsoluteFill>
  );
};

/** The night side with a red point blinking on the ground. */
export const NightRedPoint: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const blink = 0.5 + 0.5 * Math.sin((f - 30) / 5);
  return (
    <OrbitView d={d} from={CAM_NIGHT} to={{ position: [22, 4, -26], target: [0, -0.5, 0], fov: 38 }} sats={{ oldDead: 0 }}>
      {() => <Flash at={LAUNCH_SITE} p={f < 25 ? 0 : 0.2 + 0.25 * blink} scale={2.4} color="#ff3b2e" />}
    </OrbitView>
  );
};

/** 3: the night side; a red point blinks on the ground. */
const Shot3: React.FC = () => <NightRedPoint d={shotLen(3)} />;

/** 4: close-up: a satellite's lights go dark and it starts to tumble. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(4);
  const hit = 22;
  const dead = ramp(f, hit, hit + 10);
  const tumble = Math.max(0, f - hit);
  return (
    <AbsoluteFill>
      <CloseUp d={d} from={[0.18, 0.3, 0.5]} to={[0.12, 0.24, 0.4]} look={[0, -0.12, -0.2]} fov={50}>
        {(A, ff) => (
          <>
            <SatModel position={A([0, 0, 0])} rotation={[0.3 + tumble * 0.012, 0.5 + tumble * 0.02, tumble * 0.006]} scale={0.045} dead={dead} />
            <Flash at={A([0.03, 0.02, 0.02])} p={(ff - hit) / 14} scale={0.25} />
          </>
        )}
      </CloseUp>
      <TopTag from={6} color={colors.dead}>
        + HOURS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 5: a red debris swarm blooms and starts to spread. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(5);
  const t0 = 0;
  const c = cloudAt([0.3, 0.45, 0.85], SHELL_LOW, 0.95, 31, 1400);
  const hitAt = cloudCenter(c, (8 / 30) * 0.25);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={t0} from={{ position: [12, 14, 30], target: [-2, 2, 6], fov: 40 }} to={{ position: [16, 16, 36], target: [0, 1, 4], fov: 42 }} sats={{ oldDead: 0.7 }}>
        {(t) => (
          <>
            <DebrisCloud c={c} t={(t - t0) * 0.25} spread={ramp(f, 8, d, 0, 0.32)} burst={ramp(f, 8, 40)} heat={1} />
            <Flash at={hitAt} p={(f - 6) / 20} scale={3.5} />
          </>
        )}
      </OrbitView>
      <TopTag from={6} color={colors.hot}>
        + DAYS
      </TopTag>
    </AbsoluteFill>
  );
};

/** The planet wrapped in old debris rings (the long-term picture). */
export const RingedEarth: React.FC<{ d: number; from: { position: V3; target: V3; fov: number }; to?: { position: V3; target: V3; fov: number }; heat?: number; t0?: number; dead?: number; haze?: number }> = ({ d, from, to, heat = 0.15, t0 = 40, dead = 0.55, haze = 0.9 }) => (
  <OrbitView d={d} t0={t0} from={from} to={to} sats={{ dead, lost: 0.3 }} haze={haze}>
    {(t) => (
      <>
        {CLOUDS.map((c, i) => (
          <DebrisCloud key={i} c={c} t={t} spread={1} heat={heat} size={2.4} />
        ))}
      </>
    )}
  </OrbitView>
);

/** 6: pull far back: the planet wrapped in debris rings; "closed for a generation". */
const Shot6: React.FC = () => {
  const d = shotLen(6);
  const b = beatAt(6, 0);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <RingedEarth d={d} from={{ position: [6, 10, 34], target: [0, 0, 0], fov: 42 }} to={{ position: [10, 16, 58], target: [0, 1, 0], fov: 40 }} />
      <TopTag from={6} color={colors.dead}>
        + YEARS
      </TopTag>
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.45)", opacity: ramp(f, b - 8, b + 8) }} />
      <BigStat value="CLOSED" caption="FOR A GENERATION" from={b - 4} y={470} size={150} color={colors.dead} />
    </AbsoluteFill>
  );
};

/** 7: "This hasn't happened. Not yet." */
const Shot7: React.FC = () => {
  const b = beatAt(7, 0);
  const p = useEnter(2, 200, 16);
  const q = useEnter(b - 2, 200, 16);
  return (
    <SpaceBg>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", paddingBottom: 80 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.white, opacity: p }}>This hasn’t happened.</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.dead, opacity: q, marginTop: 10 }}>Not yet.</div>
      </AbsoluteFill>
    </SpaceBg>
  );
};

/** One evidence slot in the 2×2 grid. */
const Slot: React.FC<{ x: number; y: number; on: number; label: string; children: React.ReactNode }> = ({ x, y, on, label, children }) => {
  const f = useCurrentFrame();
  const p = ramp(f, on, on + 14);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 760, height: 330, border: "3px dashed rgba(255,255,255,0.25)", background: `rgba(10,16,34,${0.5 + 0.4 * p})` }}>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap: 30, opacity: p, paddingBottom: 60 }}>{children}</div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 26, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 2, color: colors.white, opacity: p }}>{label}</div>
      {f >= on ? (
        <div style={{ position: "absolute", top: -22, right: 18 }}>
          <HappenedTag text="REAL" from={on + 6} style={{ fontSize: 24, padding: "4px 12px" }} />
        </div>
      ) : null}
    </div>
  );
};

/** 8: every step already happened: four evidence slots. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const B = [0, 1, 2, 3].map((i) => beatAt(8, i));
  const fly = (on: number) => ramp(f, on + 6, on + 30);
  return (
    <SpaceBg>
      <TopTag from={4} top={70} size={46}>
        EVERY STEP ALREADY HAS
      </TopTag>
      <Slot x={170} y={190} on={B[0]} label="2007 · 2021 · MISSILE HITS SATELLITE">
        <MissileIcon size={190} style={{ rotate: "45deg", translate: `${-60 + 60 * fly(B[0])}px ${60 - 60 * fly(B[0])}px` }} />
        <SatIcon size={210} broken={ramp(f, B[0] + 24, B[0] + 34)} />
      </Slot>
      <Slot x={990} y={190} on={B[1]} label="2009 · TWO SATELLITES COLLIDE">
        <SatIcon size={190} broken={ramp(f, B[1] + 22, B[1] + 32)} style={{ translate: `${50 * fly(B[1])}px 0` }} />
        <SatIcon size={190} accent="#8a96a3" broken={ramp(f, B[1] + 22, B[1] + 32)} style={{ translate: `${-50 * fly(B[1])}px 0` }} />
      </Slot>
      <Slot x={170} y={580} on={B[2]} label="2021 · STATION CREW SHELTERS">
        <StationIcon size={230} alert={0.5 + 0.5 * Math.sin((f - B[2]) / 4)} />
      </Slot>
      <Slot x={990} y={580} on={B[3]} label="2022 · 38 NEW SATELLITES LOST">
        {Array.from({ length: 7 }, (_, i) => (
          <SatIcon key={i} size={92} dim={i % 6 === 0 ? 0 : ramp(f, B[3] + 14 + i * 4, B[3] + 30 + i * 4)} />
        ))}
      </Slot>
    </SpaceBg>
  );
};

/** 9: the headline: the FCC approval. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <HeadlineCard outlet="CNBC" date="NOV 25, 2026" headline="SpaceX wins FCC approval to deploy 1 million orbital data center satellites" from={6} y={460} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 760, display: "flex", justifyContent: "center", opacity: ramp(f, at(9, "S16:million") - 4, at(9, "S16:million") + 10) }}>
        <Tag from={at(9, "S16:million") - 4} size={54} color={colors.gold}>
          UP TO 1,000,000 MORE SATELLITES
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** 10: the crowded shell; one satellite flashes; the red spreads; the camera tilts to the night side. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(10);
  const t0 = 12;
  const c = cloudAt([0.2, 0.5, 0.85], SHELL_LOW, 0.95, 21, 1200);
  const hitT = 20 / 30;
  const b1 = beatAt(10, 0);
  return (
    <OrbitView d={d} t0={t0} from={{ position: [8, 18, 34], target: [0, 2, 0], fov: 40 }} to={{ position: [22, 8, 30], target: [0, 0, 0], fov: 38 }} sats={{ oldDead: 0.8 }}>
      {(t) => (
        <>
          <Flash at={cloudCenter(c, hitT * 0.25)} p={(f - 20) / 24} scale={2.6} color="#ff6b4a" />
          {f > 20 ? <DebrisCloud c={c} t={(t - t0) * 0.25} spread={ramp(f, b1 - 30, d, 0.02, 0.5)} burst={ramp(f, 20, 50)} heat={1} /> : null}
        </>
      )}
    </OrbitView>
  );
};

/** 11 (music only): the title over the turning Earth. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(11);
  const p = ramp(f, 8, 30);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={30} from={{ position: [-10, 6, 46], target: [0, 0, 0], fov: 38 }} to={{ position: [-6, 5, 42], target: [0, 0, 0], fov: 38 }} sats={{ dead: 0.03 }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0.0) 30%, rgba(0,0,0,0.5) 100%)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", paddingBottom: 40 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 132, color: colors.white, letterSpacing: 4, textShadow: "0 6px 40px rgba(0,0,0,0.85)", opacity: p, scale: String(0.96 + 0.04 * p) }}>CHAIN REACTION</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.dead, letterSpacing: 18, marginTop: 6, textShadow: "0 4px 24px rgba(0,0,0,0.85)", opacity: ramp(f, 22, 44) }}>IN ORBIT</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#000", opacity: ramp(f, d - 14, d, 0, 0.6) }} />
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10, 11: Shot11 };
