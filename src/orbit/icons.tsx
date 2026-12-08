// Flat line icons for the 2D explainer shots (200×200 viewBox, white strokes on navy).
import React from "react";
import { colors } from "./theme";

type P = { size?: number; color?: string; accent?: string; style?: React.CSSProperties; dim?: number };
const W = colors.white;
const sw = 7;

const Svg: React.FC<{ size: number; style?: React.CSSProperties; dim?: number; children: React.ReactNode }> = ({ size, style, dim = 0, children }) => (
  <svg width={size} height={size} viewBox="0 0 200 200" style={{ overflow: "visible", opacity: 1 - dim * 0.75, filter: dim > 0 ? `grayscale(${dim})` : undefined, ...style }}>
    <g fill="none" stroke="currentColor" strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round">
      {children}
    </g>
  </svg>
);

export const SatIcon: React.FC<P & { broken?: number }> = ({ size = 200, color = W, accent = colors.panel, style, dim, broken = 0 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <g transform={`translate(${-broken * 18} ${broken * 10}) rotate(${-broken * 20} 60 100)`}>
        <rect x={14} y={78} width={46} height={44} fill={accent} stroke="currentColor" />
        <line x1={37} y1={78} x2={37} y2={122} strokeWidth={3} />
      </g>
      <g transform={`translate(${broken * 4} ${-broken * 8}) rotate(${broken * 12} 100 100)`}>
        <line x1={60} y1={100} x2={78} y2={100} />
        <line x1={122} y1={100} x2={140} y2={100} />
        <rect x={78} y={78} width={44} height={44} fill={colors.gold} stroke="currentColor" />
        <path d="M100 78 L100 62 M88 56 Q100 46 112 56" />
      </g>
      <g transform={`translate(${broken * 20} ${broken * 14}) rotate(${broken * 25} 160 100)`}>
        <rect x={140} y={78} width={46} height={44} fill={accent} stroke="currentColor" />
        <line x1={163} y1={78} x2={163} y2={122} strokeWidth={3} />
      </g>
    </Svg>
  </div>
);

export const MissileIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M100 14 Q118 40 118 70 L118 150 L82 150 L82 70 Q82 40 100 14 Z" fill="#9aa3ad" />
      <path d="M82 120 L58 158 L82 150 M118 120 L142 158 L118 150" fill="#6b7480" />
      <path d="M90 158 Q100 196 110 158" stroke={colors.orange} fill={colors.gold} />
    </Svg>
  </div>
);

export const StationIcon: React.FC<P & { alert?: number }> = ({ size = 200, color = W, style, dim, alert = 0 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <line x1={14} y1={100} x2={186} y2={100} />
      {[24, 52, 148, 176].map((x) => (
        <rect key={x} x={x - 11} y={52} width={22} height={96} fill={colors.gold} strokeWidth={4} />
      ))}
      <rect x={78} y={84} width={44} height={32} rx={8} fill="#dfe3e8" />
      <rect x={92} y={116} width={16} height={34} fill="#dfe3e8" />
      <path d="M88 150 L112 150 L106 176 L94 176 Z" fill="#fff" />
      {alert > 0 ? <circle cx={100} cy={64} r={12} fill={colors.alert} stroke="none" opacity={alert} /> : null}
    </Svg>
  </div>
);

export const ShipIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M20 120 L180 120 L160 158 L40 158 Z" fill="#b23a32" />
      <rect x={44} y={92} width={28} height={28} fill="#d98b3a" />
      <rect x={74} y={92} width={28} height={28} fill="#5fa8d3" />
      <rect x={104} y={92} width={28} height={28} fill="#4fa26b" />
      <rect x={140} y={66} width={26} height={54} fill="#e9ebee" />
      <path d="M8 172 Q30 162 52 172 T96 172 T140 172 T192 172" strokeWidth={5} />
    </Svg>
  </div>
);

export const PlaneIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M100 18 Q112 30 112 60 L112 88 L184 122 L184 138 L112 118 L112 158 L134 174 L134 186 L100 176 L66 186 L66 174 L88 158 L88 118 L16 138 L16 122 L88 88 L88 60 Q88 30 100 18 Z" fill="#dfe3e8" />
    </Svg>
  </div>
);

export const RigIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M50 160 L60 96 M150 160 L140 96 M60 96 L140 96 M55 128 L145 128" />
      <rect x={44} y={72} width={112} height={24} fill="#d98b3a" />
      <path d="M120 72 L130 20 L140 72 M125 46 L135 46" />
      <rect x={60} y={48} width={34} height={24} fill="#e9ebee" />
      <path d="M8 172 Q30 162 52 172 T96 172 T140 172 T192 172" strokeWidth={5} />
    </Svg>
  </div>
);

export const HouseDishIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M30 100 L100 44 L170 100" />
      <rect x={46} y={96} width={108} height={72} fill={colors.navyLight} />
      <rect x={66} y={116} width={26} height={22} fill={colors.window} />
      <rect x={112} y={122} width={24} height={46} fill="#6b4128" />
      <path d="M120 56 Q150 40 164 70 Z" fill="#e9ebee" />
      <line x1={142} y1={62} x2={150} y2={80} />
      <line x1={10} y1={170} x2={190} y2={170} />
    </Svg>
  </div>
);

export const TentIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M20 160 L100 50 L180 160 Z" fill="#4f7c5a" />
      <path d="M100 50 L80 160 M100 50 L120 160" />
      <rect x={86} y={72} width={28} height={28} fill="#fff" stroke="none" />
      <path d="M100 76 L100 96 M90 86 L110 86" stroke={colors.alert} strokeWidth={6} />
      <line x1={8} y1={162} x2={192} y2={162} />
    </Svg>
  </div>
);

export const RadioIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <rect x={46} y={70} width={108} height={96} rx={10} fill="#56614a" />
      <circle cx={80} cy={118} r={20} />
      <rect x={112} y={96} width={28} height={14} />
      <line x1={136} y1={70} x2={160} y2={16} />
      <path d="M150 30 Q170 26 172 44 M140 18 Q178 10 184 46" strokeWidth={4} />
    </Svg>
  </div>
);

export const HospitalIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <rect x={34} y={50} width={132} height={120} fill="#e9ebee" />
      <path d="M100 66 L100 112 M77 89 L123 89" stroke={colors.alert} strokeWidth={14} />
      <rect x={86} y={130} width={28} height={40} fill={colors.navyLight} />
    </Svg>
  </div>
);

export const BankIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M24 72 L100 30 L176 72 Z" fill="#c9bd99" />
      {[48, 84, 116, 152].map((x) => (
        <line key={x} x1={x} y1={82} x2={x} y2={150} strokeWidth={12} />
      ))}
      <rect x={24} y={152} width={152} height={18} fill="#c9bd99" />
    </Svg>
  </div>
);

export const WifiIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M30 80 Q100 20 170 80 M54 106 Q100 66 146 106 M78 132 Q100 112 122 132" strokeWidth={12} />
      <circle cx={100} cy={160} r={10} fill="currentColor" />
    </Svg>
  </div>
);

export const ServerIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      {[30, 80, 130].map((y) => (
        <g key={y}>
          <rect x={40} y={y} width={120} height={42} rx={6} fill="#20262f" />
          <circle cx={62} cy={y + 21} r={6} fill={colors.ok} stroke="none" />
          <line x1={84} y1={y + 21} x2={140} y2={y + 21} strokeWidth={4} />
        </g>
      ))}
    </Svg>
  </div>
);

export const CarIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M20 130 L30 98 Q36 84 52 84 L130 84 Q144 84 152 96 L172 110 Q186 114 186 128 L186 140 L20 140 Z" fill="#c0392b" />
      <path d="M58 88 L66 110 L106 110 L106 88 M114 88 L114 110 L148 110 L136 92" strokeWidth={5} />
      <circle cx={56} cy={142} r={18} fill="#1a1a1a" />
      <circle cx={150} cy={142} r={18} fill="#1a1a1a" />
    </Svg>
  </div>
);

export const BaseballIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <circle cx={100} cy={100} r={70} fill="#f4f1e8" />
      <path d="M52 50 Q76 100 52 150 M148 50 Q124 100 148 150" stroke={colors.alert} strokeWidth={5} />
    </Svg>
  </div>
);

export const ChipIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M70 80 L128 64 L140 112 L96 134 L64 116 Z" fill="#b9c0c8" />
      <path d="M86 88 L118 82" strokeWidth={3} />
    </Svg>
  </div>
);

export const CityIcon: React.FC<P & { lit?: number }> = ({ size = 200, color = W, style, dim, lit = 1 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      {[
        [20, 90, 34, 80],
        [56, 50, 36, 120],
        [94, 74, 30, 96],
        [126, 36, 30, 134],
        [158, 100, 26, 70],
      ].map(([x, y, w, h]) => (
        <g key={x}>
          <rect x={x} y={y} width={w} height={h} fill={colors.navyLight} />
          {Array.from({ length: Math.floor(h / 22) }, (_, k) => (
            <rect key={k} x={x + 8} y={y + 10 + k * 22} width={w - 16} height={8} fill={colors.window} stroke="none" opacity={lit} />
          ))}
        </g>
      ))}
      <line x1={8} y1={170} x2={192} y2={170} />
    </Svg>
  </div>
);

export const RocketIcon: React.FC<P & { flame?: number }> = ({ size = 200, color = W, style, dim, flame = 0 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M100 10 Q120 34 120 64 L120 158 L80 158 L80 64 Q80 34 100 10 Z" fill="#eef1f4" />
      <rect x={80} y={70} width={40} height={14} fill="#20262f" stroke="none" />
      <path d="M80 130 L62 166 L80 158 M120 130 L138 166 L120 158" fill="#b9c0c8" />
      {flame > 0 ? <path d={`M86 162 Q100 ${170 + 40 * flame} 114 162 Z`} fill={colors.gold} stroke={colors.orange} /> : null}
    </Svg>
  </div>
);

export const TelescopeIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <rect x={70} y={30} width={60} height={110} rx={6} fill="#dfe3e8" transform="rotate(-20 100 85)" />
      <rect x={24} y={70} width={30} height={70} fill={colors.gold} transform="rotate(-20 100 85)" />
      <rect x={146} y={60} width={30} height={70} fill={colors.gold} transform="rotate(-20 100 85)" />
    </Svg>
  </div>
);

export const HurricaneIcon: React.FC<P & { spin?: number }> = ({ size = 200, color = W, style, dim, spin = 0 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <g transform={`rotate(${spin} 100 100)`}>
        <path d="M100 30 Q40 30 40 100 M100 170 Q160 170 160 100" strokeWidth={14} />
        <circle cx={100} cy={100} r={20} fill="currentColor" />
      </g>
    </Svg>
  </div>
);

export const ClockIcon: React.FC<P & { t?: number }> = ({ size = 200, color = W, style, dim, t = 0 }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <circle cx={100} cy={100} r={78} fill={colors.navyLight} />
      <line x1={100} y1={100} x2={100 + 50 * Math.sin(t * Math.PI * 2)} y2={100 - 50 * Math.cos(t * Math.PI * 2)} />
      <line x1={100} y1={100} x2={100 + 34 * Math.sin(t * Math.PI / 6)} y2={100 - 34 * Math.cos(t * Math.PI / 6)} strokeWidth={10} />
    </Svg>
  </div>
);

export const DomeIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <circle cx={100} cy={82} r={52} fill="#f4f1e8" />
      <path d="M76 132 L66 176 L134 176 L124 132" fill="#9aa3ad" />
    </Svg>
  </div>
);

export const TowerIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M70 176 L100 30 L130 176 M80 128 L120 128 M88 86 L112 86 M70 176 L120 128 M130 176 L80 128" />
      <path d="M70 40 Q60 30 70 20 M130 40 Q140 30 130 20 M56 50 Q36 30 56 10 M144 50 Q164 30 144 10" strokeWidth={4} />
    </Svg>
  </div>
);

export const CableIcon: React.FC<P> = ({ size = 200, color = W, style, dim }) => (
  <div style={{ color, display: "inline-block", ...style }}>
    <Svg size={size} dim={dim}>
      <path d="M8 60 Q30 50 52 60 T96 60 T140 60 T192 60" strokeWidth={4} />
      <path d="M10 150 C60 130 80 170 120 150 S170 140 190 152" stroke={colors.gold} strokeWidth={12} />
      <path d="M10 176 L190 176" strokeWidth={4} opacity={0.6} />
    </Svg>
  </div>
);

/** Red X drawn over something (progress p). */
export const CrossOut: React.FC<{ size: number; p: number; color?: string }> = ({ size, p, color = colors.alert }) => {
  const L = 240;
  const a = Math.min(1, p * 2);
  const b = Math.max(0, p * 2 - 1);
  return (
    <svg width={size} height={size} viewBox="0 0 200 200" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <line x1={20} y1={20} x2={180} y2={180} stroke={color} strokeWidth={16} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - a)} />
      <line x1={180} y1={20} x2={20} y2={180} stroke={color} strokeWidth={16} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - b)} />
    </svg>
  );
};

/** Signal bars with an optional "no signal" slash. */
export const SignalIcon: React.FC<{ size?: number; bars?: number; lost?: number }> = ({ size = 90, bars = 4, lost = 0 }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={10 + i * 22} y={80 - i * 20} width={14} height={14 + i * 20} fill={i < bars ? (lost > 0.5 ? "#555" : colors.ok) : "#333"} />
    ))}
    {lost > 0 ? <line x1={8} y1={92} x2={92} y2={8} stroke={colors.alert} strokeWidth={10} strokeLinecap="round" opacity={lost} /> : null}
  </svg>
);
