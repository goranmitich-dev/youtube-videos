import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { CheckRow, SpaceBg, Stamp } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

export const ROWS = [
  "A SHARED RESOURCE NOBODY OWNS",
  "GROWTH WITHOUT A LIMIT",
  "WORKS ONLY WHEN EVERYTHING GOES RIGHT",
  "DAMAGE OUTLASTS ITS MAKERS",
  "EVERYTHING DEPENDS ON ONE LAYER",
];

export const CARD = { x: 110, y: 150, w: 1060, h: 780 };
export const rowY = (i: number) => CARD.y + 210 + i * 108;

/** The clipboard card: five numbered rows. `filled` rows are written; `active` is highlighted. */
export const DiagnosisCard: React.FC<{ filled: number; active?: number; writeFrom?: number; title?: string; green?: number; from?: number }> = ({ filled, active = -1, writeFrom = 0, title = "DIAGNOSIS", green = 0, from = -100 }) => {
  const f = useCurrentFrame();
  const p = useEnter(from, 200, 16);
  return (
    <div style={{ position: "absolute", left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, opacity: p, translate: `0 ${(1 - p) * 40}px` }}>
      <div style={{ position: "absolute", inset: 0, background: green ? "#e9f3ea" : "#f4f1e8", boxShadow: "18px 20px 0 rgba(0,0,0,0.45)", borderRadius: 10 }} />
      <div style={{ position: "absolute", left: CARD.w / 2 - 130, top: -26, width: 260, height: 56, background: "#8a8f99", borderRadius: 10, border: "4px solid #5d626b" }} />
      <div style={{ position: "absolute", left: 60, top: 64, fontFamily: fonts.mono, fontWeight: 700, fontSize: 64, letterSpacing: 8, color: green ? "#1f6b3a" : colors.ink }}>{title}</div>
      <div style={{ position: "absolute", left: 60, right: 60, top: 160, height: 4, background: green ? "#1f6b3a" : colors.ink, opacity: 0.6 }} />
      {ROWS.map((r, i) => {
        const y = rowY(i) - CARD.y;
        const written = i < filled - 1 || (i === filled - 1 && true);
        const chars = i === filled - 1 ? Math.floor(interpolate(f, [writeFrom, writeFrom + 24], [0, r.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })) : r.length;
        return (
          <div key={i} style={{ position: "absolute", left: 60, right: 60, top: y, height: 90, display: "flex", alignItems: "center", gap: 26, background: i === active ? "rgba(232,180,60,0.28)" : "transparent", borderBottom: "2px solid rgba(0,0,0,0.18)", paddingLeft: 14 }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 46, color: "#555", width: 50 }}>{i + 1}</div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 36, color: colors.ink, whiteSpace: "nowrap" }}>{written ? r.slice(0, chars) : ""}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Right-hand illustration panel. */
const Panel: React.FC<{ children: React.ReactNode; from?: number }> = ({ children, from = 6 }) => {
  const p = useEnter(from, 200, 16);
  return (
    <div style={{ position: "absolute", left: 1250, top: 230, width: 580, height: 580, opacity: p, scale: String(0.9 + 0.1 * p) }}>
      <svg width={580} height={580} viewBox="0 0 580 580">
        {children}
      </svg>
    </div>
  );
};

/** 97: the diagnosis card; five empty rows. */
const Shot97: React.FC = () => {
  const b = beatAt(97, 0);
  return (
    <SpaceBg>
      <DiagnosisCard filled={0} from={4} />
      <div style={{ position: "absolute", left: 1250, top: 460, width: 580, textAlign: "center" }}>
        <Tag from={b} size={64} color={colors.gold}>
          5 SYMPTOMS
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** 98: an open field everyone grazes. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <DiagnosisCard filled={1} active={0} writeFrom={at(98, "S177")} />
      <Panel>
        <rect x={20} y={200} width={540} height={340} fill="#3f6b3a" rx={12} />
        {Array.from({ length: 9 }, (_, i) => {
          const x = 70 + ((i * 131) % 440) + Math.sin(f / 30 + i) * 10;
          const y = 260 + ((i * 89) % 240);
          const c = ["#e2e6ea", "#c9a57a", "#9fd0ff"][i % 3];
          return <circle key={i} cx={x} cy={y} r={20} fill={c} />;
        })}
        <text x={290} y={150} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={34} fill={colors.white}>
          EVERYONE USES IT
        </text>
        <text x={290} y={190} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={34} fill={colors.alert} opacity={ramp(f, at(98, "S179"), at(98, "S179") + 12)}>
          NOBODY CLEANS IT
        </text>
      </Panel>
    </SpaceBg>
  );
};

/** 99: constellations stacking up. */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.min(12, Math.floor(f / 12));
  return (
    <SpaceBg>
      <DiagnosisCard filled={2} active={1} writeFrom={at(99, "S181")} />
      <Panel>
        {Array.from({ length: n }, (_, i) => {
          const col = i % 3;
          const row = Math.floor(i / 3);
          return <rect key={i} x={80 + col * 145 + (row % 2) * 30} y={470 - row * 105} width={130} height={95} fill={["#3d7bd9", "#2fa38a", "#c98a2e", "#9b5fd0"][row % 4]} stroke="#0a0d16" strokeWidth={4} />;
        })}
        <line x1={40} x2={540} y1={570} y2={570} stroke={colors.white} strokeWidth={6} />
        <text x={290} y={60} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={32} fill={colors.white} opacity={ramp(f, at(99, "S183"), at(99, "S183") + 12)}>
          NOBODY ADDS THEM UP
        </text>
      </Panel>
    </SpaceBg>
  );
};

/** 100: a house of cards; then the two checkboxes from earlier, one unticks. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(100, 0);
  const chk = ramp(f, b - 10, b + 4);
  const fall = 0;
  const card = (x: number, y: number, r: number, k: string) => (
    <rect key={k} x={x - 8} y={y - 60} width={16} height={120} fill="#f4f1e8" stroke="#333" strokeWidth={3} transform={`rotate(${r + fall * (k.length % 2 ? 50 : -50)} ${x} ${y})`} />
  );
  const cards: React.ReactNode[] = [];
  for (let row = 0; row < 3; row++) {
    for (let i = 0; i < 3 - row; i++) {
      const cx = 170 + i * 120 + row * 60;
      const cy = 480 - row * 120;
      cards.push(card(cx - 26, cy, 22, `a${row}${i}`), card(cx + 26, cy, -22, `bb${row}${i}`));
    }
  }
  return (
    <SpaceBg>
      <DiagnosisCard filled={3} active={2} writeFrom={at(100, "S185")} />
      <AbsoluteFill style={{ opacity: 1 - chk }}>
        <Panel>{cards}</Panel>
      </AbsoluteFill>
      {chk > 0 ? (
        <AbsoluteFill style={{ opacity: chk, background: "rgba(8,10,22,0.82)" }}>
          <CheckRow text="EVERYTHING DANGEROUS IS TRACKED" from={b - 8} tick={b + 2} y={400} x={330} />
          <CheckRow text="THERE’S TIME TO MOVE" from={b - 8} tick={b + 2} fail={at(100, "S187:either") + 4} y={570} x={330} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 160, display: "flex", justifyContent: "center" }}>
            <Tag from={b + 4} size={48} color={colors.gold}>
              TRACKING + TIME
            </Tag>
          </div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 760, display: "flex", justifyContent: "center" }}>
            <Tag from={at(100, "S187:falls")} size={46} color={colors.alert}>
              TAKE AWAY EITHER: IT FALLS APART
            </Tag>
          </div>
        </AbsoluteFill>
      ) : null}
    </SpaceBg>
  );
};

/** 101: an hourglass outlasting a career. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(101);
  const sand = ramp(f, 10, d - 10, 0, 1, (x) => x);
  const bars = ramp(f, at(101, "S190:outlive") - 10, at(101, "S190:outlive") + 40);
  return (
    <SpaceBg>
      <DiagnosisCard filled={4} active={3} writeFrom={at(101, "S189")} />
      <Panel>
        <path d="M200 40 L380 40 L300 200 L380 360 L200 360 L280 200 Z" fill="none" stroke={colors.white} strokeWidth={8} />
        <path d={`M${215 + sand * 60} ${50 + sand * 110} L${365 - sand * 60} ${50 + sand * 110} L290 196 Z`} fill={colors.dead} />
        <path d={`M${290 - 70 * sand} 352 L${290 + 70 * sand} 352 L290 ${352 - 90 * sand} Z`} fill={colors.dead} />
        <line x1={290} y1={200} x2={290} y2={350} stroke={colors.dead} strokeWidth={4} opacity={sand < 1 ? 1 : 0} />
        <g opacity={bars}>
          <text x={20} y={430} fontFamily="monospace" fontWeight={700} fontSize={28} fill={colors.white}>A CAREER</text>
          <rect x={20} y={444} width={220 * bars} height={30} fill="#9fd0ff" />
          <text x={20} y={520} fontFamily="monospace" fontWeight={700} fontSize={28} fill={colors.white}>THE DEBRIS</text>
          <rect x={20} y={534} width={540 * bars} height={30} fill={colors.dead} />
        </g>
      </Panel>
    </SpaceBg>
  );
};

/** 102: everything points at one layer. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const labels = ["PHONES", "WEATHER", "GPS", "BANKS", "SHIPS", "BACKUPS"];
  return (
    <SpaceBg>
      <DiagnosisCard filled={5} active={4} writeFrom={at(102, "S192")} />
      <Panel>
        <rect x={20} y={70} width={540} height={70} fill={colors.dead} opacity={0.85} />
        <text x={290} y={118} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={32} fill={colors.ink}>
          ONE LAYER OF SKY
        </text>
        {labels.map((l, i) => {
          const x = 60 + i * 92;
          const p = ramp(f, 30 + i * 10, 50 + i * 10);
          return (
            <g key={l} opacity={p}>
              <line x1={x} y1={470} x2={x + (290 - x) * 0.35} y2={470 - 310 * p} stroke={colors.white} strokeWidth={5} />
              <circle cx={x + (290 - x) * 0.35} cy={470 - 310 * p} r={8} fill={colors.white} />
              <text x={x} y={510 + (i % 2) * 40} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={22} fill={colors.white}>
                {l}
              </text>
            </g>
          );
        })}
      </Panel>
    </SpaceBg>
  );
};

/** 103: stamp across row 5. */
const Shot103: React.FC = () => (
  <SpaceBg>
    <DiagnosisCard filled={5} active={4} writeFrom={-100} />
    <Stamp text="SINGLE POINT OF FAILURE" at={at(103, "S194:single") - 2} x={CARD.x + CARD.w / 2 + 30} y={rowY(4) + 40} size={64} rot={-6} />
    <div style={{ position: "absolute", left: 1250, top: 460, width: 580, textAlign: "center" }}>
      <Tag from={at(103, "S195") - 2} size={40} color={colors.gold}>
        ENGINEERS HATE THESE
      </Tag>
    </div>
  </SpaceBg>
);

export const CH9: Record<number, React.FC> = { 97: Shot97, 98: Shot98, 99: Shot99, 100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103 };
export const _t = TopTag;
