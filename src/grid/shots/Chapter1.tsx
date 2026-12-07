import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { PLACES, project } from "../map";
import { ALL_LIT, ControlRoom, NIGHT_LIT, Street, WallClock } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, Fade, GridBackground, HappenedTag, lerp, SlowZoom, useEnter } from "../ui";
import { at, Center, MapLabel, NightLights, Pin, shotLen, Tag, Typewriter, USMap } from "./common";

const ease = Easing.inOut(Easing.cubic);

/** 1: snowy street at 3 a.m., almost every window dark. */
export const Shot1: React.FC = () => {
  const d = shotLen(1);
  return (
    <Fade durationInFrames={d} inFrames={24}>
      <SlowZoom durationInFrames={d} to={1.08} origin="50% 60%">
        <Street lit={NIGHT_LIT} lamps={1} />
      </SlowZoom>
      <ClockBox time="3:00 AM" temp="−25°F" from={10} />
    </Fade>
  );
};

/** Cold air pouring south over the US (a soft blue sheet, edge moving down). */
const ColdAir: React.FC<{ progress: number }> = ({ progress }) => {
  const f = useCurrentFrame();
  const edge = lerp(120, 720, progress);
  return (
    <g>
      <defs>
        <linearGradient id="cold" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={colors.ice} stopOpacity="0.55" />
          <stop offset="0.75" stopColor={colors.ice} stopOpacity="0.3" />
          <stop offset="1" stopColor={colors.ice} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path
        d={`M0,0 L1920,0 L1920,${edge - 160} C1500,${edge - 40} 1250,${edge + 60} 960,${edge + 30} C700,${edge} 400,${edge - 120} 0,${edge - 200}Z`}
        fill="url(#cold)"
      />
      {[620, 860, 1100, 1340].map((x, i) => {
        const y = ((f * 2.2 + i * 70) % 320) + edge - 360;
        return (
          <path key={x} d={`M${x},${y} l0,70 m-22,-22 l22,22 l22,-22`} stroke={colors.frost} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.7} />
        );
      })}
    </g>
  );
};

/** 2: US map, arctic air pouring south; Chicago, then Atlanta. */
export const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(2);
  const b = 75;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.06} origin="62% 40%">
        <USMap>
          <ColdAir progress={interpolate(f, [0, d], [0.25, 0.75], { easing: ease })} />
          <Pin lon={PLACES.Chicago[0]} lat={PLACES.Chicago[1]} from={6} />
          <Pin lon={PLACES.Atlanta[0]} lat={PLACES.Atlanta[1]} from={b} />
        </USMap>
        <MapLabel lon={PLACES.Chicago[0]} lat={PLACES.Chicago[1]} from={10} dy={-80}>
          CHICAGO <span style={{ color: colors.ice }}>−25°F</span>
        </MapLabel>
        <MapLabel lon={PLACES.Atlanta[0]} lat={PLACES.Atlanta[1]} from={b + 4} dy={-80}>
          ATLANTA <span style={{ color: colors.ice }}>4°F</span>
        </MapLabel>
      </SlowZoom>
    </GridBackground>
  );
};

/** 3: control room; 60.00 Hz starts to fall to 59.97, amber. */
export const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(3);
  const fall = at(3, "S4:fall");
  const hz = interpolate(f, [fall - 40, d], [60, 59.86], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // the last digits tick in 0.01 steps
  const shown = Math.round(hz * 100) / 100;
  return (
    <SlowZoom durationInFrames={d} from={1} to={1.18} origin="50% 38%">
      <ControlRoom hz={shown} alarm={clamp((f - fall) / 20)} />
    </SlowZoom>
  );
};

/** 4: night lights; the eastern grid goes dark in a wave from the Midwest. */
export const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(4);
  const [cx, cy] = project(-84, 40.5);
  const r = interpolate(f, [12, d - 10], [0, 1100], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  return (
    <AbsoluteFill style={{ background: "#02040a" }}>
      <SlowZoom durationInFrames={d} to={1.05}>
        <USMap land="#0a1124" showNeighbors={false}>
          <NightLights
            on={(l) => {
              if (l.grid !== "east") return 1;
              const dist = Math.hypot(l.x - cx, (l.y - cy) * 1.2);
              return clamp((dist - r) / 60 + 1);
            }}
          />
        </USMap>
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={4} color={colors.frost} size={48}>
          12 MINUTES LATER
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 5: black; typewriter "THIS NIGHT HASN'T HAPPENED." then "NOT YET." */
export const Shot5: React.FC = () => {
  const b = 52;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <SlowZoom durationInFrames={shotLen(5)} to={1.04}>
        <Center style={{ flexDirection: "column", gap: 30 }}>
          <Typewriter text="THIS NIGHT HASN'T HAPPENED." from={2} perChar={1.2} style={{ fontSize: 80, color: colors.white }} />
          <Typewriter text="NOT YET." from={b} perChar={2} style={{ fontSize: 80, color: colors.redBright }} />
        </Center>
      </SlowZoom>
    </AbsoluteFill>
  );
};

const EVENTS = ["TEXAS · 2021", "CAROLINAS · 2022", "TENNESSEE · 2022", "NORTHEAST · 2003"];

/** 6: real-event stamps flip in: every piece has happened. */
export const Shot6: React.FC = () => {
  const d = shotLen(6);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ flexDirection: "column", gap: 60 }}>
          <Typewriter text="EVERY PIECE HAS HAPPENED" from={0} perChar={0.9} style={{ fontSize: 64, color: colors.white }} />
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "40px 60px" }}>
            {EVENTS.map((e, i) => (
              <HappenedTag key={e} text={e} from={14 + i * 12} style={{ fontSize: 46, textAlign: "center" }} />
            ))}
          </div>
        </Center>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/* ---- icon cards for shot 7/8 ---- */

const FrozenSensor: React.FC = () => (
  <svg width={300} height={240} viewBox="0 0 300 240">
    <rect x={60} y={40} width={180} height={160} rx={16} fill="#3b4760" stroke="#1a1a1a" strokeWidth={6} />
    <circle cx={150} cy={120} r={58} fill="#e8eef5" stroke="#1a1a1a" strokeWidth={5} />
    <line x1={150} y1={120} x2={110} y2={95} stroke={colors.redBright} strokeWidth={7} strokeLinecap="round" />
    <path d="M60,60 L80,40 L100,60 L120,40 L140,60 L160,40 L180,60 L200,40 L220,60 L240,40 L240,70 L60,70Z" fill={colors.frost} opacity={0.9} />
    {[
      [70, 190],
      [235, 170],
      [215, 205],
    ].map(([x, y], i) => (
      <g key={i} stroke={colors.frost} strokeWidth={5} strokeLinecap="round">
        <line x1={x - 16} y1={y} x2={x + 16} y2={y} />
        <line x1={x - 8} y1={y - 14} x2={x + 8} y2={y + 14} />
        <line x1={x + 8} y1={y - 14} x2={x - 8} y2={y + 14} />
      </g>
    ))}
  </svg>
);

const TrippedLine: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={300} height={240} viewBox="0 0 300 240">
      <path d="M200,230 L200,150" stroke="#4a3626" strokeWidth={16} />
      <circle cx={200} cy={110} r={62} fill="#2e5b3a" stroke="#1a1a1a" strokeWidth={5} />
      <path d="M20,50 Q150,170 290,60" stroke="#c9d0dc" strokeWidth={6} fill="none" />
      <g opacity={Math.floor(f / 4) % 2 ? 1 : 0.55}>
        <polygon points="150,95 168,120 150,118 162,145 135,112 152,115" fill="#ffe14a" stroke="#1a1a1a" strokeWidth={3} />
      </g>
    </svg>
  );
};

const CityOff: React.FC<{ off: number }> = ({ off }) => (
  <svg width={300} height={240} viewBox="0 0 300 240">
    {[
      [20, 110, 50, 120],
      [80, 60, 60, 170],
      [150, 90, 50, 140],
      [210, 40, 70, 190],
    ].map(([x, y, w, h], i) => (
      <g key={i}>
        <rect x={x} y={y} width={w} height={h} fill="#2b3550" stroke="#1a1a1a" strokeWidth={4} />
        {Array.from({ length: Math.floor(h / 30) }, (_, r) =>
          [0, 1].map((c) => (
            <rect
              key={`${r}-${c}`}
              x={x + 8 + c * (w / 2 - 4)}
              y={y + 10 + r * 30}
              width={w / 2 - 14}
              height={14}
              fill={colors.window}
              opacity={clamp(1 - off * 3 + ((i * 7 + r * 3 + c) % 10) / 10 - 0.3)}
            />
          )),
        )}
      </g>
    ))}
  </svg>
);

const IconCard: React.FC<{ from: number; label: string; place: string; children: React.ReactNode; style?: React.CSSProperties }> = ({
  from,
  label,
  place,
  children,
  style,
}) => {
  const p = useEnter(from);
  return (
    <div
      style={{
        width: 480,
        padding: "30px 20px 26px",
        background: colors.parchment,
        border: `3px solid ${colors.ink}`,
        boxShadow: "8px 10px 0 rgba(0,0,0,0.4)",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 14,
        opacity: p,
        scale: String(interpolate(p, [0, 1], [0.85, 1])),
        ...style,
      }}
    >
      {children}
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.ink, letterSpacing: 2 }}>{label}</div>
      <div style={{ fontFamily: fonts.mono, fontSize: 28, color: colors.redBright, letterSpacing: 2 }}>{place}</div>
    </div>
  );
};

const CARDS = (b1: number, b2: number, f: number) => [
  { from: 0, label: "FROZEN SENSOR", place: "TEXAS, 2021", icon: <FrozenSensor /> },
  { from: b1, label: "TRIPPED LINE", place: "OHIO, 2003", icon: <TrippedLine /> },
  { from: b2, label: "ROLLING BLACKOUTS", place: "TENNESSEE, 2022", icon: <CityOff off={clamp((f - b2 - 10) / 50)} /> },
];

/** 7: three icon cards, one per line. */
export const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(7);
  const cards = CARDS(45, 96, f);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.04}>
        <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 70, paddingBottom: 80 }}>
          {cards.map((c) => (
            <IconCard key={c.label} from={c.from} label={c.label} place={c.place}>
              {c.icon}
            </IconCard>
          ))}
        </AbsoluteFill>
      </SlowZoom>
    </GridBackground>
  );
};

/** 8: the three cards slide together onto one calendar night. */
export const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(8);
  const p = interpolate(f, [6, 50], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const cal = useEnter(30);
  const q = useEnter(at(8, "S12:same") - 4);
  const cards = CARDS(-100, -100, 200);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        {/* calendar page */}
        <div
          style={{
            position: "absolute",
            left: 960,
            top: 470,
            translate: "-50% -50%",
            width: 560,
            height: 600,
            background: "#f4efe2",
            border: `4px solid ${colors.ink}`,
            boxShadow: "10px 12px 0 rgba(0,0,0,0.4)",
            opacity: cal,
            scale: String(interpolate(cal, [0, 1], [0.9, 1])),
          }}
        >
          <div style={{ background: colors.redBright, color: "#fff", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 8, textAlign: "center", padding: "14px 0" }}>
            JANUARY
          </div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 300, textAlign: "center", lineHeight: 1.3, color: colors.ink }}>?</div>
        </div>
        {/* cards slide to the middle and stack */}
        {cards.map((c, i) => {
          const sx = (i - 1) * 550;
          const x = lerp(sx, (i - 1) * 40, p);
          const y = lerp(0, 20 + i * 18, p);
          const s = lerp(1, 0.62, p);
          return (
            <div key={c.label} style={{ position: "absolute", left: 960 + x, top: 500 + y, translate: "-50% -50%", scale: String(s), rotate: `${(i - 1) * 6 * p}deg` }}>
              <IconCard from={-100} label={c.label} place={c.place}>
                {c.icon}
              </IconCard>
            </div>
          );
        })}
        <div style={{ position: "absolute", top: 110, width: "100%", textAlign: "center", opacity: q, translate: `0px ${interpolate(q, [0, 1], [20, 0])}px` }}>
          <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 84, color: colors.white, letterSpacing: 8, background: "rgba(0,0,0,0.6)", padding: "8px 36px" }}>
            SAME NIGHT?
          </span>
        </div>
      </SlowZoom>
    </GridBackground>
  );
};

/** 9: question cards over a dark street. */
export const Shot9: React.FC = () => {
  const d = shotLen(9);
  const qs = ["WHAT FAILS FIRST?", "HOW LONG IN THE DARK?", "WHAT IS IT LIKE?"];
  const starts = [2, 62, 119];
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.08} origin="50% 70%">
        <Street lit={NIGHT_LIT} lamps={1} />
      </SlowZoom>
      <AbsoluteFill style={{ background: "rgba(2,4,12,0.45)" }} />
      <AbsoluteFill style={{ flexDirection: "column", alignItems: "center", paddingTop: 210, gap: 34 }}>
        {qs.map((q, i) => (
          <Tag key={q} from={starts[i]} size={66} color={i === 2 ? colors.window : colors.white}>
            {q}
          </Tag>
        ))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 10: a kitchen wall clock spins back from 3 a.m. to 6 p.m.; the light comes on. */
export const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(10);
  const t = interpolate(f, [4, d - 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const hours = lerp(27, 18, t);
  const light = interpolate(f, [d - 26, d - 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: `linear-gradient(#0d1326, #070a14)` }}>
      <AbsoluteFill style={{ background: "linear-gradient(#e7c48d, #c79a62)", opacity: light }} />
      <SlowZoom durationInFrames={d} from={1} to={1.1}>
        <Center>
          <WallClock hours={hours} size={560} />
        </Center>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 11: title card over the street at dusk (music only). */
export const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(11);
  const p = useEnter(8, 200, 30);
  const out = interpolate(f, [d - 14, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} to={1.07} origin="50% 70%">
        <Street lit={ALL_LIT} dusk={0.9} lamps={1} />
      </SlowZoom>
      <AbsoluteFill style={{ background: "linear-gradient(rgba(3,6,16,0.75), rgba(3,6,16,0.15) 60%)" }} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 150, opacity: p * out }}>
        <div
          style={{
            fontFamily: fonts.serif,
            fontWeight: 700,
            color: colors.white,
            fontSize: 104,
            lineHeight: 1.05,
            textAlign: "center",
            letterSpacing: 2,
            textShadow: "0 6px 24px rgba(0,0,0,0.7)",
            translate: `0px ${interpolate(p, [0, 1], [24, 0])}px`,
          }}
        >
          What If America's Power Grid Failed
          <div style={{ color: colors.window, fontSize: 92, fontStyle: "italic", fontWeight: 500 }}>on the Coldest Night of the Year?</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
