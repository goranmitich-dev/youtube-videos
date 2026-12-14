import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Checklist, Doc, Stamp } from "../../surfside/shots/cards";
import { orbit, TANK, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, PhotoPrint, ramp, shotLen, TopTag } from "./common";
import { Ledger, NameCard, Rivet } from "./diagrams";
import { Dark } from "./kit";

const OUT = "#14161c";

type Box = { x: number; y: number; text: string; hl?: number; empty?: boolean; p?: number };
/** Simple org chart: one top box and a row underneath. */
const OrgChart: React.FC<{ top: string; boxes: Box[]; p?: number; children?: React.ReactNode }> = ({ top, boxes, p = 1, children }) => (
  <AbsoluteFill style={{ opacity: p }}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <line x1={960} y1={330} x2={960} y2={420} stroke={colors.white} strokeWidth={5} />
      <line x1={Math.min(...boxes.map((b) => b.x))} y1={420} x2={Math.max(...boxes.map((b) => b.x))} y2={420} stroke={colors.white} strokeWidth={5} />
      {boxes.map((b, i) => (
        <line key={i} x1={b.x} y1={420} x2={b.x} y2={b.y - 60} stroke={colors.white} strokeWidth={5} opacity={b.p ?? 1} />
      ))}
    </svg>
    <div style={{ position: "absolute", left: 960, top: 270, translate: "-50% -50%", background: colors.parchment, border: `4px solid ${OUT}`, padding: "18px 40px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 3, color: colors.ink, whiteSpace: "nowrap" }}>{top}</div>
    {boxes.map((b, i) => (
      <div
        key={i}
        style={{
          position: "absolute",
          left: b.x,
          top: b.y,
          translate: "-50% -50%",
          opacity: b.p ?? 1,
          background: b.empty ? "transparent" : colors.parchment,
          border: b.empty ? `5px dashed ${colors.white}` : `4px solid ${OUT}`,
          outline: b.hl ? `${8 * b.hl}px solid ${colors.gold}` : undefined,
          padding: "22px 36px",
          fontFamily: fonts.mono,
          fontWeight: 600,
          fontSize: 38,
          letterSpacing: 3,
          color: b.empty ? colors.white : colors.ink,
          minWidth: 320,
          textAlign: "center",
          whiteSpace: "nowrap",
        }}
      >
        {b.text}
      </div>
    ))}
    {children}
  </AbsoluteFill>
);

/** 21: who was in charge? */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <OrgChart
        top="PURITY DISTILLING CO."
        p={ramp(f, 0, 12)}
        boxes={[
          { x: 520, y: 540, text: "SALES" },
          { x: 960, y: 540, text: "THE TANK", hl: ramp(f, 30, 40) },
          { x: 1400, y: 540, text: "SHIPPING" },
        ]}
      />
      <TopTag from={20} size={52} top={740}>
        WHO WAS IN CHARGE?
      </TopTag>
    </Blueprint>
  );
};

/** 22: Arthur Jell; TREASURER stamps on. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(22, 0);
  return (
    <Dark>
      <NameCard name="ARTHUR JELL" role="TREASURER" roleP={ramp(f, b, b + 6)} p={ramp(f, 0, 12)} />
      <TopTag from={4} size={36} top={760} color={colors.gold}>
        IN CHARGE OF BUILDING THE TANK
      </TopTag>
    </Dark>
  );
};

/** 23: engineer? architect? */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Checklist
        title="ARTHUR JELL"
        p={ramp(f, 0, 10)}
        y={460}
        w={1000}
        size={54}
        rows={[
          { text: "ENGINEER?", at: 6, mark: "cross" },
          { text: "ARCHITECT?", at: at(23, "S35"), mark: "cross" },
        ]}
      />
    </Blueprint>
  );
};

/** 24: testimony, in summary. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="TESTIMONY · IN SUMMARY"
        sub="ARTHUR JELL, LATER, IN COURT"
        p={ramp(f, 0, 12)}
        w={1200}
        y={420}
        size={44}
        rows={[{ text: "Engineer or architect consulted:", at: 10 }, { text: "NONE", at: 30, mark: "red" }]}
      />
      <TopTag from={36} size={52} top={760}>
        NEVER ASKED ONE
      </TopTag>
    </Blueprint>
  );
};

/** 25: the ledger adds up neatly; then a rivet drops on it with a red question mark. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(25, 0);
  const drop = interpolate(f, [b - 14, b], [-500, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const row = (i: number) => ramp(f, 20 + i * 18, 30 + i * 18);
  return (
    <Dark>
      <Ledger
        title="TANK PROJECT · ACCOUNTS"
        y={470}
        rows={[
          { text: "STEEL PLATE", amount: "✓", p: row(0) },
          { text: "LABOR", amount: "✓", p: row(1) },
          { text: "RIVETS", amount: "✓", p: row(2) },
          { text: "PAINT", amount: "✓", p: row(3) },
          { text: "TOTAL · BALANCED", amount: "✓", p: row(4), color: "#1f7a4a" },
        ]}
      />
      {f >= b - 14 ? (
        <>
          <Rivet x={1350} y={560 + drop} s={1.6} rot={ramp(f, b - 14, b, 0, 200)} />
          <div style={{ position: "absolute", left: 1470, top: 470, fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.redBright, opacity: ramp(f, b + 4, b + 10) }}>?</div>
        </>
      ) : null}
      <TopTag from={b + 2} size={48} top={90}>
        LESS SO THE RIVETS
      </TopTag>
    </Dark>
  );
};

const MONTHS = ["AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"];
/** 26: calendar pages flip to December 1915; DEADLINE stamp. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const flip = ramp(f, at(26, "S41") - 10, at(26, "S42") + 30, 0, MONTHS.length - 1, (t) => t);
  const i = Math.floor(flip);
  const frac = flip - i;
  const page = (m: string, extra: React.CSSProperties) => (
    <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 640, height: 520, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", textAlign: "center", transformOrigin: "50% 0%", ...extra }}>
      <div style={{ background: colors.redBright, height: 90 }} />
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, color: colors.ink, marginTop: 70 }}>{m}</div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, color: "#5a4a30", marginTop: 10 }}>1915</div>
    </div>
  );
  return (
    <Dark>
      {i + 1 < MONTHS.length ? page(MONTHS[i + 1], {}) : null}
      {page(MONTHS[i], { transform: `perspective(1600px) rotateX(${frac * 100}deg)`, opacity: frac > 0.85 ? 0 : 1 })}
      <Stamp text="DEADLINE" at={at(26, "S42:finished")} x={1180} y={640} size={80} />
      <TopTag from={at(26, "S42")} size={46} top={90}>
        BUILT IN A FEW MONTHS · DEC 1915
      </TopTag>
    </Dark>
  );
};

/** 27: slow orbit around the finished tank; the archival photo as a print. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([TANK.x, 6, TANK.z], 62, 12, 0.35, 0.75, shotLen(27), f, 40);
  const ph = at(27, "S44");
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <PhotoPrint src="molasses-alt/photos/tank-before.jpg" x={1450} y={500} w={560} h={439} rot={2} opacity={ramp(f, ph, ph + 14)} credit="NORTH END MOLASSES TANK · THE BOSTONIAN SOCIETY · PUBLIC DOMAIN" />
      <TopTag from={at(27, "S45") - 4} size={52}>
        A STEEL CAN
      </TopTag>
    </AbsoluteFill>
  );
};

/** 28: a steel can holding a lake (with a little sailboat). */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const bob = Math.sin(f / 7) * 6;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <defs>
          <clipPath id="can">
            <rect x={600} y={300} width={720} height={460} />
          </clipPath>
        </defs>
        <g clipPath="url(#can)">
          <rect x={600} y={360} width={720} height={400} fill="#4aa3df" />
          <path d={`M 600 ${360 + bob} ${Array.from({ length: 12 }, (_, i) => `q 30 -18 60 0`).join(" ")} L 1320 300 L 600 300 Z`} fill={colors.navy} />
          <g transform={`translate(${900 + Math.sin(f / 20) * 30} ${345 + bob})`}>
            <path d="M -50 0 L 50 0 L 36 22 L -36 22 Z" fill="#f4efe2" stroke={OUT} strokeWidth={5} />
            <path d="M 0 -4 L 0 -90 L 46 -10 Z" fill="#f4efe2" stroke={OUT} strokeWidth={5} />
          </g>
        </g>
        <path d="M 600 760 L 600 300 L 960 270 L 1320 300 L 1320 760" fill="none" stroke="#e9f1fb" strokeWidth={10} strokeLinejoin="round" />
        <line x1={420} y1={760} x2={1500} y2={760} stroke="#e9f1fb" strokeOpacity={0.5} strokeWidth={4} />
      </svg>
      <TopTag from={4} size={48} top={90}>
        A STEEL CAN HOLDING A LAKE
      </TopTag>
    </Blueprint>
  );
};

/** 29: the org chart again: the engineer's box is empty, phone off the hook. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const sway = Math.sin(f / 8) * 8;
  return (
    <Blueprint>
      <OrgChart
        top="THE TANK PROJECT"
        boxes={[
          { x: 600, y: 540, text: "TREASURER" },
          { x: 1320, y: 540, text: "ENGINEER", empty: true, p: ramp(f, 10, 22) },
        ]}
      >
        <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 30, 42) }}>
          <g transform={`translate(1320 760) rotate(${sway})`}>
            <rect x={-70} y={-30} width={140} height={70} rx={14} fill="#22252b" stroke={colors.white} strokeWidth={4} />
            <path d="M -60 -30 Q 0 -70 60 -30" fill="none" stroke={colors.white} strokeWidth={6} />
          </g>
          <path d={`M 1260 700 C 1200 650 1240 620 1300 630`} fill="none" stroke={colors.white} strokeWidth={4} strokeDasharray="8 6" />
        </svg>
      </OrgChart>
      <TopTag from={at(29, "S47:nobody") - 4} size={48} top={70}>
        THE PEOPLE NOBODY CALLED
      </TopTag>
    </Blueprint>
  );
};

export const CH3: Record<number, React.FC> = { 21: Shot21, 22: Shot22, 23: Shot23, 24: Shot24, 25: Shot25, 26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29 };
