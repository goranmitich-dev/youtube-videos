import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { CannonDiagram, ChainDiagram, LaunchSite, RadarScreen, RainyForest, TimelineBar } from "../diagrams";
import { BaseballIcon, CarIcon, ChipIcon, CrossOut, RocketIcon, SatIcon, ServerIcon, WifiIcon } from "../icons";
import { colors, fonts } from "../theme";
import { CloseUp, ShardField } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DataCenterSat, Flash, SatModel, V3 } from "../three/Space";
import { BigStat, CheckRow, CountUp, HeadlineCard, SectionCard, SpaceBg } from "../ui";
import { NightRedPoint } from "./Chapter1";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** 12: section title. */
const Shot12: React.FC = () => (
  <SpaceBg>
    <SectionCard text="A Very Crowded Highway" sub="BEFORE THE ATTACK" />
  </SpaceBg>
);

/** 13–14: Newton's cannonball. */
const Cannon: React.FC<{ g: number }> = ({ g }) => {
  const b13 = beatAt(13, 0);
  const s14 = shotLen(13);
  const b14 = s14 + beatAt(14, 0);
  const shots = [ramp(g, 10, 40, 0, 1), ramp(g, b13 - 4, b13 + 26, 0, 1), ramp(g, s14 + 20, b14 - 10, 0, 1)];
  return (
    <SpaceBg>
      <CannonDiagram shots={shots} ring={ramp(g, b14 - 10, b14 + 10)} />
    </SpaceBg>
  );
};

const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Cannon g={f} />
      <TopTag from={4} size={46}>
        SATELLITES DON’T FLOAT
      </TopTag>
      <Center y={170}>
        <Tag from={beatAt(13, 0)} size={46} color={colors.orange}>
          THEY FALL
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotLen(13);
  return (
    <AbsoluteFill>
      <Cannon g={g} />
      <TopTag from={at(14, "S24:sideways") - 4} size={46} color={colors.frost}>
        ~17,000 MPH SIDEWAYS
      </TopTag>
      <Center y={170}>
        <Tag from={beatAt(14, 0)} size={46} color={colors.gold}>
          = AN ORBIT
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

/** Closing-speed meter (top-right). */
const SpeedMeter: React.FC<{ from: number }> = ({ from }) => {
  const p = useEnter(from);
  return (
    <div style={{ position: "absolute", right: 90, top: 90, opacity: p, background: "rgba(0,0,0,0.75)", border: "1px solid rgba(255,255,255,0.25)", padding: "16px 26px", fontFamily: fonts.mono, color: colors.white }}>
      <div style={{ fontSize: 28, opacity: 0.7, letterSpacing: 2 }}>CLOSING SPEED</div>
      <div style={{ fontSize: 64, fontWeight: 600, color: colors.alert }}>
        <CountUp to={20000} a={from} b={from + 40} suffix="+ MPH" />
      </div>
    </div>
  );
};

/** 15: two satellites in crossing orbits drift toward each other (slow motion); they miss. */
const Shot15: React.FC = () => {
  const d = shotLen(15);
  return (
    <AbsoluteFill>
      <CloseUp d={d} from={[0, 0.32, 0.65]} to={[0.05, 0.28, 0.55]} look={[0, -0.1, -0.15]} fov={50}>
        {(A, f) => {
          const t = f / d;
          return (
            <>
              <SatModel position={A([-0.5 + 0.48 * t, -0.02, -0.12 + 0.12 * t])} rotation={[0.2, 0.3 + t * 0.2, 0]} scale={0.035} />
              <SatModel position={A([0.45 - 0.42 * t, 0.03, -0.45 + 0.4 * t])} rotation={[0.5, 1.6, 0.3]} scale={0.035} />
            </>
          );
        }}
      </CloseUp>
      <SpeedMeter from={beatAt(15, 0) - 4} />
      <div style={{ position: "absolute", left: 90, top: 96, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.frost, opacity: ramp(useCurrentFrame(), 6, 20) * 0.9 }}>SLOW MOTION</div>
    </AbsoluteFill>
  );
};

/** 16: a fingernail-size chip hits like a small car at 25 mph. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const eq = at(16, "S28:hits") - 4;
  const car = at(16, "S28:car") - 4;
  const p1 = useEnter(4, 14);
  const p2 = useEnter(eq, 14);
  const p3 = useEnter(car, 14);
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 260, top: 300, opacity: p1, scale: String(0.7 + 0.3 * p1), textAlign: "center" }}>
        <ChipIcon size={320} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white, letterSpacing: 2 }}>FINGERNAIL-SIZE CHIP</div>
        <div style={{ fontFamily: fonts.mono, fontSize: 30, color: colors.frost }}>AT ORBITAL SPEED</div>
      </div>
      <div style={{ position: "absolute", left: 900, top: 400, fontFamily: fonts.mono, fontWeight: 600, fontSize: 160, color: colors.gold, opacity: p2 }}>=</div>
      <div style={{ position: "absolute", left: 1170, top: 300, opacity: p3, translate: `${(1 - p3) * 120}px 0`, textAlign: "center" }}>
        <CarIcon size={420} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white, letterSpacing: 2 }}>SMALL CAR AT 25 MPH</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: p3 * (0.6 + 0.4 * Math.sin(f / 3)) }}>
        {[0, 1, 2].map((i) => (
          <line key={i} x1={1080 - i * 30} y1={470 + i * 40} x2={1150 - i * 30} y2={470 + i * 40} stroke={colors.white} strokeWidth={6} strokeLinecap="round" />
        ))}
      </svg>
    </SpaceBg>
  );
};

/** 17: a baseball-size piece destroys a satellite. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(17, "S29:destroy");
  const move = ramp(f, 6, hit, 0, 1);
  const p = useEnter(2, 14);
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 300 + 820 * move, top: 380, opacity: p * (f < hit + 2 ? 1 : 0) }}>
        <BaseballIcon size={200} />
      </div>
      <div style={{ position: "absolute", left: 1180, top: 300 }}>
        <SatIcon size={420} broken={ramp(f, hit, hit + 12)} />
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {f >= hit ? <circle cx={1300} cy={500} r={40 + (f - hit) * 12} fill="#ffd9a0" opacity={Math.max(0, 0.7 - (f - hit) / 20)} /> : null}
      </svg>
      <TopTag from={4} size={46}>
        BASEBALL-SIZE PIECE
      </TopTag>
      <Center y={820}>
        <Tag from={hit + 4} size={50} color={colors.alert}>
          SATELLITE DESTROYED
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** Count panel on the left (shot 18). */
const CountPanel: React.FC<{ rows: { at: number; value: string; label: string; color: string }[] }> = ({ rows }) => (
  <div style={{ position: "absolute", left: 90, top: 300 }}>
    {rows.map((r, i) => {
      const p = interpolate(useCurrentFrame(), [r.at, r.at + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      return (
        <div key={i} style={{ opacity: p, translate: `${(1 - p) * -30}px 0`, marginBottom: 34, background: "rgba(0,0,0,0.7)", border: "1px solid rgba(255,255,255,0.2)", padding: "14px 24px", borderLeft: `8px solid ${r.color}` }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 58, color: r.color }}>{r.value}</div>
          <div style={{ fontFamily: fonts.mono, fontSize: 28, color: colors.white, letterSpacing: 2 }}>{r.label}</div>
        </div>
      );
    })}
  </div>
);

/** 18: how crowded it is: working, dead, and the untracked haze. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(18);
  const [b0, b1, b2] = [0, 1, 2].map((i) => beatAt(18, i));
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={60} from={{ position: [14, 6, 30], target: [-6, 0, 0], fov: 42 }} to={{ position: [22, 8, 44], target: [-8, 0, 0], fov: 40 }} sats={{ oldDead: ramp(f, b1 - 4, b1 + 20), glow: 1 + 0.5 * ramp(f, b0, b0 + 10) * (1 - ramp(f, b1, b1 + 20)) }} haze={ramp(f, b2 - 4, b2 + 40, 0, 1.2)} />
      <CountPanel
        rows={[
          { at: b0, value: "~15,800", label: "WORKING SATELLITES", color: colors.sat },
          { at: b1, value: "~31,500", label: "TRACKED: DEAD OR BROKEN", color: colors.dead },
          { at: b2, value: "~1.5 MILLION", label: "PIECES 1–10 CM (0.4–4 IN)", color: "#c9a57a" },
        ]}
      />
      <div style={{ position: "absolute", left: 96, top: 236, fontFamily: fonts.mono, fontSize: 24, color: colors.white, opacity: 0.6 * ramp(f, b0, b0 + 14) }}>ESTIMATES · ESA 2026</div>
    </AbsoluteFill>
  );
};

/** 19: the radar sees nothing in the haze. */
const Shot19: React.FC = () => {
  const b = beatAt(19, 0);
  return (
    <SpaceBg>
      <RadarScreen blips={30} haze={1} y={570} size={620} />
      <TopTag from={2} size={46}>
        TOO SMALL TO TRACK
      </TopTag>
      <Center y={180}>
        <Tag from={b - 2} size={48} color={colors.alert}>
          BIG ENOUGH TO KILL
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 20: a launch pad at dawn. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <LaunchSite>
      <div style={{ position: "absolute", left: 1170, top: 420, scale: String(1 + f * 0.0008) }}>
        <RocketIcon size={420} />
      </div>
    </LaunchSite>
  );
};

/** 21: the approval headline (second outlet). */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const m = at(21, "S37:million") - 6;
  return (
    <SpaceBg>
      <HeadlineCard outlet="VIA SATELLITE" date="NOV 25, 2026" headline="FCC Approves SpaceX’s 1-Million Satellite Orbital Data Center Constellation" from={4} y={430} rot={1} />
      <Center y={760}>
        <div style={{ opacity: ramp(f, m, m + 12), display: "flex", gap: 24 }}>
          <Tag from={m} size={46} color={colors.gold}>
            “STARMIND”
          </Tag>
          <Tag from={m + 6} size={46}>
            UP TO 1,000,000
          </Tag>
        </div>
      </Center>
    </SpaceBg>
  );
};

/** 22: not for internet: data centers: computers in orbit. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(22, 0), beatAt(22, 1)];
  const three = ramp(f, b1 - 8, b1 + 6);
  return (
    <AbsoluteFill>
      {three < 1 ? (
        <SpaceBg>
          <div style={{ position: "absolute", left: 420, top: 300, width: 300, height: 300 }}>
            <WifiIcon size={300} />
            <CrossOut size={300} p={ramp(f, 8, 22)} />
          </div>
          <div style={{ position: "absolute", left: 1200, top: 300, opacity: ramp(f, b0 - 4, b0 + 8) }}>
            <ServerIcon size={300} />
          </div>
          <div style={{ position: "absolute", left: 330, top: 640, width: 480, textAlign: "center" }}>
            <Tag from={4} size={42}>
              NOT FOR INTERNET
            </Tag>
          </div>
          <div style={{ position: "absolute", left: 1110, top: 640, width: 480, textAlign: "center" }}>
            <Tag from={b0 - 2} size={42} color={colors.ok}>
              DATA CENTERS
            </Tag>
          </div>
        </SpaceBg>
      ) : null}
      {three > 0 ? (
        <AbsoluteFill style={{ opacity: three }}>
          <CloseUp d={shotLen(22) - b1 + 8} from={[0.25, 0.32, 0.7]} to={[0.18, 0.28, 0.6]} look={[0, -0.06, -0.1]} fov={48}>
            {(A, ff) => <DataCenterSat position={A([0, 0, 0])} rotation={[0.1, 0.6 + ff * 0.002, 0.05]} scale={0.035} />}
          </CloseUp>
          <TopTag from={b1 + 4} size={46}>
            COMPUTERS IN ORBIT
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 23: 100,000 within about ten years. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <BigStat value={<CountUp to={100000} a={2} b={at(23, "S41:hundred") + 30} />} caption="BY ABOUT 2035 (THE PLAN)" y={340} size={150} color={colors.gold} />
      <TimelineBar p={ramp(f, 10, shotLen(23) - 10)} left="2026" right="~2035" y={640} />
    </SpaceBg>
  );
};

/** 24: everything launched since Sputnik vs the approval. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 10, 40);
  const b = ramp(f, at(24, "S42:sputnik") + 10, shotLen(24) - 20);
  const base = 760;
  const h1 = 50 * a; // tens of thousands: a tiny bar
  const h2 = Math.min(1400, 1400 * b); // a million: runs off the top
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={300} y1={base} x2={1620} y2={base} stroke={colors.white} strokeWidth={4} />
        <rect x={520} y={base - h1} width={260} height={h1} fill={colors.frost} />
        <rect x={1140} y={base - h2} width={260} height={h2} fill={colors.gold} />
      </svg>
      <div style={{ position: "absolute", left: 400, width: 500, top: base + 20, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, opacity: a }}>
        EVERYTHING LAUNCHED
        <br />
        SINCE SPUTNIK (1957)
        <div style={{ color: colors.frost, fontSize: 30 }}>A FEW TENS OF THOUSANDS</div>
      </div>
      <div style={{ position: "absolute", left: 1020, width: 500, top: base + 20, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, opacity: ramp(f, at(24, "S42:sputnik"), at(24, "S42:sputnik") + 14) }}>
        ONE NEW APPROVAL
        <div style={{ color: colors.gold, fontSize: 30 }}>UP TO 1,000,000</div>
      </div>
    </SpaceBg>
  );
};

/** 25: a satellite fires a thruster and sidesteps a passing fragment. */
const Shot25: React.FC = () => {
  const d = shotLen(25);
  return (
    <CloseUp d={d} from={[0.3, 0.3, 0.5]} to={[0.26, 0.28, 0.45]} look={[0, -0.08, -0.1]} fov={48}>
      {(A, f) => {
        const step = ramp(f, 30, 60);
        return (
          <>
            <SatModel position={A([0, 0.05 * step, 0])} rotation={[0.2, 0.4, 0]} scale={0.035} />
            <Flash at={A([0.0, -0.03, 0])} p={(f - 28) / 26} scale={0.08} color="#9fd8ff" />
            <ShardField at={A} f={f} seed={8} n={4} center={[-0.4, 0.0, 0]} speed={0.003} scale={0.01} />
          </>
        );
      }}
    </CloseUp>
  );
};

/** 26: Starlink's dodges in six months. */
const Shot26: React.FC = () => {
  const b = beatAt(26, 0);
  return (
    <SpaceBg>
      <BigStat value={<CountUp to={207152} a={4} b={at(26, "S44:two") + 50} />} caption="COLLISION-AVOIDANCE MANEUVERS" y={330} size={170} color={colors.frost} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 520, textAlign: "center", fontFamily: fonts.mono, fontSize: 30, color: colors.white, opacity: 0.7 }}>STARLINK REPORT · DEC 2025 – MAY 2026</div>
      <Center y={700}>
        <Tag from={b} size={60} color={colors.gold}>
          OVER 1,000 A DAY
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 27: it works if two things are true. */
const Shot27: React.FC = () => {
  const [b0, b1] = [beatAt(27, 0), beatAt(27, 1)];
  return (
    <SpaceBg>
      <TopTag from={4} size={50}>
        IT WORKS IF…
      </TopTag>
      <CheckRow text="EVERYTHING DANGEROUS IS TRACKED" from={b0 - 10} tick={b0 + 4} y={430} x={330} />
      <CheckRow text="THERE’S TIME TO MOVE" from={b1 - 10} tick={b1 + 4} y={600} x={330} />
    </SpaceBg>
  );
};

/** 28: Kessler's 1978 paper, as a document card. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(4, 200, 18);
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 960, top: 500, width: 980, translate: "-50% -50%", rotate: "-1.5deg", background: "#f4f1e8", color: colors.ink, padding: "46px 60px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: p, scale: String(0.96 + 0.04 * p + f * 0.0002) }}>
        <div style={{ fontFamily: fonts.mono, fontSize: 24, letterSpacing: 3, color: "#555" }}>JOURNAL OF GEOPHYSICAL RESEARCH · JUNE 1978</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, lineHeight: 1.15, marginTop: 22 }}>Collision Frequency of Artificial Satellites: The Creation of a Debris Belt</div>
        <div style={{ fontFamily: fonts.serif, fontSize: 36, marginTop: 22, fontStyle: "italic" }}>Donald J. Kessler and Burton G. Cour-Palais</div>
        <div style={{ fontFamily: fonts.serif, fontSize: 30, marginTop: 6, color: "#555" }}>NASA Johnson Space Center</div>
        {[0, 1, 2, 3].map((i) => (
          <div key={i} style={{ height: 12, background: "#d8d2c2", marginTop: i ? 14 : 34, width: `${96 - i * 9}%` }} />
        ))}
      </div>
      <Center y={860}>
        <Tag from={at(28, "S49:kessler") - 2} size={44} color={colors.gold}>
          DONALD KESSLER · NASA · 1978
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 29: the chain diagram. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(29, 0);
  return (
    <SpaceBg>
      <ChainDiagram p={ramp(f, 10, b - 10)} zoom={1 + 0.12 * ramp(f, b, shotLen(29))} />
      <TopTag from={6} size={44}>
        MORE DEBRIS → MORE COLLISIONS
      </TopTag>
      <Center y={200}>
        <Tag from={b} size={60} color={colors.dead}>
          A CHAIN REACTION
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 30: the name. */
const Shot30: React.FC = () => (
  <SpaceBg>
    <SectionCard text="The Kessler Syndrome" from={2} />
  </SpaceBg>
);

/** 31: on its own, decades. */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <TimelineBar p={ramp(f, 10, shotLen(31) + 40)} left="NOW" right="DECADES" y={560} color={colors.dead} />
      <TopTag from={6} size={50}>
        ON ITS OWN: DECADES (MOST EXPERTS)
      </TopTag>
    </SpaceBg>
  );
};

/** 32: a forest fire on a wet day. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(32, 0);
  return (
    <AbsoluteFill>
      <RainyForest match={ramp(f, 14, b + 10, 0, 1, (x) => x)} />
      <Center y={160}>
        <Tag from={b - 2} size={56}>
          HARD TO START
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

/** 33: unless... the red point again. */
const Shot33: React.FC = () => (
  <AbsoluteFill>
    <NightRedPoint d={shotLen(33)} />
    <TopTag from={at(33, "S56:purpose") - 10} size={56} color={colors.alert}>
      UNLESS SOMEONE STARTS IT ON PURPOSE
    </TopTag>
  </AbsoluteFill>
);

export const CH2: Record<number, React.FC> = { 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20, 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33 };
export const unused: V3 = [0, 0, 0];
