import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { DominoField, DominoRow } from "../dominoes";
import { Svg } from "../interiors";
import { project } from "../map";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "../remind";
import { ControlRoom, FreqReadout, Snow, Street } from "../scenes";
import { colors, fonts, hzColor } from "../theme";
import { ClockBox, clamp, GridBackground, lerp, SlowZoom, useEnter } from "../ui";
import { at, Center, PlantIcon, shotLen, Tag, USMap } from "./common";
import { ramp } from "./Chapter3";
import { shotByNumber } from "../data";

const TopTag: React.FC<{ children: React.ReactNode; from?: number; color?: string; size?: number }> = ({ children, from = 4, color = colors.white, size = 50 }) => (
  <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
    <Tag from={from} size={size} color={color}>
      {children}
    </Tag>
  </div>
);

/* ---------------- towers and lines ---------------- */

const Tower: React.FC<{ x: number; base: number; h: number }> = ({ x, base, h }) => (
  <g stroke="#c9ced6" strokeWidth={4} fill="none">
    <path d={`M${x - h * 0.18},${base} L${x - 10},${base - h} L${x + 10},${base - h} L${x + h * 0.18},${base}`} />
    {Array.from({ length: 5 }, (_, i) => {
      const y1 = base - (i * h) / 5;
      const y2 = base - ((i + 1) * h) / 5;
      const w1 = lerp(h * 0.18, 10, i / 5);
      const w2 = lerp(h * 0.18, 10, (i + 1) / 5);
      return <path key={i} d={`M${x - w1},${y1} L${x + w2},${y2} M${x + w1},${y1} L${x - w2},${y2}`} />;
    })}
    <line x1={x - h * 0.28} y1={base - h * 0.85} x2={x + h * 0.28} y2={base - h * 0.85} />
  </g>
);

/** Night field with transmission towers; `sag` 0..1 droops the middle span; `ice` thickens the lines. */
export const Towers: React.FC<{ sag: number; ice: number; dead?: number; arc?: number; tree?: boolean }> = ({ sag, ice, dead = 0, arc = 0, tree = false }) => {
  const xs = [-200, 520, 1400, 2120];
  const top = (x: number) => [x, 760 - 520 * 0.85] as const;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#04070f, #121b36)" }}>
      <Svg>
        <rect y={760} width={1920} height={320} fill="#7d8aa3" />
        <rect y={756} width={1920} height={18} fill={colors.snow} />
        {tree ? (
          <g>
            <rect x={940} y={560} width={40} height={200} fill="#3a2a1e" />
            <path d="M960,330 L1080,600 L840,600Z" fill="#1f3a2a" stroke="#0b0f1c" strokeWidth={4} />
            <path d="M960,420 L1110,700 L810,700Z" fill="#1f3a2a" stroke="#0b0f1c" strokeWidth={4} />
            <path d="M860,600 L1060,600 M840,700 L1080,700" stroke={colors.snow} strokeWidth={8} />
          </g>
        ) : null}
        {xs.map((x) => (
          <Tower key={x} x={x} base={760} h={520} />
        ))}
        {[0, 1, 2].map((k) =>
          xs.slice(0, -1).map((x, i) => {
            const [ax, ay] = top(x);
            const [bx, by] = top(xs[i + 1]);
            const off = (k - 1) * 140;
            const mid = i === 1 ? 120 + sag * 260 : 120;
            const d = `M${ax + off},${ay} Q${(ax + bx) / 2 + off},${ay + mid} ${bx + off},${by}`;
            const isDead = i === 1 && dead > 0;
            return (
              <g key={`${k}-${i}`}>
                <path d={d} stroke={colors.frost} strokeWidth={4 + ice * 12} fill="none" opacity={0.9} />
                <path d={d} stroke={isDead ? "#4a5060" : colors.gold} strokeWidth={3} fill="none" opacity={isDead ? 1 : 0.8} />
              </g>
            );
          }),
        )}
        {arc > 0 ? (
          <g opacity={arc}>
            <circle cx={960} cy={470} r={120} fill="#bfe0ff" opacity={0.35} />
            <polyline points="960,380 990,430 950,450 985,510 955,540" stroke="#ffffff" strokeWidth={8} fill="none" />
          </g>
        ) : null}
      </Svg>
      <Snow opacity={0.8} speed={1.6} />
    </AbsoluteFill>
  );
};

/** 59: 3:04 a.m.: ice storm over transmission towers; then ice thickening on a line. */
export const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(59);
  const b = 32;
  return (
    <AbsoluteFill>
      {f < b ? (
        <SlowZoom durationInFrames={b + 20} to={1.04}>
          <Towers sag={0.1} ice={0.3} />
        </SlowZoom>
      ) : (
        <SlowZoom durationInFrames={d - b} from={1.6} to={1.75} origin="50% 45%">
          <Towers sag={ramp(f, b, d, 0.15, 0.4)} ice={ramp(f, b, d, 0.4, 1)} />
        </SlowZoom>
      )}
      <ClockBox time="3:04 AM" temp="−24°F" hz="59.96 Hz" hzColor={colors.hzGreen} />
    </AbsoluteFill>
  );
};

/** 60: the line sags into a tree; a flash; it goes dead. */
export const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(60);
  const hit = at(60, "S78:trips") - 6;
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.15} to={1.22} origin="50% 50%">
        <Towers sag={ramp(f, 0, hit, 0.45, 0.62)} ice={1} tree dead={f >= hit + 4 ? 1 : 0} arc={f >= hit ? Math.max(0, 1 - (f - hit) / 10) : 0} />
      </SlowZoom>
      {f >= hit ? <TopTag from={hit} color={colors.hzRed}>LINE TRIPS</TopTag> : null}
    </AbsoluteFill>
  );
};

/* ---------------- network diagram ---------------- */

const NODES: [number, number][] = [
  [260, 560], [620, 330], [620, 790], [1000, 560], [1360, 330], [1360, 790], [1680, 560],
];
const EDGES: [number, number][] = [
  [0, 1], [0, 2], [1, 3], [2, 3], [1, 4], [3, 4], [3, 5], [2, 5], [4, 6], [5, 6],
];

/** 61: flow reroutes onto neighbors; they overload, then trip too. */
export const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(61);
  const b1 = 94;
  const b2 = 130;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Svg>
          {EDGES.map(([a, b], i) => {
            const [x1, y1] = NODES[a];
            const [x2, y2] = NODES[b];
            const tripped = i === 5 || (f >= b2 + (i === 2 ? 0 : 8) && (i === 2 || i === 6));
            const hot = (i === 2 || i === 6) && f >= 20;
            const heat = hot ? ramp(f, 20, b1) : 0;
            const col = tripped ? "#4a5060" : f >= b1 && hot ? colors.hzRed : `rgb(${Math.round(lerp(212, 255, heat))},${Math.round(lerp(162, 110, heat))},${Math.round(lerp(58, 40, heat))})`;
            const width = hot && !tripped ? lerp(10, 20, heat) : 10;
            return (
              <g key={i}>
                <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#2a3656" strokeWidth={width + 6} strokeLinecap="round" />
                <line
                  x1={x1}
                  y1={y1}
                  x2={x2}
                  y2={y2}
                  stroke={col}
                  strokeWidth={width}
                  strokeLinecap="round"
                  strokeDasharray={tripped ? undefined : "26 20"}
                  strokeDashoffset={-f * (hot ? 7 : 3)}
                />
                {tripped && i === 5 ? (
                  <g stroke={colors.hzRed} strokeWidth={8}>
                    <line x1={(x1 + x2) / 2 - 22} y1={(y1 + y2) / 2 - 22} x2={(x1 + x2) / 2 + 22} y2={(y1 + y2) / 2 + 22} />
                    <line x1={(x1 + x2) / 2 + 22} y1={(y1 + y2) / 2 - 22} x2={(x1 + x2) / 2 - 22} y2={(y1 + y2) / 2 + 22} />
                  </g>
                ) : null}
              </g>
            );
          })}
          {NODES.map(([x, y], i) => (
            <circle key={i} cx={x} cy={y} r={30} fill="#16213f" stroke={colors.white} strokeWidth={5} />
          ))}
        </Svg>
      </SlowZoom>
      {f >= b2 ? (
        <TopTag from={b2} color={colors.white}>
          +2 MIN
        </TopTag>
      ) : f >= b1 ? (
        <TopTag from={b1} color={colors.hzRed}>
          OVERLOAD
        </TopTag>
      ) : null}
    </GridBackground>
  );
};

/** 62: the readout drops to 59.50, then 59.30 with an alarm strobe. */
export const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(62);
  const b = 87;
  const hz = f < b ? lerp(59.9, 59.5, ramp(f, 4, 50)) : lerp(59.5, 59.3, ramp(f, b - 6, b + 10));
  const strobe = f >= b ? 0.05 + 0.07 * (0.5 + 0.5 * Math.sin(((f - b) / 30) * Math.PI * 2)) : 0;
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.1} to={1.22} origin="50% 38%">
        <ControlRoom hz={Math.round(hz * 100) / 100} alarm={f >= b ? 1 : ramp(f, 40, 60) * 0.5} reserves={0.05} />
      </SlowZoom>
      <AbsoluteFill style={{ background: colors.hzRed, opacity: strobe, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};

/** 63: automatic load shedding: city blocks go dark in rings. */
export const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(63);
  const ring = ramp(f, 10, d - 10, 0, 5, Easing.linear);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(9, 110px)", gap: 14 }}>
            {Array.from({ length: 45 }, (_, i) => {
              const cx = (i % 9) - 4;
              const cy = Math.floor(i / 9) - 2;
              const dist = Math.max(Math.abs(cx), Math.abs(cy) * 1.5);
              const off = dist > 4.6 - ring && (i * 5) % 3 !== 0;
              return (
                <div key={i} style={{ height: 80, background: off ? "#141a2c" : colors.window, border: "3px solid #0b0f1c" }}>
                  <div style={{ margin: 12, height: 56, background: off ? "#0b0f1c" : "#ffd590", opacity: 0.6 }} />
                </div>
              );
            })}
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={2} color={colors.hzAmber}>
        AUTOMATIC LOAD SHEDDING
      </TopTag>
    </GridBackground>
  );
};

/** 64: the readout hesitates at 59.28… then 59.27. */
export const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(64);
  const b = 37;
  return (
    <AbsoluteFill style={{ background: "#03060e" }}>
      <SlowZoom durationInFrames={d} from={1} to={1.1}>
        <Center>
          <FreqReadout hz={f < b ? 59.28 : 59.27} size={260} />
        </Center>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 65: a protective relay on a power plant with a countdown. */
export const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(65);
  const left = Math.max(0, 3 - ramp(f, 20, d - 10, 0, 3, Easing.linear));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.06}>
        <div style={{ position: "absolute", left: 200, top: 300 }}>
          <PlantIcon size={480} />
        </div>
        <div
          style={{
            position: "absolute",
            left: 860,
            top: 280,
            width: 820,
            height: 460,
            background: "#2a3142",
            border: "6px solid #0b0f1c",
            borderRadius: 16,
            boxShadow: "10px 12px 0 rgba(0,0,0,0.4)",
            padding: 36,
            fontFamily: fonts.mono,
            color: colors.white,
          }}
        >
          <div style={{ fontSize: 40, letterSpacing: 6, opacity: 0.8 }}>UNDERFREQUENCY RELAY</div>
          <div style={{ marginTop: 26, fontSize: 44 }}>
            TRIP BELOW <span style={{ color: colors.hzAmber }}>59.3 Hz</span>
          </div>
          <div style={{ marginTop: 30, fontSize: 130, fontWeight: 600, color: colors.hzRed }}>{left.toFixed(2)} s</div>
        </div>
      </SlowZoom>
    </GridBackground>
  );
};

/** 66: a generator spinning too slow; stress glows; the breaker opens. */
export const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(66);
  const open = at(66, "S88:disconnect");
  const angle = f * 6 - f * f * 0.012;
  const stress = ramp(f, 0, open);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.06}>
        <Svg>
          <circle cx={700} cy={560} r={260} fill="#3a4250" stroke="#0b0f1c" strokeWidth={8} />
          <g transform={`rotate(${angle},700,560)`}>
            {Array.from({ length: 8 }, (_, i) => (
              <rect key={i} x={690} y={330} width={20} height={230} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={3} transform={`rotate(${i * 45},700,560)`} />
            ))}
          </g>
          <circle cx={700} cy={560} r={70} fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} />
          {[
            "M560,400 L600,450 L580,480",
            "M840,420 L800,470 L830,500",
            "M620,730 L660,690 L640,660",
          ].map((p, i) => (
            <path key={i} d={p} stroke="#ff6a3a" strokeWidth={7} fill="none" opacity={stress} style={{ filter: "drop-shadow(0 0 10px #ff4b3e)" }} />
          ))}
          {/* breaker */}
          <line x1={960} y1={560} x2={1250} y2={560} stroke={colors.gold} strokeWidth={14} />
          <circle cx={1250} cy={560} r={14} fill={colors.white} />
          <line x1={1250} y1={560} x2={1250 + 200 * Math.cos(((-35 * ramp(f, open, open + 8)) * Math.PI) / 180)} y2={560 + 200 * Math.sin(((-35 * ramp(f, open, open + 8)) * Math.PI) / 180)} stroke={colors.white} strokeWidth={14} strokeLinecap="round" />
          <circle cx={1470} cy={560} r={14} fill={colors.white} />
          <line x1={1470} y1={560} x2={1720} y2={560} stroke={f >= open ? "#4a5060" : colors.gold} strokeWidth={14} />
        </Svg>
      </SlowZoom>
      {f >= open ? <TopTag from={open} color={colors.hzRed}>DISCONNECT</TopTag> : null}
    </GridBackground>
  );
};

const PLANTS67: [number, number][] = [
  [-86, 40], [-81, 35.5], [-77, 41], [-90, 37], [-83, 41.5], [-75, 39.5], [-84, 34], [-93, 33], [-88, 34], [-91, 41.5], [-78, 37.5], [-80, 39],
];

/** 67: plants drop off the map one after another; the frequency falls with each. */
export const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(67);
  const gap = (k: number) => 16 + k * 13 - k * k * 0.6;
  const dropped = PLANTS67.filter((_, k) => f >= gap(k)).length;
  const hz = 59.27 - dropped * 0.09;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.1} to={1.16} origin="66% 50%">
        <USMap west={0.12} texas={0.12} east={0.3}>
          {PLANTS67.map(([lo, la], k) => {
            const [x, y] = project(lo, la);
            const p = clamp((f - gap(k)) / 8);
            return (
              <g key={k} transform={`translate(${x},${y + p * 30}) scale(${1 - p * 0.4})`} opacity={1 - p}>
                <rect x={-20} y={-16} width={40} height={32} fill={colors.gold} stroke="#0b0f1c" strokeWidth={3} />
                <rect x={-14} y={-34} width={10} height={20} fill={colors.gold} stroke="#0b0f1c" strokeWidth={3} />
              </g>
            );
          })}
        </USMap>
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <FreqReadout hz={Math.round(hz * 100) / 100} size={110} label={false} />
      </div>
    </GridBackground>
  );
};

/** 68: "Engineers call it…" then A CASCADE slams in. */
export const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(68);
  const b = 64;
  const slam = useEnter(b, 12, 10);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <Center style={{ flexDirection: "column", gap: 30 }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, letterSpacing: 8, color: "rgba(244,239,226,0.8)", opacity: ramp(f, 2, 14) }}>ENGINEERS CALL IT…</div>
          <div
            style={{
              fontFamily: fonts.serif,
              fontWeight: 700,
              fontSize: 200,
              color: colors.hzRed,
              letterSpacing: 6,
              opacity: clamp(slam * 2),
              scale: String(interpolate(slam, [0, 1], [1.6, 1])),
            }}
          >
            A CASCADE
          </div>
        </Center>
      </SlowZoom>
    </GridBackground>
  );
};

const LABELS = ["TRANSMISSION LINE", "GAS COMPRESSOR", "POWER PLANT", "POWER PLANT", "SUBSTATION", "CITY"];
const ITEMS = LABELS.map((label) => ({ label }));

/** Finger (side view) that pushes the first domino at frame `tap`. */
const Finger: React.FC<{ f: number; reach: number; tap: number; x: number; y: number }> = ({ f, reach, tap, x, y }) => {
  const r = ramp(f, reach, tap - 2);
  const push = ramp(f, tap - 2, tap + 3) - ramp(f, tap + 6, tap + 20);
  const fx = lerp(x - 420, x - 70, r) + push * 30;
  return (
    <g transform={`translate(${fx},${y})`}>
      <path d="M-600,-30 L0,-30 Q36,-30 36,0 Q36,30 0,30 L-600,30Z" fill="#c68a62" stroke="#0b0f1c" strokeWidth={5} />
      <path d="M-10,-24 Q22,-24 22,0" stroke="#e6b896" strokeWidth={8} fill="none" />
    </g>
  );
};

/** 69: labeled dominoes in the dark; a finger taps the first; flashes of a tree branch and a frozen sensor. */
export const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(69);
  const reach = 44;
  const tap = 125;
  const icon = (from: number, to: number, label: string) => {
    const o = ramp(f, from, from + 4) - ramp(f, to - 4, to);
    return o > 0 ? (
      <div style={{ position: "absolute", right: 160, top: 170, opacity: o }}>
        <Tag size={46} color={colors.frost}>
          {label}
        </Tag>
      </div>
    ) : null;
  };
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 60%, #1c2850, #04060d 70%)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="25% 70%">
        <Svg>
          <DominoRow f={f} items={ITEMS} fallAt={(i) => (i === 0 ? tap : tap + 8 + i * 10)} x0={420} base={800} spacing={230} />
          <Finger f={f} reach={reach} tap={tap} x={420} y={560} />
        </Svg>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={4} size={50}>
          LIKE DOMINOES
        </Tag>
      </div>
      {icon(147, 172, "A TREE BRANCH")}
      {icon(174, d, "A FROZEN SENSOR")}
    </AbsoluteFill>
  );
};

/** 70: the row falls, each a little faster. */
export const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(70);
  const items = Array.from({ length: 14 }, (_, i) => ({ label: i < 6 ? LABELS[i] : undefined }));
  const fallAt = (i: number) => 4 + i * 12 - i * i * 0.35;
  const pan = ramp(f, 0, d, 0, 1500, Easing.inOut(Easing.quad));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 40% 60%, #1c2850, #04060d 70%)" }}>
      <Svg>
        <g transform={`translate(${-pan},0)`}>
          <DominoRow f={f} items={items} fallAt={fallAt} x0={300} base={800} spacing={230} fallFrames={(i) => Math.max(6, 14 - i * 0.7)} />
        </g>
      </Svg>
    </AbsoluteFill>
  );
};

/** 71: pull back overhead; the line splits into branches. */
export const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(71);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #1c2850, #04060d 75%)" }}>
      <SlowZoom durationInFrames={d} from={2.0} to={1.5} origin="50% 85%">
        <Svg>
          <DominoField f={f + 10} maxDepth={1} />
        </Svg>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 72: one knocks three; three knock ten; overhead, it spreads out of frame. */
export const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(72);
  const b1 = 72;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #1c2850, #04060d 75%)" }}>
      <SlowZoom durationInFrames={d} from={1.35} to={1.0} origin="50% 70%">
        <Svg>
          <DominoField f={30 + f * 0.75} />
        </Svg>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        {f < b1 ? (
          <Tag from={4} size={60} color={colors.hzAmber}>
            1 → 3
          </Tag>
        ) : (
          <Tag from={b1} size={60} color={colors.hzRed}>
            3 → 10
          </Tag>
        )}
      </div>
    </AbsoluteFill>
  );
};

/** 73: a hand tries to hold one domino up; the ones behind push it over anyway. */
export const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(73);
  const items = Array.from({ length: 7 }, () => ({}));
  const held = 4;
  const fallAt = (i: number) => (i < held ? 6 + i * 8 : i === held ? 58 : 58 + (i - held) * 6);
  const handIn = ramp(f, 0, 20);
  const pushed = ramp(f, 54, 70);
  const hx = 300 + held * 230 + 64;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 60%, #1c2850, #04060d 70%)" }}>
      <SlowZoom durationInFrames={d} from={1.05} to={1.1} origin="55% 70%">
        <Svg>
          <DominoRow f={f} items={items} fallAt={fallAt} x0={300} base={820} spacing={230} />
          {/* hand from above, pushed aside */}
          <g transform={`translate(${lerp(hx + 260, hx + 30, handIn) + pushed * 320},${lerp(-200, 440, handIn) - pushed * 140}) rotate(${pushed * 30})`}>
            <rect x={-40} y={-600} width={110} height={600} fill="#26324a" />
            <path d="M-50,0 L80,0 L80,120 Q80,150 50,150 L-20,150 Q-50,150 -50,120Z" fill="#c68a62" stroke="#0b0f1c" strokeWidth={5} />
            <rect x={-80} y={40} width={36} height={90} rx={18} fill="#c68a62" stroke="#0b0f1c" strokeWidth={5} />
          </g>
        </Svg>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={10} size={50} color={colors.hzAmber}>
          EASY TO START · HARD TO STOP
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 74: dominoes falling too fast to see. */
export const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(74);
  const items = Array.from({ length: 40 }, () => ({}));
  const fallAt = (i: number) => 2 + i * 4.5;
  const pan = ramp(f, 0, d, 0, 7600, Easing.in(Easing.quad));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 60%, #1c2850, #04060d 70%)" }}>
      <Svg>
        <defs>
          <filter id="blurX">
            <feGaussianBlur stdDeviation={`${Math.min(14, 2 + f / 8)} 0`} />
          </filter>
        </defs>
        <g transform={`translate(${-pan},0)`} filter="url(#blurX)">
          <DominoRow f={f} items={items} fallAt={fallAt} x0={300} base={800} spacing={200} fallFrames={() => 5} />
        </g>
      </Svg>
    </AbsoluteFill>
  );
};

/** 75: OPERATORS: SECONDS | MACHINES: MILLISECONDS. */
export const Shot75: React.FC = () => {
  const d = shotLen(75);
  const a = useEnter(2);
  const b = useEnter(47);
  const half = (p: number, label: string, unit: string, c: string, bg: string) => (
    <div style={{ flex: 1, background: bg, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 20, opacity: p }}>
      <div style={{ fontFamily: fonts.mono, fontSize: 60, letterSpacing: 8, color: "rgba(244,239,226,0.75)" }}>{label}</div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 110, color: c, scale: String(interpolate(p, [0, 1], [1.2, 1])) }}>{unit}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#03060e" }}>
      <SlowZoom durationInFrames={d} to={1.04}>
        <AbsoluteFill style={{ flexDirection: "row" }}>
          {half(a, "OPERATORS", "SECONDS", colors.hzAmber, "#0b1329")}
          <div style={{ width: 8, background: "#0b0f1c" }} />
          {half(b, "MACHINES", "MILLISECONDS", colors.hzRed, "#160b14")}
        </AbsoluteFill>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 76: operators on their feet; screens flash red. */
export const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(76);
  const strobe = 0.05 + 0.07 * (0.5 + 0.5 * Math.sin((f / 30) * Math.PI * 2));
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1} to={1.08} origin="50% 60%">
        <ControlRoom hz={Math.round(lerp(58.9, 58.4, ramp(f, 0, d)) * 100) / 100} alarm={1} reserves={0.02} operatorLook={0.6} />
      </SlowZoom>
      <AbsoluteFill style={{ background: colors.hzRed, opacity: strobe, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};

/** Island seams across the Eastern grid (lon/lat polylines). */
const SEAMS: [number, number][][] = [
  [[-90, 49], [-89, 44], [-88, 39], [-89, 33], [-89.5, 29]],
  [[-84, 47], [-83, 42], [-82, 37], [-82.5, 32], [-81, 25]],
  [[-97, 42], [-92, 40], [-88, 39], [-84, 38], [-79, 37.5], [-75, 37]],
  [[-80, 45], [-78, 42], [-76, 39.5]],
];
/** Island centers with the frame offset they go dark at (shot 78). */
const ISLANDS: [number, number, number][] = [
  [-95, 45, 4], [-86, 45, 10], [-79, 43, 0], [-74, 42, 16], [-93, 35, 8], [-86, 34, 14], [-80, 34, 20], [-83, 29, 99],
];

const IslandMap: React.FC<{ crack: number; dark: (i: number) => number }> = ({ crack, dark }) => (
  <USMap west={0.25} texas={0.25} east={0.95} eastColor={colors.window}>
    {ISLANDS.map(([lo, la], i) => {
      const [x, y] = project(lo, la);
      const o = dark(i);
      return o > 0 ? <circle key={i} cx={x} cy={y} r={190} fill="#0a1124" opacity={o} style={{ filter: "blur(30px)" }} /> : null;
    })}
    {SEAMS.map((s, i) => {
      const pts = s.map(([lo, la]) => project(lo, la));
      return (
        <path
          key={i}
          d={pts.map((p, k) => `${k ? "L" : "M"}${p[0]},${p[1]}`).join("")}
          stroke="#05070f"
          strokeWidth={16}
          fill="none"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - clamp(crack * 1.5 - i * 0.15)}
        />
      );
    })}
  </USMap>
);

/** 77: 3:16 a.m.: the Eastern grid breaks into islands. */
export const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(77);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.1} to={1.15} origin="66% 48%">
        <IslandMap crack={ramp(f, at(77, "S109:breaks") - 6, d)} dark={() => 0} />
      </SlowZoom>
      <ClockBox time="3:16 AM" temp="−25°F" hz="58.2 Hz" hzColor={hzColor(58.2)} />
    </GridBackground>
  );
};

/** 78: most islands go dark; then the like-and-subscribe reminder in the music-only hold. */
export const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(78);
  const remind = REMIND_FROM - s.from;
  const away = ramp(f, remind - 6, remind + 4);
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (w: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * 30);
  return (
    <GridBackground>
      <AbsoluteFill style={{ opacity: 1 - away }}>
        <SlowZoom durationInFrames={remind} from={1.15} to={1.18} origin="66% 48%">
          <IslandMap crack={1} dark={(i) => ramp(f, ISLANDS[i][2], ISLANDS[i][2] + 8)} />
        </SlowZoom>
        <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
          <Tag from={6} size={56} color={colors.hzRed}>
            DARK
          </Tag>
        </div>
      </AbsoluteFill>
      {f >= remind - 6 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <LikeSubscribe g={f - remind} clicks={[clickAt("like"), clickAt("subscribe"), clickAt("support")]} title="ENJOYING THE VIDEO?" />
        </AbsoluteFill>
      ) : null}
    </GridBackground>
  );
};

/** 79: the snowy street, every window black, only wind (music only). */
export const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(79);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 10) }}>
      <SlowZoom durationInFrames={d} from={1.04} to={1.09} origin="50% 65%">
        <Street lit={() => 0} lamps={0} snow={0.9} />
      </SlowZoom>
    </AbsoluteFill>
  );
};
