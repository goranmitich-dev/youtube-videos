import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { colors, fonts, LAB, LabKey, TAG } from "../theme";
import { ramp } from "./common";

/*
 * 2D parts for the AI-race video: document cards with source tags, typed quotes with
 * underlines, lab car icons, gauges and bars. Labels stay in the top two-thirds.
 */

export type TagKind = keyof typeof TAG;
const TAG_TEXT: Record<TagKind, string> = { words: "THEIR OWN WORDS", happened: "THIS REALLY HAPPENED", planned: "PLANNED / PROTOTYPE" };

/** Source tag: a stamped label in the tag color. */
export const SourceTag: React.FC<{ kind: TagKind; from?: number; style?: React.CSSProperties; text?: string }> = ({ kind, from = 0, style, text }) => {
  const p = useEnter(from, 14, 14);
  return (
    <div
      style={{
        display: "inline-block",
        border: `4px solid ${TAG[kind]}`,
        color: TAG[kind],
        background: "rgba(244,239,226,0.95)",
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: 30,
        letterSpacing: 3,
        padding: "6px 18px",
        rotate: "-2deg",
        opacity: Math.min(1, p * 1.5),
        scale: String(interpolate(p, [0, 1], [1.3, 1])),
        whiteSpace: "nowrap",
        ...style,
      }}
    >
      {text ?? TAG_TEXT[kind]}
    </div>
  );
};

/** Dark backdrop for 2D cards (navy with a faint grid and a soft center light). */
export const Bg: React.FC<{ children?: React.ReactNode; tint?: string }> = ({ children, tint = colors.navy }) => (
  <AbsoluteFill
    style={{
      backgroundColor: tint,
      backgroundImage: `radial-gradient(ellipse at 50% 40%, rgba(70,100,170,0.22) 0%, rgba(0,0,0,0) 62%), linear-gradient(${colors.grid} 1px, transparent 1px), linear-gradient(90deg, ${colors.grid} 1px, transparent 1px)`,
      backgroundSize: "100% 100%, 60px 60px, 60px 60px",
    }}
  >
    {children}
  </AbsoluteFill>
);

/** A plain paper document: header (source · date), optional title, body. No logos. */
export const Doc: React.FC<{
  source: string;
  date?: string;
  title?: React.ReactNode;
  children?: React.ReactNode;
  tag?: TagKind;
  tagText?: string;
  from?: number;
  x?: number;
  y?: number;
  w?: number;
  rot?: number;
  dim?: number;
}> = ({ source, date, title, children, tag, tagText, from = 0, x = 960, y = 440, w = 1320, rot = -0.8, dim = 0 }) => {
  const p = useEnter(from, 200, 16);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        translate: "-50% -50%",
        rotate: `${rot}deg`,
        background: "#f7f5ef",
        color: colors.ink,
        padding: "30px 50px 40px",
        boxShadow: "16px 18px 0 rgba(0,0,0,0.45)",
        opacity: p * (1 - 0.65 * dim),
        transform: `translateY(${interpolate(p, [0, 1], [40, 0])}px)`,
        filter: dim > 0 ? `brightness(${1 - 0.4 * dim})` : undefined,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontSize: 26, letterSpacing: 3, color: "#555", borderBottom: "3px solid #1a1a1a", paddingBottom: 12, marginBottom: title || children ? 22 : 0 }}>
        <span style={{ fontWeight: 600 }}>{source}</span>
        {date ? <span>{date}</span> : null}
      </div>
      {title ? <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 60, lineHeight: 1.1 }}>{title}</div> : null}
      {children}
      {tag ? (
        <div style={{ position: "absolute", top: -30, right: 34 }}>
          <SourceTag kind={tag} from={from + 10} text={tagText} />
        </div>
      ) : null}
    </div>
  );
};

/**
 * A quote that types on word by word between frames a and b. Words in `hi` (lowercase, no
 * punctuation) get a red underline that draws on at `hiAt` (default: when typing is done).
 */
export const Quote: React.FC<{ text: string; a: number; b: number; hi?: string[]; hiAt?: number; size?: number; color?: string; hiColor?: string; italic?: boolean; style?: React.CSSProperties }> = ({
  text,
  a,
  b,
  hi = [],
  hiAt,
  size = 54,
  color = colors.ink,
  hiColor = colors.redBright,
  italic = false,
  style,
}) => {
  const f = useCurrentFrame();
  const words = text.split(" ");
  const shown = Math.floor(interpolate(f, [a, b], [0, words.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const u = ramp(f, hiAt ?? b, (hiAt ?? b) + 14);
  const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");
  return (
    <div style={{ fontFamily: fonts.serif, fontWeight: 600, fontSize: size, lineHeight: 1.28, color, fontStyle: italic ? "italic" : undefined, ...style }}>
      {words.map((w, i) => {
        const isHi = hi.map(norm).includes(norm(w));
        return (
          <span key={i} style={{ opacity: i < shown ? 1 : 0, position: "relative" }}>
            {w}
            {isHi && i < shown ? (
              <span style={{ position: "absolute", left: 0, bottom: -4, height: 6, width: `${u * 100}%`, background: hiColor }} />
            ) : null}
            {i < words.length - 1 ? " " : ""}
          </span>
        );
      })}
    </div>
  );
};

/** A big quote on the navy backdrop, in white serif, with its source line underneath. */
export const BigQuote: React.FC<{ text: string; a: number; b: number; hi?: string[]; source?: string; tag?: TagKind; size?: number; y?: number }> = ({ text, a, b, hi, source, tag, size = 70, y = 400 }) => {
  const s = useEnter(a + 4);
  return (
    <div style={{ position: "absolute", left: 200, right: 200, top: y, translate: "0 -50%", textAlign: "center" }}>
      <Quote text={text} a={a} b={b} hi={hi} size={size} color={colors.white} hiColor={colors.gold} />
      {source ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.frost, marginTop: 30, opacity: s }}>{source}</div> : null}
      {tag ? (
        <div style={{ marginTop: 24 }}>
          <SourceTag kind={tag} from={a + 8} />
        </div>
      ) : null}
    </div>
  );
};

/** A little race-car icon (side view) in the lab color. */
export const CarIcon: React.FC<{ lab?: LabKey; color?: string; size?: number; brake?: number; style?: React.CSSProperties; label?: boolean }> = ({ lab, color, size = 220, brake = 0, style, label = false }) => {
  const c = color ?? (lab ? LAB[lab] : "#9aa3ad");
  return (
    <div style={{ display: "inline-flex", flexDirection: "column", alignItems: "center", ...style }}>
      <svg width={size} height={size * 0.45} viewBox="0 0 200 90">
        <path d="M14 58 L30 40 L70 36 L92 18 L140 18 L160 36 L188 42 L190 62 L14 62 Z" fill={c} stroke="#0c0f18" strokeWidth={5} strokeLinejoin="round" />
        <path d="M98 24 L136 24 L150 36 L88 36 Z" fill="#1b2130" />
        <rect x={6} y={24} width={26} height={7} fill={c} stroke="#0c0f18" strokeWidth={4} />
        <rect x={16} y={30} width={5} height={14} fill="#0c0f18" />
        <circle cx={52} cy={64} r={16} fill="#15171d" stroke="#0c0f18" strokeWidth={4} />
        <circle cx={156} cy={64} r={16} fill="#15171d" stroke="#0c0f18" strokeWidth={4} />
        <circle cx={52} cy={64} r={6} fill="#9aa3ad" />
        <circle cx={156} cy={64} r={6} fill="#9aa3ad" />
        <rect x={10} y={44} width={8} height={10} fill={brake > 0.05 ? "#ff3b30" : "#4a1010"} />
        {brake > 0.05 ? <circle cx={10} cy={49} r={14} fill="#ff3b30" opacity={0.35 * brake} /> : null}
      </svg>
      {label && lab ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: size * 0.17, letterSpacing: 3, color: c, marginTop: 6 }}>LAB {lab}</div> : null}
    </div>
  );
};

/** Lab name plate in its color. */
export const LabPlate: React.FC<{ lab: LabKey; from?: number; size?: number; style?: React.CSSProperties; text?: string }> = ({ lab, from = 0, size = 56, style, text }) => {
  const p = useEnter(from, 14, 14);
  return (
    <div
      style={{ whiteSpace: "nowrap",
        display: "inline-block",
        background: LAB[lab],
        color: "#0c0f18",
        fontFamily: fonts.mono,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: 5,
        padding: "8px 26px",
        border: "4px solid #0c0f18",
        boxShadow: "8px 10px 0 rgba(0,0,0,0.4)",
        opacity: Math.min(1, p * 1.5),
        scale: String(0.85 + 0.15 * p),
        ...style,
      }}
    >
      {text ?? `LAB ${lab}`}
    </div>
  );
};

/** Semicircle gauge with a needle; v in [0,1]; red zone from `red`. */
export const Gauge: React.FC<{ v: number; label: string; x?: number; y?: number; size?: number; red?: number; lo?: number; ticks?: string[] }> = ({ v, label, x = 960, y = 470, size = 560, red = 0.8, lo, ticks }) => {
  const r = size / 2;
  const ang = (t: number) => Math.PI * (1 - t);
  const pt = (t: number, rr: number) => [r + rr * Math.cos(ang(t)), r - rr * Math.sin(ang(t))];
  const arc = (a: number, b: number, rr: number) => {
    const [x1, y1] = pt(a, rr);
    const [x2, y2] = pt(b, rr);
    return `M${x1},${y1} A${rr},${rr} 0 0 1 ${x2},${y2}`;
  };
  const [nx, ny] = pt(Math.max(0, Math.min(1, v)), r * 0.78);
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", display: "flex", flexDirection: "column", alignItems: "center" }}>
      <svg width={size} height={r + 30} style={{ overflow: "visible" }}>
        <path d={arc(0, 1, r * 0.9)} fill="none" stroke="#2c3a5c" strokeWidth={34} />
        <path d={arc(lo ?? 0.25, red, r * 0.9)} fill="none" stroke={colors.ok} strokeWidth={34} opacity={0.8} />
        <path d={arc(red, 1, r * 0.9)} fill="none" stroke={colors.alert} strokeWidth={34} />
        {lo !== undefined ? <path d={arc(0, lo, r * 0.9)} fill="none" stroke={colors.alert} strokeWidth={34} /> : null}
        <line x1={r} y1={r} x2={nx} y2={ny} stroke={colors.white} strokeWidth={12} strokeLinecap="round" />
        <circle cx={r} cy={r} r={22} fill={colors.gold} stroke="#0c0f18" strokeWidth={5} />
        {ticks?.map((t, i) => {
          const [tx, ty] = pt(i / (ticks.length - 1), r * 1.08);
          return (
            <text key={i} x={tx} y={ty} fill={colors.frost} fontFamily="IBM Plex Mono" fontSize={24} textAnchor="middle">
              {t}
            </text>
          );
        })}
      </svg>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 4, color: colors.white, marginTop: 6 }}>{label}</div>
    </div>
  );
};

/** Vertical bar with a value label above it; h = 0–1 of maxH. */
export const VBar: React.FC<{ x: number; base?: number; maxH?: number; h: number; w?: number; color: string; value: React.ReactNode; label: string; p?: number }> = ({ x, base = 760, maxH = 560, h, w = 260, color, value, label, p = 1 }) => (
  <div style={{ position: "absolute", left: x, top: base, translate: "-50% 0" }}>
    <div style={{ position: "absolute", bottom: 0, left: -w / 2, width: w, height: maxH * h * p, background: color, border: "4px solid #0c0f18", boxShadow: "10px 10px 0 rgba(0,0,0,0.35)" }} />
    <div style={{ position: "absolute", bottom: maxH * h * p + 16, left: -300, width: 600, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.white, opacity: Math.min(1, p * 2) }}>{value}</div>
    <div style={{ position: "absolute", top: 14, left: -300, width: 600, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 3, color: colors.frost }}>{label}</div>
  </div>
);

/** Simple flat icon set (SVG), drawn in the channel style. */
export const Icon: React.FC<{ kind: "tower" | "plant" | "reactor" | "dc" | "tap" | "chip" | "clipboard" | "pen" | "calendar" | "robot" | "gavel" | "book" | "office" | "phone" | "mic" | "jar" | "bolt" | "tree" | "bird" | "insulator" | "plug" | "sat" | "shield" | "whistle" | "meter" | "chair" | "news"; size?: number; color?: string; style?: React.CSSProperties }> = ({ kind, size = 200, color = "#c9d3e6", style }) => {
  const s = { fill: color, stroke: "#0c0f18", strokeWidth: 5, strokeLinejoin: "round" as const };
  const d: Record<string, React.ReactNode> = {
    tower: (
      <g>
        <path d="M40 190 L90 20 L110 20 L160 190" fill="none" stroke={color} strokeWidth={10} />
        <path d="M20 60 H180 M40 110 H160" stroke={color} strokeWidth={10} />
        <path d="M55 140 L145 90 M55 90 L145 140" stroke={color} strokeWidth={6} />
      </g>
    ),
    plant: (
      <g>
        <path d="M30 190 L45 60 Q70 40 95 60 L110 190 Z" {...s} />
        <rect x={110} y={120} width={70} height={70} {...s} />
        <circle cx={70} cy={40} r={18} fill="#e8ecf2" />
        <circle cx={88} cy={22} r={14} fill="#e8ecf2" />
      </g>
    ),
    reactor: (
      <g>
        <path d="M50 190 Q70 110 55 40 L145 40 Q130 110 150 190 Z" {...s} />
        <circle cx={90} cy={26} r={16} fill="#e8ecf2" />
        <circle cx={112} cy={14} r={12} fill="#e8ecf2" />
      </g>
    ),
    dc: (
      <g>
        <rect x={20} y={60} width={160} height={120} {...s} />
        {[0, 1, 2, 3].map((k) => (
          <rect key={k} x={36 + k * 36} y={80} width={22} height={84} fill="#1b2130" />
        ))}
        {[0, 1, 2, 3].map((k) => (
          <circle key={k} cx={47 + k * 36} cy={92} r={4} fill="#3ccf6e" />
        ))}
        <rect x={30} y={40} width={50} height={20} {...s} />
        <rect x={110} y={40} width={50} height={20} {...s} />
      </g>
    ),
    tap: (
      <g>
        <path d="M30 70 H120 Q150 70 150 100 V120 H125 V100 H30 Z" {...s} />
        <rect x={60} y={40} width={20} height={30} {...s} />
        <path d="M137 135 Q127 160 137 175 Q147 160 137 135 Z" fill="#5fd4ff" />
      </g>
    ),
    chip: (
      <g>
        <rect x={45} y={45} width={110} height={110} rx={10} {...s} />
        <rect x={75} y={75} width={50} height={50} fill="#0c0f18" />
        {[0, 1, 2, 3].map((k) => (
          <g key={k}>
            <rect x={62 + k * 24} y={22} width={8} height={22} fill={color} />
            <rect x={62 + k * 24} y={156} width={8} height={22} fill={color} />
            <rect x={22} y={62 + k * 24} width={22} height={8} fill={color} />
            <rect x={156} y={62 + k * 24} width={22} height={8} fill={color} />
          </g>
        ))}
      </g>
    ),
    clipboard: (
      <g>
        <rect x={40} y={30} width={120} height={160} rx={8} {...s} />
        <rect x={75} y={18} width={50} height={26} rx={6} fill="#6b5a3a" stroke="#0c0f18" strokeWidth={5} />
        {[0, 1, 2, 3].map((k) => (
          <rect key={k} x={60} y={70 + k * 28} width={80} height={8} fill="#8a93a6" />
        ))}
      </g>
    ),
    pen: <path d="M40 170 L50 130 L140 40 L170 70 L80 160 Z M40 170 L80 160" {...s} />,
    calendar: (
      <g>
        <rect x={30} y={40} width={140} height={140} {...s} />
        <rect x={30} y={40} width={140} height={34} fill={colors.redBright} stroke="#0c0f18" strokeWidth={5} />
      </g>
    ),
    robot: (
      <g>
        <rect x={60} y={50} width={80} height={60} rx={10} {...s} />
        <circle cx={85} cy={80} r={8} fill="#5fd4ff" />
        <circle cx={115} cy={80} r={8} fill="#5fd4ff" />
        <rect x={70} y={115} width={60} height={60} {...s} />
        <line x1={100} y1={50} x2={100} y2={30} stroke={color} strokeWidth={6} />
        <circle cx={100} cy={26} r={7} fill={colors.gold} />
      </g>
    ),
    gavel: (
      <g>
        <rect x={30} y={160} width={100} height={20} {...s} />
        <rect x={70} y={40} width={80} height={40} rx={6} transform="rotate(-30 110 60)" {...s} />
        <rect x={98} y={70} width={14} height={90} transform="rotate(-30 105 115)" {...s} />
      </g>
    ),
    book: (
      <g>
        <rect x={40} y={30} width={120} height={150} {...s} />
        <rect x={40} y={30} width={18} height={150} fill="#0c0f18" opacity={0.4} />
      </g>
    ),
    office: (
      <g>
        <rect x={30} y={80} width={140} height={100} {...s} />
        <polygon points="20,82 100,30 180,82" {...s} />
        {[0, 1, 2, 3].map((k) => (
          <rect key={k} x={46 + k * 32} y={100} width={14} height={70} fill="#0c0f18" opacity={0.35} />
        ))}
      </g>
    ),
    phone: (
      <g>
        <rect x={60} y={20} width={80} height={160} rx={14} {...s} />
        <rect x={70} y={40} width={60} height={110} fill="#1b2130" />
      </g>
    ),
    mic: (
      <g>
        <rect x={80} y={30} width={40} height={80} rx={20} {...s} />
        <path d="M65 90 Q65 130 100 130 Q135 130 135 90" fill="none" stroke={color} strokeWidth={8} />
        <rect x={96} y={130} width={8} height={40} fill={color} />
        <rect x={70} y={170} width={60} height={10} fill={color} />
      </g>
    ),
    jar: (
      <g>
        <path d="M55 60 H145 V170 Q145 185 130 185 H70 Q55 185 55 170 Z" fill="rgba(200,220,255,0.25)" stroke={color} strokeWidth={6} />
        <rect x={60} y={42} width={80} height={18} {...s} />
        <circle cx={85} cy={165} r={14} fill={colors.gold} stroke="#0c0f18" strokeWidth={4} />
        <circle cx={112} cy={168} r={14} fill={colors.gold} stroke="#0c0f18" strokeWidth={4} />
      </g>
    ),
    bolt: <polygon points="110,10 50,110 95,110 80,190 150,80 105,80" fill={colors.gold} stroke="#0c0f18" strokeWidth={5} strokeLinejoin="round" />,
    tree: (
      <g>
        <rect x={90} y={120} width={20} height={60} fill="#6b4a2c" />
        <circle cx={100} cy={90} r={55} fill="#3f6b45" stroke="#0c0f18" strokeWidth={5} />
      </g>
    ),
    bird: <path d="M30 100 Q70 60 100 100 Q130 60 170 100 Q130 85 100 115 Q70 85 30 100 Z" fill={color} stroke="#0c0f18" strokeWidth={4} />,
    insulator: (
      <g>
        <rect x={95} y={20} width={10} height={160} fill={color} />
        {[0, 1, 2, 3, 4].map((k) => (
          <ellipse key={k} cx={100} cy={45 + k * 28} rx={40} ry={11} fill="#8fb6e8" stroke="#0c0f18" strokeWidth={4} />
        ))}
      </g>
    ),
    plug: (
      <g>
        <rect x={60} y={90} width={80} height={60} rx={8} {...s} />
        <rect x={75} y={60} width={12} height={32} fill={color} stroke="#0c0f18" strokeWidth={3} />
        <rect x={113} y={60} width={12} height={32} fill={color} stroke="#0c0f18" strokeWidth={3} />
        <path d="M100 150 Q100 175 140 180 Q180 185 180 200" fill="none" stroke={color} strokeWidth={10} />
      </g>
    ),
    sat: (
      <g>
        <rect x={80} y={70} width={40} height={60} {...s} />
        <rect x={10} y={80} width={62} height={40} fill="#2f6fd6" stroke="#0c0f18" strokeWidth={4} />
        <rect x={128} y={80} width={62} height={40} fill="#2f6fd6" stroke="#0c0f18" strokeWidth={4} />
      </g>
    ),
    shield: <path d="M100 20 L170 45 Q170 140 100 185 Q30 140 30 45 Z" {...s} />,
    whistle: (
      <g>
        <path d="M30 90 H120 Q170 90 170 130 Q170 170 125 170 Q85 170 80 130 H30 Z" {...s} />
        <circle cx={125} cy={130} r={14} fill="#0c0f18" />
      </g>
    ),
    meter: (
      <g>
        <circle cx={100} cy={100} r={75} {...s} />
        <rect x={60} y={80} width={80} height={28} fill="#0c0f18" />
        <text x={100} y={102} textAnchor="middle" fill="#5fd4ff" fontFamily="IBM Plex Mono" fontSize={22}>
          0042
        </text>
      </g>
    ),
    chair: (
      <g>
        <rect x={60} y={30} width={80} height={80} rx={8} {...s} />
        <rect x={50} y={110} width={100} height={22} {...s} />
        <rect x={60} y={132} width={10} height={50} fill={color} />
        <rect x={130} y={132} width={10} height={50} fill={color} />
      </g>
    ),
    news: (
      <g>
        <rect x={25} y={30} width={150} height={150} {...s} />
        <rect x={40} y={45} width={120} height={20} fill="#0c0f18" />
      </g>
    ),
  };
  return (
    <svg width={size} height={size} viewBox="0 0 200 200" style={style}>
      {d[kind]}
    </svg>
  );
};

/** Absolutely positioned wrapper that pops in at `from`. */
export const Pop: React.FC<{ x: number; y: number; from?: number; children: React.ReactNode; out?: number }> = ({ x, y, from = 0, children, out = 0 }) => {
  const p = useEnter(from, 14, 16);
  return <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: Math.min(1, p * 1.4) * (1 - out), scale: String(0.7 + 0.3 * p) }}>{children}</div>;
};

/** Mono label line, centered at y. */
export const Line1: React.FC<{ text: React.ReactNode; y: number; from?: number; size?: number; color?: string; out?: number }> = ({ text, y, from = 0, size = 52, color = colors.white, out = 0 }) => {
  const p = useEnter(from, 200, 14);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, translate: "0 -50%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: size, letterSpacing: 4, color, opacity: p * (1 - out), transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)` }}>
      {text}
    </div>
  );
};
